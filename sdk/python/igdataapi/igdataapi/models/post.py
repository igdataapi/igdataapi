from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.post_type import PostType

if TYPE_CHECKING:
    from ..models.location import Location
    from ..models.media import Media
    from ..models.user_summary import UserSummary


T = TypeVar("T", bound="Post")


@_attrs_define
class Post:
    """A post: an image, a video or reel, or a carousel.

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

        Attributes:
            id (str): The numeric media id.
            shortcode (str):  Example: DBx1a2B3c4D.
            url (str):  Example: https://www.instagram.com/p/DBx1a2B3c4D/.
            type_ (PostType):
            product_type (None | str): As Instagram names it, for example `feed`, `clips` (a reel) or `carousel_container`.
                Example: clips.
            caption (None | str):
            hashtags (list[str]): The hashtags of the caption Example: ['wildlife'].
            mentions (list[str]): The accounts named in the caption Example: ['natgeotravel'].
            taken_at (datetime.datetime | None): When the post was published. Null in a list of posts.
            likes (int | None): Null when the owner hides the counts
            comments_count (int | None): Null in a list of posts.
            video_views (int | None): Always null on 15 Dec 2026.
            video_plays (int | None): Always null on 15 Dec 2026.
            owner (UserSummary): A short profile: the owner of a post or of a comment. In a post of a list of posts, the
                owner of a collab
                post can be the other account, with only `id` and `username`. In a comment, `full_name` is null.
            location (Location | None): The place of the post, or null. Always null in a list of posts.
            media (list[Media]):
            tagged_users (list[str] | None): The usernames tagged in the media, once each over all slides. Null in a list of
                posts.
            unavailable (list[str]):  Example: ['video_views', 'video_plays'].
            collected_at (datetime.datetime):  Example: 2026-12-15T08:55:12Z.
    """

    id: str
    shortcode: str
    url: str
    type_: PostType
    product_type: None | str
    caption: None | str
    hashtags: list[str]
    mentions: list[str]
    taken_at: datetime.datetime | None
    likes: int | None
    comments_count: int | None
    video_views: int | None
    video_plays: int | None
    owner: UserSummary
    location: Location | None
    media: list[Media]
    tagged_users: list[str] | None
    unavailable: list[str]
    collected_at: datetime.datetime
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.location import Location  # noqa: PLC0415

        id = self.id

        shortcode = self.shortcode

        url = self.url

        type_ = self.type_.value

        product_type: None | str
        product_type = self.product_type

        caption: None | str
        caption = self.caption

        hashtags = self.hashtags

        mentions = self.mentions

        taken_at: None | str
        if isinstance(self.taken_at, datetime.datetime):
            taken_at = self.taken_at.isoformat()
        else:
            taken_at = self.taken_at

        likes: int | None
        likes = self.likes

        comments_count: int | None
        comments_count = self.comments_count

        video_views: int | None
        video_views = self.video_views

        video_plays: int | None
        video_plays = self.video_plays

        owner = self.owner.to_dict()

        location: dict[str, Any] | None
        if isinstance(self.location, Location):
            location = self.location.to_dict()
        else:
            location = self.location

        media = []
        for media_item_data in self.media:
            media_item = media_item_data.to_dict()
            media.append(media_item)

        tagged_users: list[str] | None
        if isinstance(self.tagged_users, list):
            tagged_users = self.tagged_users

        else:
            tagged_users = self.tagged_users

        unavailable = self.unavailable

        collected_at = self.collected_at.isoformat()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "shortcode": shortcode,
                "url": url,
                "type": type_,
                "product_type": product_type,
                "caption": caption,
                "hashtags": hashtags,
                "mentions": mentions,
                "taken_at": taken_at,
                "likes": likes,
                "comments_count": comments_count,
                "video_views": video_views,
                "video_plays": video_plays,
                "owner": owner,
                "location": location,
                "media": media,
                "tagged_users": tagged_users,
                "unavailable": unavailable,
                "collected_at": collected_at,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.location import Location  # noqa: PLC0415
        from ..models.media import Media  # noqa: PLC0415
        from ..models.user_summary import UserSummary  # noqa: PLC0415

        d = dict(src_dict)
        id = d.pop("id")

        shortcode = d.pop("shortcode")

        url = d.pop("url")

        type_ = PostType(d.pop("type"))

        def _parse_product_type(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        product_type = _parse_product_type(d.pop("product_type"))

        def _parse_caption(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        caption = _parse_caption(d.pop("caption"))

        hashtags = cast(list[str], d.pop("hashtags"))

        mentions = cast(list[str], d.pop("mentions"))

        def _parse_taken_at(data: object) -> datetime.datetime | None:
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                taken_at_type_0 = datetime.datetime.fromisoformat(data)

                return taken_at_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None, data)

        taken_at = _parse_taken_at(d.pop("taken_at"))

        def _parse_likes(data: object) -> int | None:
            if data is None:
                return data
            return cast(int | None, data)

        likes = _parse_likes(d.pop("likes"))

        def _parse_comments_count(data: object) -> int | None:
            if data is None:
                return data
            return cast(int | None, data)

        comments_count = _parse_comments_count(d.pop("comments_count"))

        def _parse_video_views(data: object) -> int | None:
            if data is None:
                return data
            return cast(int | None, data)

        video_views = _parse_video_views(d.pop("video_views"))

        def _parse_video_plays(data: object) -> int | None:
            if data is None:
                return data
            return cast(int | None, data)

        video_plays = _parse_video_plays(d.pop("video_plays"))

        owner = UserSummary.from_dict(d.pop("owner"))

        def _parse_location(data: object) -> Location | None:
            if data is None:
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                location_type_0 = Location.from_dict(data)

                return location_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(Location | None, data)

        location = _parse_location(d.pop("location"))

        media = []
        _media = d.pop("media")
        for media_item_data in _media:
            media_item = Media.from_dict(media_item_data)

            media.append(media_item)

        def _parse_tagged_users(data: object) -> list[str] | None:
            if data is None:
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                tagged_users_type_0 = cast(list[str], data)

                return tagged_users_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[str] | None, data)

        tagged_users = _parse_tagged_users(d.pop("tagged_users"))

        unavailable = cast(list[str], d.pop("unavailable"))

        collected_at = datetime.datetime.fromisoformat(d.pop("collected_at"))

        post = cls(
            id=id,
            shortcode=shortcode,
            url=url,
            type_=type_,
            product_type=product_type,
            caption=caption,
            hashtags=hashtags,
            mentions=mentions,
            taken_at=taken_at,
            likes=likes,
            comments_count=comments_count,
            video_views=video_views,
            video_plays=video_plays,
            owner=owner,
            location=location,
            media=media,
            tagged_users=tagged_users,
            unavailable=unavailable,
            collected_at=collected_at,
        )

        post.additional_properties = d
        return post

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
