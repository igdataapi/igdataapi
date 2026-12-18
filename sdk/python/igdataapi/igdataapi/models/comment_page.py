from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar
from uuid import UUID

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.meta_cache import MetaCache

if TYPE_CHECKING:
    from ..models.comment import Comment


T = TypeVar("T", bound="CommentPage")


@_attrs_define
class CommentPage:
    """
    Attributes:
        items (int): Objects returned.
        credits_charged (float): 20 for a read of Instagram, 10 from cache, 40 with `fresh=true` over a cached copy, 0
            for an empty page. Example: 20.
        balance_remaining (float):  Example: 79980.
        cache (MetaCache): `miss`: read from Instagram, normal price. `hit`: from cache, half price. `bypass`:
            `fresh=true` skipped a cached copy, 2x.
        request_id (UUID):
        data (list[Comment]): The 9-12 newest comments that the logged-out post page holds. No next page.
    """

    items: int
    credits_charged: float
    balance_remaining: float
    cache: MetaCache
    request_id: UUID
    data: list[Comment]
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        items = self.items

        credits_charged = self.credits_charged

        balance_remaining = self.balance_remaining

        cache = self.cache.value

        request_id = str(self.request_id)

        data = []
        for data_item_data in self.data:
            data_item = data_item_data.to_dict()
            data.append(data_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "items": items,
                "credits_charged": credits_charged,
                "balance_remaining": balance_remaining,
                "cache": cache,
                "request_id": request_id,
                "data": data,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.comment import Comment  # noqa: PLC0415

        d = dict(src_dict)
        items = d.pop("items")

        credits_charged = d.pop("credits_charged")

        balance_remaining = d.pop("balance_remaining")

        cache = MetaCache(d.pop("cache"))

        request_id = UUID(d.pop("request_id"))

        data = []
        _data = d.pop("data")
        for data_item_data in _data:
            data_item = Comment.from_dict(data_item_data)

            data.append(data_item)

        comment_page = cls(
            items=items,
            credits_charged=credits_charged,
            balance_remaining=balance_remaining,
            cache=cache,
            request_id=request_id,
            data=data,
        )

        comment_page.additional_properties = d
        return comment_page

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
