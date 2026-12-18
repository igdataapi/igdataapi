from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="GetPostsBody")


@_attrs_define
class GetPostsBody:
    """
    Attributes:
        shortcodes (list[str]): Shortcodes or the addresses of posts or reels. Example: ['DBx1a2B3c4D',
            'https://www.instagram.com/reel/DCy5e6F7g8H/'].
    """

    shortcodes: list[str]
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        shortcodes = self.shortcodes

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "shortcodes": shortcodes,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        shortcodes = cast(list[str], d.pop("shortcodes"))

        get_posts_body = cls(
            shortcodes=shortcodes,
        )

        get_posts_body.additional_properties = d
        return get_posts_body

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
