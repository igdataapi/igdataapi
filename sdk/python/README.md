# igdataapi (Python)

Typed Python client for [igdataapi.com](https://igdataapi.com), a read-only API for public Instagram data.
Generated from the API's OpenAPI document with `openapi-python-client`; the package lives in `igdataapi/`.
No Instagram login: you get what a logged-out visitor of instagram.com sees. Not affiliated with or endorsed by
Instagram or Meta.

```bash
pip install igdataapi
```

```python
import os

from igdataapi import AuthenticatedClient
from igdataapi.api.posts import get_post, get_post_comments, get_posts
from igdataapi.api.users import get_user, get_user_posts, get_users, get_users_posts
from igdataapi.models import (
    CommentPage,
    GetPostsBody,
    GetUsersBody,
    GetUsersPostsBody,
    PostBatch,
    PostPage,
    PostResponse,
    UserBatch,
    UserPostsBatch,
    UserResponse,
)

client = AuthenticatedClient(
    base_url="https://api.igdataapi.com",
    token=os.environ["IGDATAAPI_KEY"],
    prefix="",
    auth_header_name="x-api-key",
)

profile = get_user.sync("natgeo", client=client)
if isinstance(profile, UserResponse):
    print(profile.data.followers, profile.credits_charged)

page = get_user_posts.sync("natgeo", client=client)
if isinstance(page, PostPage):
    for p in page.data:
        print(p.shortcode, p.type, p.caption)
    if page.next_cursor:
        more = get_user_posts.sync("natgeo", client=client, cursor=page.next_cursor)

    first = page.data[0].shortcode if page.data else None
    if first:
        post = get_post.sync(first, client=client)
        if isinstance(post, PostResponse):
            print(post.data.taken_at, post.data.likes, post.data.comments_count)
        comments = get_post_comments.sync(first, client=client)
        if isinstance(comments, CommentPage):
            for c in comments.data:
                print(c.owner.username, c.text)

many = get_users.sync(client=client, body=GetUsersBody(usernames=["natgeo", "nasa"]))
if isinstance(many, UserBatch):
    print(many.items, many.errors)

feeds = get_users_posts.sync(client=client, body=GetUsersPostsBody(usernames=["natgeo", "nasa"]))
if isinstance(feeds, UserPostsBatch):
    for f in feeds.data:
        print(f.username, len(f.posts))

posts = get_posts.sync(client=client, body=GetPostsBody(shortcodes=["https://www.instagram.com/p/DBx1a2B3c4D/"]))
if isinstance(posts, PostBatch):
    print(posts.items, posts.errors)
```

Modules: `api.users` (`get_user`, `get_users`, `get_user_posts`, `get_users_posts`), `api.posts` (`get_post`,
`get_posts`, `get_post_comments`), `api.account` (`get_me`) and `api.billing` (`list_packs`,
`create_checkout`).

Each operation module has `sync`, `sync_detailed`, `asyncio` and `asyncio_detailed`. The `_detailed` forms
return the status code and headers too. The plain forms return the parsed body: on a 200 the model of the
answer (`UserResponse`, `PostPage`, `PostResponse`, `UserBatch`, ...), on an error status an `Error` model
with the `code`, and `None` on a status the API reference does not list. Check the type with `isinstance`, as
above.

Price: 20 credits per call (one read of Instagram), 10 from cache; in a batch, 20 per profile, post or account
page found. Failures and empty pages are free.

A username is taken with or without `@`, in any case. A shortcode is the part after `/p/` or `/reel/` in the
address of a post; the address itself is also accepted. `get_user_posts` gives 12 posts a page, newest first:
pass `next_cursor` back as `cursor`. A post in that list has fewer fields (no time, likes, comments count,
location or tagged accounts, and one cover image): `get_post` or `get_posts` (up to 100) gives the full post.
`get_post_comments` (beta) gives the 9-12 newest comments of the post page, with no next page. Fields that
Instagram does not show to a logged-out visitor are `None` and named in `unavailable`. Media URLs expire
(`expires_at`): store the file, not the URL.

Docs: https://igdataapi.com/docs. API reference: https://igdataapi.com/reference.

## Regenerate

`../generate.sh` regenerates both SDKs (in Docker: see `../README.md`). The Python half alone, with the same
pinned generator:

```bash
cd sdk/python && uv tool run --from 'openapi-python-client==0.29.*' openapi-python-client generate \
  --path ../../openapi.yaml --config config.yaml --output-path igdataapi --overwrite
../patch-python-metadata.sh
```
