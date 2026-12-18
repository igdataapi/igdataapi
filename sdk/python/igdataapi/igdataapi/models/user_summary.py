from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="UserSummary")


@_attrs_define
class UserSummary:
    """A short profile: the owner of a post or of a comment. In a post of a list of posts, the owner of a collab
    post can be the other account, with only `id` and `username`. In a comment, `full_name` is null.

        Attributes:
            id (str):  Example: 787132.
            username (str):  Example: natgeo.
            full_name (None | str):  Example: National Geographic.
            is_verified (bool | None):
            profile_pic_url (None | str):
    """

    id: str
    username: str
    full_name: None | str
    is_verified: bool | None
    profile_pic_url: None | str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        username = self.username

        full_name: None | str
        full_name = self.full_name

        is_verified: bool | None
        is_verified = self.is_verified

        profile_pic_url: None | str
        profile_pic_url = self.profile_pic_url

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "username": username,
                "full_name": full_name,
                "is_verified": is_verified,
                "profile_pic_url": profile_pic_url,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        id = d.pop("id")

        username = d.pop("username")

        def _parse_full_name(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        full_name = _parse_full_name(d.pop("full_name"))

        def _parse_is_verified(data: object) -> bool | None:
            if data is None:
                return data
            return cast(bool | None, data)

        is_verified = _parse_is_verified(d.pop("is_verified"))

        def _parse_profile_pic_url(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        profile_pic_url = _parse_profile_pic_url(d.pop("profile_pic_url"))

        user_summary = cls(
            id=id,
            username=username,
            full_name=full_name,
            is_verified=is_verified,
            profile_pic_url=profile_pic_url,
        )

        user_summary.additional_properties = d
        return user_summary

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
