from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="User")


@_attrs_define
class User:
    """A profile, as a logged-out visitor sees it. Fields that Instagram does not show are `null`, and their
    names are in `unavailable`. On 15 Dec 2026, `is_business` and `category` are always null, and `posts`
    is null when Instagram shows the count only rounded ("1.2K posts").

        Attributes:
            id (str): The numeric account id. It stays the same when the username changes. Example: 787132.
            username (str): The name in the address of the profile Example: natgeo.
            full_name (str): The display name. Empty when the account has none. Example: National Geographic.
            biography (str): The text of the profile. Empty when the account has none.
            external_url (None | str): The first link of the profile
            followers (int | None):  Example: 280000000.
            following (int | None):  Example: 150.
            posts (int | None): The posts of the account. Null when Instagram shows the count only rounded. Example: 31000.
            is_private (bool): `true`: Instagram shows the profile, but not its posts, to a logged-out visitor. The posts of
                a private
                account are a `404` with reason `private`, free.
            is_verified (bool):
            is_business (bool | None): Always null on 15 Dec 2026: the logged-out page does not show it.
            category (None | str): Always null on 15 Dec 2026: the logged-out page does not show it.
            profile_pic_url (str): The profile picture (150 x 150) on the Instagram CDN. It stops working at
                `profile_pic_expires_at`.
            profile_pic_expires_at (datetime.datetime | None):
            url (str):  Example: https://www.instagram.com/natgeo/.
            unavailable (list[str]): The names of the fields that are null because Instagram does not show them to a logged-
                out visitor. Example: ['is_business', 'category'].
            collected_at (datetime.datetime): When we read this object from Instagram: UTC, whole seconds. A response from
                cache (`"cache": "hit"`)
                keeps the time of its own read; `fresh=true` gives a new read and a new time.
                 Example: 2026-12-15T08:55:12Z.
    """

    id: str
    username: str
    full_name: str
    biography: str
    external_url: None | str
    followers: int | None
    following: int | None
    posts: int | None
    is_private: bool
    is_verified: bool
    is_business: bool | None
    category: None | str
    profile_pic_url: str
    profile_pic_expires_at: datetime.datetime | None
    url: str
    unavailable: list[str]
    collected_at: datetime.datetime
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        username = self.username

        full_name = self.full_name

        biography = self.biography

        external_url: None | str
        external_url = self.external_url

        followers: int | None
        followers = self.followers

        following: int | None
        following = self.following

        posts: int | None
        posts = self.posts

        is_private = self.is_private

        is_verified = self.is_verified

        is_business: bool | None
        is_business = self.is_business

        category: None | str
        category = self.category

        profile_pic_url = self.profile_pic_url

        profile_pic_expires_at: None | str
        if isinstance(self.profile_pic_expires_at, datetime.datetime):
            profile_pic_expires_at = self.profile_pic_expires_at.isoformat()
        else:
            profile_pic_expires_at = self.profile_pic_expires_at

        url = self.url

        unavailable = self.unavailable

        collected_at = self.collected_at.isoformat()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "username": username,
                "full_name": full_name,
                "biography": biography,
                "external_url": external_url,
                "followers": followers,
                "following": following,
                "posts": posts,
                "is_private": is_private,
                "is_verified": is_verified,
                "is_business": is_business,
                "category": category,
                "profile_pic_url": profile_pic_url,
                "profile_pic_expires_at": profile_pic_expires_at,
                "url": url,
                "unavailable": unavailable,
                "collected_at": collected_at,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        id = d.pop("id")

        username = d.pop("username")

        full_name = d.pop("full_name")

        biography = d.pop("biography")

        def _parse_external_url(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        external_url = _parse_external_url(d.pop("external_url"))

        def _parse_followers(data: object) -> int | None:
            if data is None:
                return data
            return cast(int | None, data)

        followers = _parse_followers(d.pop("followers"))

        def _parse_following(data: object) -> int | None:
            if data is None:
                return data
            return cast(int | None, data)

        following = _parse_following(d.pop("following"))

        def _parse_posts(data: object) -> int | None:
            if data is None:
                return data
            return cast(int | None, data)

        posts = _parse_posts(d.pop("posts"))

        is_private = d.pop("is_private")

        is_verified = d.pop("is_verified")

        def _parse_is_business(data: object) -> bool | None:
            if data is None:
                return data
            return cast(bool | None, data)

        is_business = _parse_is_business(d.pop("is_business"))

        def _parse_category(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        category = _parse_category(d.pop("category"))

        profile_pic_url = d.pop("profile_pic_url")

        def _parse_profile_pic_expires_at(data: object) -> datetime.datetime | None:
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                profile_pic_expires_at_type_0 = datetime.datetime.fromisoformat(data)

                return profile_pic_expires_at_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None, data)

        profile_pic_expires_at = _parse_profile_pic_expires_at(d.pop("profile_pic_expires_at"))

        url = d.pop("url")

        unavailable = cast(list[str], d.pop("unavailable"))

        collected_at = datetime.datetime.fromisoformat(d.pop("collected_at"))

        user = cls(
            id=id,
            username=username,
            full_name=full_name,
            biography=biography,
            external_url=external_url,
            followers=followers,
            following=following,
            posts=posts,
            is_private=is_private,
            is_verified=is_verified,
            is_business=is_business,
            category=category,
            profile_pic_url=profile_pic_url,
            profile_pic_expires_at=profile_pic_expires_at,
            url=url,
            unavailable=unavailable,
            collected_at=collected_at,
        )

        user.additional_properties = d
        return user

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
