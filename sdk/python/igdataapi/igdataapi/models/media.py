from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.media_type import MediaType

T = TypeVar("T", bound="Media")


@_attrs_define
class Media:
    """One image or video. The URL is on the Instagram CDN and stops working at `expires_at`: on 15 Dec 2026,
    about 4 days after the read for an image and 1 to 2 days for a video. Store the file, not the URL.

        Attributes:
            type_ (MediaType):
            url (str):
            width (int | None): Null in a post of a list of posts (the cover image has no size there). Example: 1080.
            height (int | None):  Example: 1350.
            expires_at (datetime.datetime | None):
            accessibility_caption (None | str): The alt text of an image
    """

    type_: MediaType
    url: str
    width: int | None
    height: int | None
    expires_at: datetime.datetime | None
    accessibility_caption: None | str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        type_ = self.type_.value

        url = self.url

        width: int | None
        width = self.width

        height: int | None
        height = self.height

        expires_at: None | str
        if isinstance(self.expires_at, datetime.datetime):
            expires_at = self.expires_at.isoformat()
        else:
            expires_at = self.expires_at

        accessibility_caption: None | str
        accessibility_caption = self.accessibility_caption

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "type": type_,
                "url": url,
                "width": width,
                "height": height,
                "expires_at": expires_at,
                "accessibility_caption": accessibility_caption,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        type_ = MediaType(d.pop("type"))

        url = d.pop("url")

        def _parse_width(data: object) -> int | None:
            if data is None:
                return data
            return cast(int | None, data)

        width = _parse_width(d.pop("width"))

        def _parse_height(data: object) -> int | None:
            if data is None:
                return data
            return cast(int | None, data)

        height = _parse_height(d.pop("height"))

        def _parse_expires_at(data: object) -> datetime.datetime | None:
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                expires_at_type_0 = datetime.datetime.fromisoformat(data)

                return expires_at_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None, data)

        expires_at = _parse_expires_at(d.pop("expires_at"))

        def _parse_accessibility_caption(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        accessibility_caption = _parse_accessibility_caption(d.pop("accessibility_caption"))

        media = cls(
            type_=type_,
            url=url,
            width=width,
            height=height,
            expires_at=expires_at,
            accessibility_caption=accessibility_caption,
        )

        media.additional_properties = d
        return media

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
