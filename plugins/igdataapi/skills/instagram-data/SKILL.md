---
name: instagram-data
description: Read public Instagram data through the igdataapi tools — profiles, the newest posts of an account, single posts and reels, and the comments that the page of a post shows (beta), as a logged-out visitor of instagram.com sees them. Use when the task needs who an account is, how big it is, what it posted lately, how a post or reel did, or what people said under it. Says what the tools cannot read (no posts of private accounts, no stories, no search, no hashtag pages, no follower lists, no full post history) and how to keep a read cheap.
---

# Reading Instagram data

The `igdataapi` MCP server reads public Instagram data. Every tool is read-only: there is no
posting, no liking, no direct messages, and no private data. It uses no Instagram login, so it
reads only what a logged-out visitor of instagram.com sees, and nothing more. igdataapi is not
affiliated with or endorsed by Instagram or Meta.

Each call spends credits from the user's balance: **20 credits per call**, whatever the number of
items it gives. Read the rules below before the first call.

## What you can read, and what you cannot

| You can read | With |
|---|---|
| A profile: full name, bio, link, counts of followers, following and posts, private, verified, business, category, profile picture | `get_user`, `get_users` |
| The posts of an account, newest first, 12 a page (`next_cursor` for the next page): caption, hashtags, mentions, owner, one cover image | `get_user_posts`, `get_users_posts` |
| A post or reel: type, caption, hashtags, mentions, time, counts of likes and comments, owner, location, tagged users, media (views and plays are not shown to a logged-out visitor) | `get_post`, `get_posts` |
| The 9-12 newest comments that the logged-out page of a post holds (beta): text, time, likes, owner | `get_post_comments` |
| The credits left and the rate limit | `get_balance` |

You cannot read, because Instagram does not show it to a logged-out visitor or because the product
does not offer it:

- **The posts of a private account.** `get_user` still gives its profile (`is_private: true`), but
  `get_user_posts` gives `not_found` with reason `private`, free.
- **The full fields of a post in a list.** A post from `get_user_posts` has no time, likes,
  comments count, location or tagged accounts (they are `null`), and one cover image only. Read the
  posts you need with `get_posts` (up to 100 in one call) for those fields. Each page of 12 posts
  costs 20 credits; pass `next_cursor` back as `cursor` only as far as the task needs.
- **All the comments of a post.** `get_post_comments` is beta and gives the 9-12 newest comments
  that the logged-out page holds. There is no cursor and no replies.
- **Fields hidden from a logged-out visitor.** They are `null`, and their names are in the
  `unavailable` array of the object. Do not read a `null` as zero; say the field is not shown.
  `likes` is also `null` when the owner hides it.
- Stories, highlights, search of any kind, hashtag or location pages, follower and following
  lists, likers, saved posts, direct messages, and media downloads.

When the user asks for one of these, say that the tools cannot read it, and offer what is near it:
for "find accounts about astronomy", say there is no search, and offer `get_users` on accounts the
user names, or on the `mentions` and `tagged_users` of posts already read.

## Finding the starting point

- A **username** is 1 to 30 letters, digits, dots or underscores, with or without the `@`, in any
  case: `natgeo`, `@NASA`. A profile address `https://www.instagram.com/natgeo/` → `natgeo`.
- A **post** is its shortcode, the part after `/p/` or `/reel/` in its address, or the whole
  address: `https://www.instagram.com/p/SHORTCODE/`, `/reel/SHORTCODE/`, `/reels/`, `/tv/`. Pass the
  address as it is; the tools take out the shortcode and ignore a query string such as
  `?igsh=...`. A shortcode is case-sensitive: never change its case.
- A short share link (`instagr.am/...`, `ig.me/...`) or a story link has no shortcode: ask the user
  for the full post address.
- A post gives more starting points: `owner.username`, `mentions`, `tagged_users`, `hashtags`.

## Rule 1: one call per question, batches for many

The price is per call, so a page of 12 posts costs the same 20 credits as one profile. Read a page
once and use all of it.

A batch costs the same as the single reads it replaces (20 credits per profile, post or account
page found), but it takes one round trip and one rate-limit slot instead of many. So for more than
one subject, use the batch:

```
get_users(usernames=["natgeo", "nasa", "instagram"])                  # 3 profiles, one call, 60 credits
get_users_posts(usernames=["natgeo", "nasa"])                          # newest posts of each, one call, 40 credits
get_posts(shortcodes=["SHORTCODE1", "https://www.instagram.com/reel/SHORTCODE2/"])  # one call
```

`get_users` and `get_posts` take up to 100 inputs, `get_users_posts` up to 20. Use a single
`get_user`, `get_user_posts` or `get_post` only when there is one subject.

Do not read a post again with `get_post` to get what `get_user_posts` already gave: the posts of a
page carry the same fields.

## Rule 2: let the cache work

A read of the same thing inside the cache window costs half: 10 minutes for a profile, 5 for posts
and a post page, 2 for comments. `fresh=true` skips the cache and costs double for a call that has a
cached copy. Leave it off unless the data must be seconds old.

## Costs

| Tool | Cost |
|---|---|
| `get_user`, `get_post` | 20 credits |
| `get_user_posts` | 20 credits per page; an empty page is free |
| `get_post_comments` (beta) | 20 credits per call; a post with no comments on its page is free |
| `get_users` | 20 credits per profile found |
| `get_users_posts` | 20 credits per account with posts |
| `get_posts` | 20 credits per post found |
| `get_balance` | free |

Empty results and failed requests are free: a username that does not exist, a private account's
posts, a deleted post, a page with no items. Every response carries `credits_charged` and
`balance_remaining` — watch the second one and tell the user before a large read empties it. A new
key starts with 1,000 credits: 50 calls.

Before a job of more than a few calls, call `get_balance` and say what the plan will cost
(number of calls × 20 credits).

## Choosing the tool

| The question | The tool |
|---|---|
| Who is this account? How many followers? | `get_user`, or `get_users` for several |
| What did this account post lately? | `get_user_posts` — the newest page only |
| What did these accounts post lately? | `get_users_posts` — one entry per account, in input order |
| How did this post or reel do? | `get_post`, or `get_posts` for several |
| What do people say under this post? | `get_post_comments` — beta, only the comments the page shows |
| How much budget is left? | `get_balance` |

## Media and links

`media[].url` and `profile_pic_url` are Instagram CDN addresses that expire at `expires_at` and
`profile_pic_expires_at`. igdataapi never stores or re-hosts media. Do not give these addresses to
the user as lasting links; link the post with its `url`
(`https://www.instagram.com/p/<shortcode>/`) and a profile with its `url`
(`https://www.instagram.com/<username>/`). If a media address has expired, read the post again.

A carousel has one `media` item for each slide; `type` says `image`, `video` or `carousel`.
`video_views` and `video_plays` are `null` for an image.

## Paging

Only `get_user_posts` has a cursor. A response with `next_cursor` has more: pass it back as
`cursor`. No `next_cursor` means there is nothing more that a logged-out visitor can read, not that
the account has no older posts.

## When a call fails

Failures are free. Read `error.code` and act on it:

| Code | Meaning | Do |
|---|---|---|
| `no_credits` | the balance is empty | stop and tell the user to top up at https://igdataapi.com/dashboard |
| `not_found` | the object is not there; `reason` says why: `nonexistent`, `private`, `unavailable`, `opted_out` (the owner of the account asked us not to return its data) | say so with the reason; do not retry |
| `bad_request` | a bad username, shortcode or cursor | fix the argument; check the username rules and the shortcode case |
| `rate_limited` | the per-key rate limit | wait the `Retry-After` seconds, then retry once |
| `capacity_share` | the account used its reads of Instagram for this hour (400 after the first pack, 60 before); cached answers still work | tell the user; wait the `Retry-After` seconds (up to an hour) or use answers you already have |
| `upstream_rate_limited`, `upstream_error`, `busy` | Instagram refused for a moment, or our readers are busy | wait a few seconds, retry once, then report it |
| `invalid_key`, `missing_key` | the key is unknown or revoked | stop; the user must fix the key |

In a batch, the inputs that returned nothing are listed in `errors`, each with its `input`, `code`
and `reason`; the found ones are in `data`, in input order.

## Reporting

Name a post by its owner's username and its date (`taken_at`), and link it with its `url`. Counts
change fast: give them with the time they were read (`collected_at`), and say when a figure came
from a cached read (`"cache": "hit"`) if the user asks about something happening right now. When a
field is in `unavailable`, say that Instagram does not show it to a logged-out visitor.

Read public accounts of organizations and public figures for the task at hand. Do not build
profiles of private persons, and do not combine reads to track a person.
