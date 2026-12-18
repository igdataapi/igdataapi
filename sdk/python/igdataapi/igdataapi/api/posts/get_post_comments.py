from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.comment_page import CommentPage
from ...models.error import Error
from ...types import UNSET, Response, Unset


def _get_kwargs(
    shortcode: str,
    *,
    fresh: bool | Unset = False,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["fresh"] = fresh

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/v1/posts/{shortcode}/comments".format(
            shortcode=quote(str(shortcode), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> CommentPage | Error | None:
    if response.status_code == 200:
        response_200 = CommentPage.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = Error.from_dict(response.json())

        return response_400

    if response.status_code == 401:
        response_401 = Error.from_dict(response.json())

        return response_401

    if response.status_code == 402:
        response_402 = Error.from_dict(response.json())

        return response_402

    if response.status_code == 404:
        response_404 = Error.from_dict(response.json())

        return response_404

    if response.status_code == 429:
        response_429 = Error.from_dict(response.json())

        return response_429

    if response.status_code == 500:
        response_500 = Error.from_dict(response.json())

        return response_500

    if response.status_code == 503:
        response_503 = Error.from_dict(response.json())

        return response_503

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> Response[CommentPage | Error]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    shortcode: str,
    *,
    client: AuthenticatedClient | Client,
    fresh: bool | Unset = False,
) -> Response[CommentPage | Error]:
    """Comments of a post (beta)

     Beta. The 9-12 newest comments that the logged-out post page holds, with no next page. 20 credits,
    free
    when the post has no comments. This endpoint is not on the status page while it is beta.

    Args:
        shortcode (str):
        fresh (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[CommentPage | Error]
    """

    kwargs = _get_kwargs(
        shortcode=shortcode,
        fresh=fresh,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    shortcode: str,
    *,
    client: AuthenticatedClient | Client,
    fresh: bool | Unset = False,
) -> CommentPage | Error | None:
    """Comments of a post (beta)

     Beta. The 9-12 newest comments that the logged-out post page holds, with no next page. 20 credits,
    free
    when the post has no comments. This endpoint is not on the status page while it is beta.

    Args:
        shortcode (str):
        fresh (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        CommentPage | Error
    """

    return sync_detailed(
        shortcode=shortcode,
        client=client,
        fresh=fresh,
    ).parsed


async def asyncio_detailed(
    shortcode: str,
    *,
    client: AuthenticatedClient | Client,
    fresh: bool | Unset = False,
) -> Response[CommentPage | Error]:
    """Comments of a post (beta)

     Beta. The 9-12 newest comments that the logged-out post page holds, with no next page. 20 credits,
    free
    when the post has no comments. This endpoint is not on the status page while it is beta.

    Args:
        shortcode (str):
        fresh (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[CommentPage | Error]
    """

    kwargs = _get_kwargs(
        shortcode=shortcode,
        fresh=fresh,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    shortcode: str,
    *,
    client: AuthenticatedClient | Client,
    fresh: bool | Unset = False,
) -> CommentPage | Error | None:
    """Comments of a post (beta)

     Beta. The 9-12 newest comments that the logged-out post page holds, with no next page. 20 credits,
    free
    when the post has no comments. This endpoint is not on the status page while it is beta.

    Args:
        shortcode (str):
        fresh (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        CommentPage | Error
    """

    return (
        await asyncio_detailed(
            shortcode=shortcode,
            client=client,
            fresh=fresh,
        )
    ).parsed
