# igdataapi

Typed TypeScript client for [igdataapi.com](https://igdataapi.com), a read-only API for public Instagram data.
Generated from the API's OpenAPI document, so every endpoint, parameter and response type is here.
No Instagram login: you get what a logged-out visitor of instagram.com sees. Not affiliated with or endorsed by
Instagram or Meta.

```bash
npm install igdataapi
```

```ts
import { igdataapi } from 'igdataapi';

const api = igdataapi({ apiKey: process.env.IGDATAAPI_KEY! });

const { data: profile } = await api.getUser({ path: { username: 'natgeo' } });
console.log(profile?.data.followers, profile?.credits_charged);

const { data: page } = await api.getUserPosts({ path: { username: 'natgeo' } });
for (const p of page?.data ?? []) console.log(p.shortcode, p.type, p.caption);
const { data: next } = page?.next_cursor
  ? await api.getUserPosts({ path: { username: 'natgeo' }, query: { cursor: page.next_cursor } })
  : { data: undefined };

const first = page?.data[0];
if (first) {
  const { data: post } = await api.getPost({ path: { shortcode: first.shortcode } });
  console.log(post?.data.taken_at, post?.data.likes, post?.data.comments_count);

  const { data: comments } = await api.getPostComments({ path: { shortcode: first.shortcode } });
  for (const c of comments?.data ?? []) console.log(c.owner.username, c.text);
}

const { data: many } = await api.getUsers({ body: { usernames: ['natgeo', 'nasa'] } });
console.log(many?.items, many?.errors);

const { data: feeds } = await api.getUsersPosts({ body: { usernames: ['natgeo', 'nasa'] } });
for (const f of feeds?.data ?? []) console.log(f.username, f.posts.length, f.next_cursor);
```

Every call returns `{ data, error, response }`. On a non-2xx status `data` is undefined and `error` holds the
API error with its `code` (`no_credits`, `not_found`, `rate_limited`, ...). Works in Node 18+, Bun, Deno,
browsers and edge runtimes; it uses `fetch`.

Methods: `getMe`, `listPacks`, `createCheckout`, `getUser`, `getUsers`, `getUserPosts`, `getUsersPosts`,
`getPost`, `getPosts`, `getPostComments` (beta).

Price: 20 credits per call (one read of Instagram), 10 from cache; in a batch, 20 per profile, post or account
page found. Failures and empty pages are free.

A `username` is taken with or without `@`, in any case. A `shortcode` is the part after `/p/` or `/reel/` in
the address of a post; the address itself (URL-encoded) is also accepted. `getUserPosts` gives 12 posts a page,
newest first: pass `next_cursor` back as `query.cursor`. A post in that list has fewer fields (no time, likes,
comments count, location or tagged accounts, and one cover image): `getPost` or `getPosts` (up to 100) gives
the full post. `getPostComments` (beta) gives the 9-12 newest comments of the post page, with no next page.
Fields that Instagram does not show to a logged-out visitor are `null` and named in `unavailable`. Media URLs
expire (`expires_at`): store the file, not the URL.

Docs: https://igdataapi.com/docs. API reference: https://igdataapi.com/reference.
