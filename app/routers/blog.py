from fastapi import APIRouter, Depends, Query
import httpx
from ..dependencies import get_cms_client, _cms_get_list, _cms_get_one
from ..models import BlogPost, ErrorResponse

router = APIRouter()


@router.get(
    "/posts/",
    description="Fetch blog posts from the CMS",
    response_model=list[BlogPost],
    response_model_exclude_unset=True,
    responses={502: {"model": ErrorResponse}},
)
async def get_blog_posts(
    limit: int = Query(
        30, description="Number of posts to return", gt=0, le=100),
    categories: str | None = Query(
        None, description="Filter posts by category slug (e.g. 'news', 'projects')", example="braunschweig-2031"),
    client: httpx.AsyncClient = Depends(get_cms_client)
):
    params = {
        "pagination[page]": 1,
        "pagination[pageSize]": limit,
        "populate[author][populate][avatar]": "true",
        "populate[cover]": "true",
        "sort": "createdAt:desc",
    }
    if categories:
        params["filters[categories][slug][$eq]"] = categories

    blog_posts = await _cms_get_list("/articles", params, client)

    return blog_posts[:limit]


@router.get(
    "/post/{post_id}",
    description="Fetch one blog post from the CMS",
    response_model=BlogPost,
    response_model_exclude_unset=True,
    responses={404: {"model": ErrorResponse}, 502: {"model": ErrorResponse}},
)
async def get_one_blog_post(
    post_id: str,
    client: httpx.AsyncClient = Depends(get_cms_client)
):
    params = {
        "populate[author][populate][avatar]": "true",
        "populate[blocks][on][shared.text][populate]": "*",
        "populate[blocks][on][shared.media][populate]": "*",
        "populate[blocks][on][shared.slider][populate]": "*",
        "populate[blocks][on][shared.quote][populate]": "*",
        "populate[cover]": "true",
        "sort": "createdAt:desc",
    }

    return await _cms_get_one(
        f"/articles/{post_id}", params, client, not_found="Post not found")
