"""LangChain tools over the igdataapi.com read endpoints.

Every tool is read-only. The credit cost is written into each description, so a
model that plans a multi-step read knows what the plan costs before it runs it.

The tool names are the names of the tools of the hosted MCP server with an
``instagram_`` prefix, so they stay unique next to the tools of other toolkits:
``instagram_get_user_posts`` is the MCP tool ``get_user_posts``.
"""

from __future__ import annotations

import json
import re
from typing import Any, Sequence

from langchain_core.callbacks import AsyncCallbackManagerForToolRun, CallbackManagerForToolRun
from langchain_core.tools import BaseTool
from pydantic import BaseModel, ConfigDict, Field

from .client import IgdataapiClient

#: An Instagram username, after the @ is taken off.
_USERNAME = re.compile(r"[A-Za-z0-9._]{1,30}")
#: The shortcode of a post: the part after /p/ or /reel/ in its address. Case-sensitive.
_SHORTCODE = re.compile(r"[A-Za-z0-9_-]{5,64}")
#: The address of a post: instagram.com, an optional /{username}/, then /p/, /reel/,
#: /reels/ or /tv/ and the shortcode. A query string or a fragment after it is ignored.
_POST_URL = re.compile(
    r"(?:https?://)?(?:www\.|m\.)?instagram\.com/(?:[A-Za-z0-9._]{1,30}/)?(?:p|reels?|tv)/"
    r"([A-Za-z0-9_-]{5,64})/?(?:[?#].*)?",
    re.IGNORECASE,
)

#: At most this many usernames in instagram_get_users, accounts in
#: instagram_get_users_posts, and posts in instagram_get_posts.
MAX_USERS = 100
MAX_USERS_POSTS = 20
MAX_POSTS = 100


def _username(value: Any) -> str:
    """'  @NatGeo ' -> 'natgeo'. The API reads any case and gives lower case."""
    s = str(value).strip()
    clean = s[1:] if s.startswith("@") else s
    if not _USERNAME.fullmatch(clean):
        raise ValueError(
            f"{s!r} is not an Instagram username: 1 to 30 letters, digits, dots or underscores, "
            "with or without a leading @"
        )
    return clean.lower()


def _shortcode(value: Any) -> str:
    """A shortcode, or the address of a post, gives the shortcode, in its own case."""
    s = str(value).strip()
    if _SHORTCODE.fullmatch(s):
        return s
    match = _POST_URL.fullmatch(s)
    if match:
        return match.group(1)
    raise ValueError(
        f"{s!r} is not a post: give its shortcode (5 to 64 letters, digits, _ or -) or its address, "
        "such as https://www.instagram.com/p/SHORTCODE/"
    )


def _many(values: Sequence[Any], clean: Any, maximum: int, what: str) -> str:
    entries = [clean(v) for v in values if str(v).strip()]
    if not entries:
        raise ValueError(f"give at least one {what}")
    if len(entries) > maximum:
        raise ValueError(f"at most {maximum} {what}s in one call, not {len(entries)}")
    return ",".join(entries)


def _user_path(username: Any) -> str:
    # The @ in front keeps an account named "batch" or "posts" off the batch
    # routes; the API takes it off again.
    return f"/v1/users/@{_username(username)}"


def _dump(payload: dict[str, Any]) -> str:
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))


class _Base(BaseTool):
    """Shared plumbing: one client, JSON in and JSON out."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    client: IgdataapiClient
    response_format: str = "content"

    def _call(self, **kwargs: Any) -> tuple[str, dict[str, Any] | None]:
        raise NotImplementedError

    def _run(self, run_manager: CallbackManagerForToolRun | None = None, **kwargs: Any) -> str:
        path, params = self._call(**kwargs)
        return _dump(self.client.get(path, params))

    async def _arun(self, run_manager: AsyncCallbackManagerForToolRun | None = None, **kwargs: Any) -> str:
        path, params = self._call(**kwargs)
        return _dump(await self.client.aget(path, params))


_FRESH = (
    "Read Instagram again and skip the cache. Costs double for a call that has a cached copy. Leave it "
    "off unless the data must be seconds old."
)
_USERNAME_ARG = (
    "Instagram username, with or without the leading @, in any case (for example natgeo): 1 to 30 "
    "letters, digits, dots or underscores."
)
_SHORTCODE_ARG = (
    "The shortcode of the post (the part after /p/ or /reel/ in its address; case-sensitive), or the "
    "whole address, such as https://www.instagram.com/p/SHORTCODE/."
)
_LOGGED_OUT = (
    "Only what a logged-out visitor sees: fields Instagram hides from one are null and named in "
    "unavailable."
)


# --- users ---------------------------------------------------------------


class _UserArgs(BaseModel):
    username: str = Field(description=_USERNAME_ARG)
    fresh: bool | None = Field(default=None, description=_FRESH)


class GetUser(_Base):
    name: str = "instagram_get_user"
    description: str = (
        "Public profile of one Instagram account, by username: full name, bio, link, counts of followers, "
        "following and posts, private, verified and business state, category and profile picture. "
        f"{_LOGGED_OUT} A private account still gives its profile. Costs 20 credits."
    )
    args_schema: type[BaseModel] = _UserArgs

    def _call(self, username: str, fresh: bool | None = None) -> tuple[str, dict[str, Any] | None]:
        return _user_path(username), {"fresh": fresh}


class _UsersArgs(BaseModel):
    usernames: Sequence[str] = Field(
        min_length=1, max_length=MAX_USERS, description="1 to 100 usernames, with or without the @."
    )
    fresh: bool | None = Field(default=None, description=_FRESH)


class GetUsers(_Base):
    name: str = "instagram_get_users"
    description: str = (
        "Profiles of up to 100 Instagram accounts in ONE call, by username, in input order. Costs the same "
        "as single reads (20 credits per profile found) but takes one round trip. Usernames that do not "
        "exist are listed in errors with a reason and cost nothing."
    )
    args_schema: type[BaseModel] = _UsersArgs

    def _call(self, usernames: Sequence[str], fresh: bool | None = None) -> tuple[str, dict[str, Any] | None]:
        return "/v1/users/batch", {"usernames": _many(usernames, _username, MAX_USERS, "username"), "fresh": fresh}


class _UserPostsArgs(BaseModel):
    username: str = Field(description=_USERNAME_ARG)
    cursor: str | None = Field(
        default=None, description="next_cursor from the previous page. Leave it out for the first page."
    )
    fresh: bool | None = Field(default=None, description=_FRESH)


class GetUserPosts(_Base):
    name: str = "instagram_get_user_posts"
    description: str = (
        "Posts of one Instagram account, by username: 12 a page, newest first, with caption, hashtags, "
        "mentions, owner and one cover image. Pass next_cursor back as cursor for the next page. The time, "
        "likes, comments count, location and tagged accounts of a post are null here: read the post with "
        "instagram_get_post or instagram_get_posts for them. Costs 20 credits per page, whatever its size; an empty page is free. A private account "
        "gives not_found with reason private, free."
    )
    args_schema: type[BaseModel] = _UserPostsArgs

    def _call(
        self, username: str, cursor: str | None = None, fresh: bool | None = None
    ) -> tuple[str, dict[str, Any] | None]:
        return f"{_user_path(username)}/posts", {"cursor": cursor, "fresh": fresh}


class _UsersPostsArgs(BaseModel):
    usernames: Sequence[str] = Field(
        min_length=1, max_length=MAX_USERS_POSTS, description="1 to 20 usernames, with or without the @."
    )
    fresh: bool | None = Field(default=None, description=_FRESH)


class GetUsersPosts(_Base):
    name: str = "instagram_get_users_posts"
    description: str = (
        "Newest posts of up to 20 Instagram accounts in ONE call: one entry per account, in input order, "
        "each with username, posts and next_cursor when there is one. Costs 20 credits per account with "
        "posts; an account with no posts, a private one or one that does not exist costs nothing (the "
        "last two are listed in errors with a reason)."
    )
    args_schema: type[BaseModel] = _UsersPostsArgs

    def _call(self, usernames: Sequence[str], fresh: bool | None = None) -> tuple[str, dict[str, Any] | None]:
        return "/v1/users/posts/batch", {
            "usernames": _many(usernames, _username, MAX_USERS_POSTS, "username"),
            "fresh": fresh,
        }


# --- posts ---------------------------------------------------------------


class _PostArgs(BaseModel):
    shortcode: str = Field(description=_SHORTCODE_ARG)
    fresh: bool | None = Field(default=None, description=_FRESH)


class GetPost(_Base):
    name: str = "instagram_get_post"
    description: str = (
        "One Instagram post or reel, by shortcode or address: type (image, video, carousel), caption, "
        "hashtags, mentions, time, counts of likes, comments and video views, owner, location, tagged "
        "users and media. Media URLs expire at expires_at; do not give them as lasting links. "
        f"{_LOGGED_OUT} Costs 20 credits."
    )
    args_schema: type[BaseModel] = _PostArgs

    def _call(self, shortcode: str, fresh: bool | None = None) -> tuple[str, dict[str, Any] | None]:
        return f"/v1/posts/{_shortcode(shortcode)}", {"fresh": fresh}


class _PostsArgs(BaseModel):
    shortcodes: Sequence[str] = Field(
        min_length=1, max_length=MAX_POSTS, description="1 to 100 shortcodes or post addresses."
    )
    fresh: bool | None = Field(default=None, description=_FRESH)


class GetPosts(_Base):
    name: str = "instagram_get_posts"
    description: str = (
        "Up to 100 Instagram posts or reels in ONE call, by shortcode or address, in input order. Costs "
        "the same as single reads (20 credits per post found) but takes one round trip. Missing, private "
        "or hidden posts are listed in errors with a reason and cost nothing."
    )
    args_schema: type[BaseModel] = _PostsArgs

    def _call(self, shortcodes: Sequence[str], fresh: bool | None = None) -> tuple[str, dict[str, Any] | None]:
        return "/v1/posts/batch", {"shortcodes": _many(shortcodes, _shortcode, MAX_POSTS, "shortcode"), "fresh": fresh}


class GetPostComments(_Base):
    name: str = "instagram_get_post_comments"
    description: str = (
        "BETA. The comments of one Instagram post, by shortcode or address: the 9-12 newest comments that "
        "the logged-out page of the post holds, with text, time, likes and owner. No cursor and no replies. Costs 20 credits per call; a post with no "
        "comments on its page is free."
    )
    args_schema: type[BaseModel] = _PostArgs

    def _call(self, shortcode: str, fresh: bool | None = None) -> tuple[str, dict[str, Any] | None]:
        return f"/v1/posts/{_shortcode(shortcode)}/comments", {"fresh": fresh}


# --- account -------------------------------------------------------------


class _NoArgs(BaseModel):
    pass


class GetBalance(_Base):
    name: str = "instagram_get_balance"
    description: str = (
        "Credits left on this igdataapi key and its rate limit. Free. Call it before a large read to check "
        "the budget covers the plan: each call to Instagram costs 20 credits."
    )
    args_schema: type[BaseModel] = _NoArgs

    def _call(self) -> tuple[str, dict[str, Any] | None]:
        return "/v1/me", None


ALL_TOOLS: tuple[type[_Base], ...] = (
    GetUser,
    GetUsers,
    GetUserPosts,
    GetUsersPosts,
    GetPost,
    GetPosts,
    GetPostComments,
    GetBalance,
)
