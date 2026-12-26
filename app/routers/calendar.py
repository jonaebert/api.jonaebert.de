from fastapi import APIRouter, Depends, HTTPException, Response
from datetime import datetime, timedelta, timezone
import httpx
from ..dependencies import (
    get_cms_client,
    _cms_get_list,
    _cms_get_one,
    _safe_ics_filename,
    parse_iso_dt
)
from ..config import JE_WEB_BASE_URL
from ..models import CalendarEvent, ErrorResponse
from icalendar import Calendar, Event
from urllib.parse import urlparse

router = APIRouter()


@router.get(
    "/events/",
    description="Fetch calendar events from the CMS",
    response_model=list[CalendarEvent],
    response_model_exclude_unset=True,
    responses={502: {"model": ErrorResponse}},
)
async def get_calendar_events(
    limit: int = 30,
    client: httpx.AsyncClient = Depends(get_cms_client)
):
    now = datetime.now(timezone.utc)
    window_end = now + timedelta(days=90)
    params = {
        "filters[start][$lte]": window_end.isoformat(),
        "filters[end][$gte]": now.isoformat(),
        "pagination[page]": 1,
        "pagination[pageSize]": limit,
        "populate[cover]": "true",
        "sort": "start:asc",
    }

    calendar_events = await _cms_get_list("/events", params, client)

    return calendar_events[:limit]


async def fetch_one_calendar_event(event_id: str, client: httpx.AsyncClient):
    params = {
        "populate[cover]": "true",
    }

    return await _cms_get_one(
        f"/events/{event_id}", params, client, not_found="Event not found")


@router.get(
    "/event/{event_id}",
    description="Fetch one calendar event from the CMS",
    response_model=CalendarEvent,
    response_model_exclude_unset=True,
    responses={404: {"model": ErrorResponse}, 502: {"model": ErrorResponse}},
)
async def get_one_calendar_event(
    event_id: str,
    client: httpx.AsyncClient = Depends(get_cms_client)
):
    return await fetch_one_calendar_event(event_id, client)


@router.get(
    "/event/{event_id}/ics",
    description="Create ICS file for an event",
    response_class=Response,
    responses={
        200: {"content": {"text/calendar": {"schema": {"type": "string"}}}},
        404: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        502: {"model": ErrorResponse},
    },
)
async def download_event_ics(
    event_id: str,
    client: httpx.AsyncClient = Depends(get_cms_client)
):
    ev = await fetch_one_calendar_event(event_id, client)

    uid = ev.get("uid") or ev.get(
        "documentId") or str(ev.get("id") or event_id)
    subject = ev.get("subject") or "Event"
    description = ev.get("description") or ""
    location = ev.get("location") or ""
    base = JE_WEB_BASE_URL
    if not base.endswith("/"):
        base = f"{base}/"
    if not urlparse(base).scheme:
        base = f"https://{base}"
    url: str = f"{base}/calendar/{event_id}"
    state: str = (ev.get("state") or "").lower()

    start_raw = ev.get("start")
    end_raw = ev.get("end")
    if not start_raw or not end_raw:
        raise HTTPException(
            status_code=422, detail="Event is missing start/end")

    try:
        dt_start = parse_iso_dt(start_raw)
        dt_end = parse_iso_dt(end_raw)
    except (ValueError, OSError) as e:
        raise HTTPException(
            status_code=422, detail="Invalid start/end date format") from e

    cal = Calendar()
    cal.add("prodid", "-//api.jonaebert.de//Calendar//DE")
    cal.add("version", "2.0")
    e = Event()
    e.add("uid", uid)
    e.add("dtstamp", datetime.now(timezone.utc))
    e.add("summary", subject)
    e.add("dtstart", dt_start.astimezone(timezone.utc))
    e.add("dtend", dt_end.astimezone(timezone.utc))
    if description:
        e.add("description", description)
    if location:
        e.add("location", location)

    if state in {"confirmed", "tentative", "cancelled"}:
        e.add("status", state.upper())
    if url:
        e.add("url", url)

    cal.add_component(e)

    ics_text = cal.to_ical().decode("utf-8")

    filename = f'{_safe_ics_filename(subject)}.ics'
    return Response(
        content=ics_text,
        media_type="text/calendar; charset=utf-8",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"'},
    )
