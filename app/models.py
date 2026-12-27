"""Antwortmodelle für die OpenAPI-Doku.

Die Daten stammen unverändert aus dem Strapi-CMS. Die Modelle beschreiben
nur die bekannten Felder: Alle sind optional und unbekannte Felder bleiben
erhalten (`extra="allow"`). Zusammen mit `response_model_exclude_unset=True`
an den Endpunkten bleibt die Antwort dadurch exakt die des CMS.

Ausnahme ist `Author`: Dort kommen nur die aufgeführten Felder in die Antwort,
damit persönliche Angaben wie die E-Mail-Adresse nicht öffentlich werden.
"""
from typing import Any

from pydantic import BaseModel, ConfigDict


class CmsModel(BaseModel):
    model_config = ConfigDict(extra="allow")


class MediaFormat(CmsModel):
    name: str | None = None
    hash: str | None = None
    ext: str | None = None
    mime: str | None = None
    width: int | None = None
    height: int | None = None
    size: float | None = None
    url: str | None = None


class Media(CmsModel):
    id: int | None = None
    documentId: str | None = None
    name: str | None = None
    alternativeText: str | None = None
    caption: str | None = None
    width: int | None = None
    height: int | None = None
    formats: dict[str, MediaFormat] | None = None
    hash: str | None = None
    ext: str | None = None
    mime: str | None = None
    size: float | None = None
    url: str | None = None


class Copyright(CmsModel):
    id: int | None = None
    documentId: str | None = None
    label: str | None = None
    url: str | None = None
    media: list[Media] | None = None
    createdAt: str | None = None
    updatedAt: str | None = None
    publishedAt: str | None = None


class Author(CmsModel):
    # Unbekannte Felder (z. B. `email`) verwerfen, nicht durchreichen
    model_config = ConfigDict(extra="ignore")

    id: int | None = None
    documentId: str | None = None
    name: str | None = None
    avatar: Media | None = None
    createdAt: str | None = None
    updatedAt: str | None = None
    publishedAt: str | None = None


class BlogPost(CmsModel):
    id: int | None = None
    documentId: str | None = None
    title: str | None = None
    description: str | None = None
    slug: str | None = None
    cover: Media | None = None
    author: Author | None = None
    blocks: list[dict[str, Any]] | None = None
    createdAt: str | None = None
    updatedAt: str | None = None
    publishedAt: str | None = None


class CalendarEvent(CmsModel):
    id: int | None = None
    documentId: str | None = None
    subject: str | None = None
    description: str | None = None
    location: str | None = None
    state: str | None = None
    start: str | None = None
    end: str | None = None
    cover: Media | None = None
    createdAt: str | None = None
    updatedAt: str | None = None
    publishedAt: str | None = None


class ErrorResponse(BaseModel):
    detail: str


class HealthCheck(BaseModel):
    status: str
    status_code: int
    detail: str | None = None


class CmsHealth(BaseModel):
    status: str
    checks: dict[str, HealthCheck]


class HealthResponse(BaseModel):
    status: str
    version: str
    started_at: str
    uptime_seconds: int
    cms: CmsHealth
