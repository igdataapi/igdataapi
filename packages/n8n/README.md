# n8n-nodes-igdataapi

An [n8n](https://n8n.io) community node for [igdataapi.com](https://igdataapi.com), an API for public Instagram
data. Profiles, the newest posts of an account, single posts and reels, and the comments of a post (beta).

Read-only by design. No posting, no likes, no direct messages, no private data, and no Instagram login: the
node reads only what a logged-out visitor of instagram.com sees. Fields that a logged-out visitor does not see
are `null`, and their names are in the `unavailable` array of the object. There are no stories, no search, no
hashtag pages, no follower or following lists and no media downloads.
Not affiliated with or endorsed by Instagram or Meta.

## Install

In n8n: **Settings → Community nodes → Install**, then enter `n8n-nodes-igdataapi`.

Self-hosted, by hand:

```bash
npm install n8n-nodes-igdataapi
```

## Credentials

Get a key at [igdataapi.com/dashboard](https://igdataapi.com/dashboard). New keys start with 1,000 free credits
(50 calls) and no card. In n8n add an **igdataapi API** credential and paste the key (it starts with
`ig_live_`). The credential test calls `/v1/me`, which is free and reports the balance, so a green tick also
proves the key has credits.

## Operations

Each operation has the name of the matching tool of the hosted MCP server, so a flow and an agent speak of the
same reads.

**User**

| Operation | MCP tool | Reads | Credits |
|---|---|---|---|
| Get | `get_user` | One profile, by username | 20 |
| Get Many | `get_users` | Up to 100 profiles in one request | 20 per profile found |
| Get Posts | `get_user_posts` | The posts of an account, newest first, 12 a page, with `next_cursor` | 20 per page |
| Get Posts of Many | `get_users_posts` | The newest posts of up to 20 accounts in one request; one item per account | 20 per account with posts |

**Post**

| Operation | MCP tool | Reads | Credits |
|---|---|---|---|
| Get | `get_post` | One post or reel, by shortcode or address | 20 |
| Get Many | `get_posts` | Up to 100 posts in one request | 20 per post found |
| Get Comments (Beta) | `get_post_comments` | The comments that the logged-out page of a post holds; no next page | 20 per call |

**Account**

| Operation | MCP tool | Reads | Credits |
|---|---|---|---|
| Get Balance | `get_balance` | Credits left and the rate limit | free |

The price is per call (one read of Instagram), not per item: a page of 12 posts costs 20 credits, the same as
one profile. In a batch, each profile, post or account page that is found costs 20. Empty results and failed
requests cost nothing: a page with no posts, a username that does not exist, a deleted post, a private
account. A repeated read inside the cache window (10 minutes for a profile, 5 for posts, 2 for comments) costs
half.

A **Username** is 1 to 30 letters, digits, dots or underscores, with or without the `@`, in any case. A
**Shortcode** is the part after `/p/` or `/reel/` in the address of a post (case-sensitive); the node also
takes the whole address (`https://www.instagram.com/p/SHORTCODE/`, `/reel/`, `/reels/`, `/tv/`, with or
without the username in front) and ignores a query string. A bad username or shortcode stops the node before
any request, so it costs nothing.

**Get Posts** gives the first page of the profile. A `next_cursor` comes back only when Instagram gives one;
today there is usually none. The posts of a private account are a `not_found` with reason `private`, free (its
profile still comes back from **Get**).

**Get Comments** is beta: it gives the 9-12 newest comments that the logged-out page of the post holds,
with no cursor.

Media URLs (`media[].url`, `profile_pic_url`) are Instagram CDN addresses that expire at `expires_at`
(`profile_pic_expires_at`). igdataapi never stores or re-hosts media: download what you need before then, or
read the post again.

## What the node does for you

- **One item per result.** A page of 12 posts gives 12 n8n items, ready for the next node. A batch of
  accounts gives one item per account, with its `posts`.
- **Limit trims, it does not save.** A page costs the same whatever its size, so the node reads the whole page
  and hands on up to **Limit** posts. It reads a next page only when it has fewer than **Limit**.
- **Return All** follows `next_cursor` to the end, with a **Max Pages** stop (10 by default) so a runaway flow
  cannot empty the balance.
- **Include Response Metadata** adds `_meta` to every item with `credits_charged`, `balance_remaining`,
  `cache` and `next_cursor`, for flows that track spend. On a batch it also adds one `_errors` item that
  names the inputs that returned nothing, with the reason.
- **Skip Cache** is off by default. Turn it on only when the data must be seconds old; it costs double for a
  call with a cached copy.

## As an AI tool

The node is marked `usableAsTool`, so an **AI Agent** node can call it directly. Give the agent the
Account → Get Balance operation as well, and it can check the budget before a large read.

An agent that speaks MCP needs no node at all. The hosted MCP server is at `https://api.igdataapi.com/mcp`
(Streamable HTTP, OAuth or `x-api-key`), with the registry name `com.igdataapi/igdataapi`.

## Pricing and status

Prepaid packs from $10. Credits never expire. No per-call minimum.
Live status: [igdataapi.com/status](https://igdataapi.com/status).

## Links

- Docs: https://igdataapi.com/docs
- API reference: https://igdataapi.com/reference
- Source: https://github.com/igdataapi/igdataapi
- Support: support@igdataapi.com

MIT licensed.
