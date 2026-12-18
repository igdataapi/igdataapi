"""LlamaIndex tool spec for igdataapi.com, an API for public Instagram data.

Every method is a tool. The docstring is what the model reads, so each one says
what the call costs in credits. The method names are the names of the tools of
the hosted MCP server.
"""

from __future__ import annotations

import functools
import re
from typing import Any, Callable, List, Optional

from llama_index.core.tools.tool_spec.base import BaseToolSpec

from .client import IgdataapiAuthError, IgdataapiClient, IgdataapiError

__all__ = ["IgdataapiToolSpec", "IgdataapiClient", "IgdataapiError", "IgdataapiAuthError"]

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

#: At most this many usernames in get_users, accounts in get_users_posts, and
#: posts in get_posts.
MAX_USERS = 100
MAX_USERS_POSTS = 20
MAX_POSTS = 100


class _BadArgument(ValueError):
    """An argument no request can be built from."""


def _bad_request(message: str) -> dict:
    """An argument error in the shape of an API error, so the model can repair the call."""
    return {"error": {"code": "bad_request", "message": message}}


def _username(value: Any) -> str:
    """'  @NatGeo ' -> 'natgeo'. The API reads any case and gives lower case."""
    s = str(value).strip()
    clean = s[1:] if s.startswith("@") else s
    if not _USERNAME.fullmatch(clean):
        raise _BadArgument(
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
    raise _BadArgument(
        f"{s!r} is not a post: give its shortcode (5 to 64 letters, digits, _ or -) or its address, "
        "such as https://www.instagram.com/p/SHORTCODE/"
    )


def _many(values: List[Any], clean: Callable[[Any], str], maximum: int, what: str) -> str:
    entries = [clean(v) for v in (values or []) if str(v).strip()]
    if not entries:
        raise _BadArgument(f"give at least one {what}")
    if len(entries) > maximum:
        raise _BadArgument(f"at most {maximum} {what}s in one call, not {len(entries)}")
    return ",".join(entries)


def _user_path(username: Any) -> str:
    # The @ in front keeps an account named "batch" or "posts" off the batch
    # routes; the API takes it off again.
    return f"/v1/users/@{_username(username)}"


def _repairable(fn: Callable[..., dict]) -> Callable[..., dict]:
    """Give a bad argument back as data, like an API error, so the model can repair the call."""

    @functools.wraps(fn)
    def wrapper(*args: Any, **kwargs: Any) -> dict:
        try:
            return fn(*args, **kwargs)
        except _BadArgument as err:
            return _bad_request(str(err))

    return wrapper


class IgdataapiToolSpec(BaseToolSpec):
    """Read public Instagram data: profiles, the newest posts of an account,
    single posts and reels, and the comments of a post (beta).

    Read-only. No posting, no likes, no direct messages, no private data, no
    Instagram login: only what a logged-out visitor of instagram.com sees.
    Fields that a logged-out visitor does not see are null and named in the
    ``unavailable`` array of the object. Each call to Instagram costs 20
    credits, whatever the number of items it gives.

    Args:
        api_key: Key from https://igdataapi.com/dashboard (it starts with
            ``ig_live_``). Read from ``IGDATAAPI_KEY`` when not given.
    """

    spec_functions = [
        "get_user",
        "get_users",
        "get_user_posts",
        "get_users_posts",
        "get_post",
        "get_posts",
        "get_post_comments",
        "get_balance",
    ]

    def __init__(self, api_key: Optional[str] = None, **client_kwargs: Any) -> None:
        self.client = IgdataapiClient(api_key, **client_kwargs)

    # --- users -----------------------------------------------------------

    @_repairable
    def get_user(self, username: str, fresh: Optional[bool] = None) -> dict:
        """Read the public profile of one Instagram account. Costs 20 credits.

        Gives the full name, bio, link, the counts of followers, following and
        posts, whether the account is private, verified or a business, its
        category and profile picture. A private account still gives its
        profile. Fields a logged-out visitor does not see are null and named in
        unavailable.

        Args:
            username: Instagram username, with or without the leading @, in any
                case (for example natgeo): 1 to 30 letters, digits, dots or
                underscores.
            fresh: Read Instagram again and skip the cache. Costs double for a
                call that has a cached copy. Leave it off unless the data must
                be seconds old.
        """
        return self.client.get(_user_path(username), {"fresh": fresh})

    @_repairable
    def get_users(self, usernames: List[str], fresh: Optional[bool] = None) -> dict:
        """Read up to 100 Instagram profiles in ONE call, by username.

        Costs the same as single reads (20 credits per profile found) but takes
        one round trip. Usernames that do not exist are listed in errors with a
        reason and cost nothing.

        Args:
            usernames: 1 to 100 usernames, with or without the @.
            fresh: Skip the cache. Costs double for a profile with a cached copy.
        """
        return self.client.get(
            "/v1/users/batch", {"usernames": _many(usernames, _username, MAX_USERS, "username"), "fresh": fresh}
        )

    @_repairable
    def get_user_posts(self, username: str, cursor: Optional[str] = None, fresh: Optional[bool] = None) -> dict:
        """Read the newest posts of one Instagram account. Costs 20 credits per page.

        Gives 12 posts a page, newest first, with caption, hashtags, mentions,
        owner and one cover image. Pass next_cursor back as cursor for the next
        page. The time, likes, comments count, location and tagged accounts of a
        post are null here: read the post with get_post or get_posts for them.
        An empty page is free. A private account gives not_found with reason
        private, free.

        Args:
            username: Instagram username, with or without the @.
            cursor: next_cursor from the previous page. Leave it out for the
                first page.
            fresh: Skip the cache. Costs double for a page with a cached copy.
        """
        return self.client.get(f"{_user_path(username)}/posts", {"cursor": cursor, "fresh": fresh})

    @_repairable
    def get_users_posts(self, usernames: List[str], fresh: Optional[bool] = None) -> dict:
        """Read the newest posts of up to 20 Instagram accounts in ONE call.

        One entry per account, in input order, each with username, posts and
        next_cursor when there is one. Costs 20 credits per account with posts;
        an account with no posts, a private one or one that does not exist costs
        nothing (the last two are listed in errors with a reason).

        Args:
            usernames: 1 to 20 usernames, with or without the @.
            fresh: Skip the cache. Costs double for a page with a cached copy.
        """
        return self.client.get(
            "/v1/users/posts/batch",
            {"usernames": _many(usernames, _username, MAX_USERS_POSTS, "username"), "fresh": fresh},
        )

    # --- posts -----------------------------------------------------------

    @_repairable
    def get_post(self, shortcode: str, fresh: Optional[bool] = None) -> dict:
        """Read one Instagram post or reel. Costs 20 credits.

        Gives the type (image, video, carousel), caption, hashtags, mentions,
        time, counts of likes, comments and video views, owner, location, tagged
        users and media. Media URLs expire at expires_at; do not give them as
        lasting links. Fields a logged-out visitor does not see are null and
        named in unavailable.

        Args:
            shortcode: The shortcode of the post (the part after /p/ or /reel/
                in its address; case-sensitive), or the whole address, such as
                https://www.instagram.com/p/SHORTCODE/.
            fresh: Skip the cache. Costs double for a post with a cached copy.
        """
        return self.client.get(f"/v1/posts/{_shortcode(shortcode)}", {"fresh": fresh})

    @_repairable
    def get_posts(self, shortcodes: List[str], fresh: Optional[bool] = None) -> dict:
        """Read up to 100 Instagram posts or reels in ONE call.

        Costs the same as single reads (20 credits per post found) but takes one
        round trip. Missing, private or hidden posts are listed in errors with a
        reason and cost nothing.

        Args:
            shortcodes: 1 to 100 shortcodes or post addresses.
            fresh: Skip the cache. Costs double for a post with a cached copy.
        """
        return self.client.get(
            "/v1/posts/batch", {"shortcodes": _many(shortcodes, _shortcode, MAX_POSTS, "shortcode"), "fresh": fresh}
        )

    @_repairable
    def get_post_comments(self, shortcode: str, fresh: Optional[bool] = None) -> dict:
        """BETA. Read the comments of one Instagram post. Costs 20 credits per call.

        Gives the 9-12 newest comments that the logged-out page of the post
        holds, with text, time, likes and owner. No cursor and no replies. A post with no comments on
        its page is free.

        Args:
            shortcode: The shortcode of the post, or its address.
            fresh: Skip the cache. Costs double for a call with a cached copy.
        """
        return self.client.get(f"/v1/posts/{_shortcode(shortcode)}/comments", {"fresh": fresh})

    # --- account ---------------------------------------------------------

    def get_balance(self) -> dict:
        """Read the credits left on this igdataapi key and its rate limit. Free.

        Call it before a large read to check the budget covers the plan: each
        call to Instagram costs 20 credits.
        """
        return self.client.get("/v1/me")
