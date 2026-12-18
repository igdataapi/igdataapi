from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.user_summary import UserSummary


T = TypeVar("T", bound="Comment")


@_attrs_define
class Comment:
    """Beta. One comment of a post. `owner.full_name` and `replies_count` are null on 15 Dec 2026.

    Attributes:
        id (str):
        text (str):
        created_at (datetime.datetime | None):
        likes (int | None):
        owner (UserSummary): A short profile: the owner of a post or of a comment. In a post of a list of posts, the
            owner of a collab
            post can be the other account, with only `id` and `username`. In a comment, `full_name` is null.
        replies_count (int | None): Always null on 15 Dec 2026.
        collected_at (datetime.datetime):  Example: 2026-12-15T08:55:12Z.
    """

    id: str
    text: str
    created_at: datetime.datetime | None
    likes: int | None
    owner: UserSummary
    replies_count: int | None
    collected_at: datetime.datetime
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        text = self.text

        created_at: None | str
        if isinstance(self.created_at, datetime.datetime):
            created_at = self.created_at.isoformat()
        else:
            created_at = self.created_at

        likes: int | None
        likes = self.likes

        owner = self.owner.to_dict()

        replies_count: int | None
        replies_count = self.replies_count

        collected_at = self.collected_at.isoformat()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "text": text,
                "created_at": created_at,
                "likes": likes,
                "owner": owner,
                "replies_count": replies_count,
                "collected_at": collected_at,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.user_summary import UserSummary  # noqa: PLC0415

        d = dict(src_dict)
        id = d.pop("id")

        text = d.pop("text")

        def _parse_created_at(data: object) -> datetime.datetime | None:
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                created_at_type_0 = datetime.datetime.fromisoformat(data)

                return created_at_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None, data)

        created_at = _parse_created_at(d.pop("created_at"))

        def _parse_likes(data: object) -> int | None:
            if data is None:
                return data
            return cast(int | None, data)

        likes = _parse_likes(d.pop("likes"))

        owner = UserSummary.from_dict(d.pop("owner"))

        def _parse_replies_count(data: object) -> int | None:
            if data is None:
                return data
            return cast(int | None, data)

        replies_count = _parse_replies_count(d.pop("replies_count"))

        collected_at = datetime.datetime.fromisoformat(d.pop("collected_at"))

        comment = cls(
            id=id,
            text=text,
            created_at=created_at,
            likes=likes,
            owner=owner,
            replies_count=replies_count,
            collected_at=collected_at,
        )

        comment.additional_properties = d
        return comment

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
