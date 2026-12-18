from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar
from uuid import UUID

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.meta_cache import MetaCache

if TYPE_CHECKING:
    from ..models.post import Post


T = TypeVar("T", bound="PostResponse")


@_attrs_define
class PostResponse:
    """
    Attributes:
        items (int): Objects returned.
        credits_charged (float): 20 for a read of Instagram, 10 from cache, 40 with `fresh=true` over a cached copy, 0
            for an empty page. Example: 20.
        balance_remaining (float):  Example: 79980.
        cache (MetaCache): `miss`: read from Instagram, normal price. `hit`: from cache, half price. `bypass`:
            `fresh=true` skipped a cached copy, 2x.
        request_id (UUID):
        data (Post): A post: an image, a video or reel, or a carousel.

            **A single post** (`/v1/posts/{shortcode}`, `/v1/posts/batch`) has all the fields that the logged-out
            post page shows: `taken_at`, `likes` (null when the owner hides the counts), `comments_count`,
            `location`, `tagged_users`, and `media` with one item for each slide of a carousel, with width and
            height.

            **A post in a list of posts** (`/v1/users/{username}/posts`, `/v1/users/posts/batch`) has only `id`,
            `shortcode`, `url`, `type`, `product_type`, `caption`, `hashtags`, `mentions`, `owner` and one `media`
            item: the cover image, with no size. `taken_at`, `likes`, `comments_count`, `location` and
            `tagged_users` are null there and named in `unavailable`. Read the post by its shortcode for them.

            `video_views` and `video_plays` are null for all posts on 15 Dec 2026: the logged-out page has no view
            or play count.
    """

    items: int
    credits_charged: float
    balance_remaining: float
    cache: MetaCache
    request_id: UUID
    data: Post
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        items = self.items

        credits_charged = self.credits_charged

        balance_remaining = self.balance_remaining

        cache = self.cache.value

        request_id = str(self.request_id)

        data = self.data.to_dict()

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
        from ..models.post import Post  # noqa: PLC0415

        d = dict(src_dict)
        items = d.pop("items")

        credits_charged = d.pop("credits_charged")

        balance_remaining = d.pop("balance_remaining")

        cache = MetaCache(d.pop("cache"))

        request_id = UUID(d.pop("request_id"))

        data = Post.from_dict(d.pop("data"))

        post_response = cls(
            items=items,
            credits_charged=credits_charged,
            balance_remaining=balance_remaining,
            cache=cache,
            request_id=request_id,
            data=data,
        )

        post_response.additional_properties = d
        return post_response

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
