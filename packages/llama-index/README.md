# llama-index-tools-igdataapi

LlamaIndex tool spec for [igdataapi.com](https://igdataapi.com), an API for public Instagram data. Profiles,
the newest posts of an account, single posts and reels, and the comments of a post (beta).

Read-only by design. No posting, no likes, no direct messages, no private data, and no Instagram login: the
tools read only what a logged-out visitor of instagram.com sees. Fields that a logged-out visitor does not see
are `null`, and their names are in the `unavailable` array of the object. There are no stories, no search, no
hashtag pages, no follower or following lists and no media downloads.
Not affiliated with or endorsed by Instagram or Meta.

```bash
pip install llama-index-tools-igdataapi
```

## Use

```python
from llama_index.tools.igdataapi import IgdataapiToolSpec

# Reads IGDATAAPI_KEY from the environment.
tool_spec = IgdataapiToolSpec()
tools = tool_spec.to_tool_list()
```

With an agent:

```python
from llama_index.core.agent.workflow import FunctionAgent
from llama_index.llms.anthropic import Anthropic
from llama_index.tools.igdataapi import IgdataapiToolSpec

agent = FunctionAgent(
    tools=IgdataapiToolSpec().to_tool_list(),
    llm=Anthropic(model="claude-opus-5"),
)
print(await agent.run("What did @natgeo post lately, and which post got the most likes?"))
```

One call on its own:

```python
IgdataapiToolSpec().get_user_posts("nasa")
```

## Tools

The names are the names of the tools of the hosted MCP server.

| Tool | Reads | Credits |
|---|---|---|
| `get_user` | One profile, by username | 20 |
| `get_users` | Up to 100 profiles in one call | 20 per profile found |
| `get_user_posts` | The posts of an account, newest first, 12 a page, with `next_cursor` | 20 per page |
| `get_users_posts` | The newest posts of up to 20 accounts in one call; one entry per account | 20 per account with posts |
| `get_post` | One post or reel, by shortcode or address | 20 |
| `get_posts` | Up to 100 posts in one call | 20 per post found |
| `get_post_comments` | Beta: the comments that the logged-out page of a post holds; no cursor | 20 per call |
| `get_balance` | Credits left and rate limit | free |

The price is per call (one read of Instagram), not per item: a page of 12 posts costs 20 credits, the same as
one profile. A batch costs the same as the single reads it replaces, but takes one round trip. Empty results
and failed requests cost nothing: a page with no posts, a username that does not exist, a deleted post, a
private account. A repeated read inside the cache window (10 minutes for a profile, 5 for posts, 2 for
comments) costs half; `fresh=True` skips the cache and costs double for a call with a cached copy.
Every response carries `credits_charged` and `balance_remaining`, so the model can watch the budget and stop
on its own. The 1,000 free credits of a new key give 50 calls.

A `username` is 1 to 30 letters, digits, dots or underscores, with or without the `@`, in any case. A
`shortcode` is the part after `/p/` or `/reel/` in the address of a post (case-sensitive); the tools also take
the whole address (`https://www.instagram.com/p/SHORTCODE/`, `/reel/`, `/reels/`, `/tv/`, with or without the
username in front) and ignore a query string.

`get_user_posts` gives the first page of the profile. `next_cursor` comes back only when Instagram gives one;
today there is usually none. The posts of a private account are a `not_found` with reason `private`, free; its
profile still comes back from `get_user`. `get_users_posts` gives one entry per account, in input order.
`get_post_comments` is beta: it gives the 9-12 newest comments that the logged-out page of the post holds,
with no cursor and no replies.

Media URLs (`media[].url`, `profile_pic_url`) are Instagram CDN addresses that expire at `expires_at`
(`profile_pic_expires_at`). igdataapi never stores or re-hosts media.

## Narrow the surface

```python
tools = IgdataapiToolSpec().to_tool_list(spec_functions=["get_user", "get_user_posts", "get_balance"])
```

## Errors

A failure the model can act on — no credits, not found (with a `reason`: nonexistent, private or
unavailable), a bad argument — comes back as a dict with `error.code`, so the model can change plan. None of
those are charged. A bad username or shortcode comes back the same way, as `bad_request`, with no request.
A missing or revoked key raises `IgdataapiAuthError`, because no model can repair it.
Rate limits and upstream faults (`rate_limited`, `upstream_rate_limited`, `upstream_error`, `busy`) raise
`IgdataapiError`.

## MCP instead

An agent that speaks MCP needs no package. The hosted server is at `https://api.igdataapi.com/mcp`
(Streamable HTTP, OAuth or `x-api-key`), with the registry name `com.igdataapi/igdataapi`.

## Keys and pricing

Get a key at [igdataapi.com/dashboard](https://igdataapi.com/dashboard). 1,000 credits (50 calls) to start, no
card. Prepaid packs from $10; credits never expire. Live status: [igdataapi.com/status](https://igdataapi.com/status).
Support: support@igdataapi.com.

MIT licensed.
