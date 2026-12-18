# igdataapi

Read-only public Instagram data for developers, researchers and AI agents: profiles, posts and reels, the
posts of an account (newest first, 12 a page), and the newest comments of a post (beta). It reads only what
a logged-out visitor of instagram.com sees: no Instagram account, no login, no cookies.
20 credits per call. Empty results and failed requests are free.

- Site and docs: https://igdataapi.com/docs
- API: `https://api.igdataapi.com` (OpenAPI 3.1: [openapi.yaml](openapi.yaml), also at https://api.igdataapi.com/openapi.yaml)
- Hosted MCP server: `https://api.igdataapi.com/mcp` (Streamable HTTP, OAuth or `x-api-key`)
- Status, checked every minute from outside: https://igdataapi.com/status
- Docs for agents: https://igdataapi.com/llms.txt

Not affiliated with, endorsed by or sponsored by Instagram or Meta Platforms, Inc. Public data only.
No write endpoints. Not available: search, hashtag pages, follower and following lists, stories,
highlights, and the posts of private accounts.

## MCP

Claude Code, as a plugin: the server plus a skill that teaches the batch reads and the cost rules:

```bash
claude plugin marketplace add igdataapi/igdataapi
claude plugin install igdataapi@igdataapi
```

Or the server on its own, in any MCP client:

```bash
claude mcp add --transport http igdataapi https://api.igdataapi.com/mcp
```

The server signs you in with OAuth on first use. Clients without OAuth pass a key instead:

```json
{
  "mcpServers": {
    "igdataapi": {
      "url": "https://api.igdataapi.com/mcp",
      "headers": { "x-api-key": "ig_live_..." }
    }
  }
}
```

Stdio-only clients can bridge with `mcp-remote`:

```json
{
  "mcpServers": {
    "igdataapi": {
      "command": "npx",
      "args": ["-y", "mcp-remote", "https://api.igdataapi.com/mcp", "--header", "x-api-key:${IGDATAAPI_KEY}"],
      "env": { "IGDATAAPI_KEY": "ig_live_..." }
    }
  }
}
```

Tools: `get_user`, `get_users`, `get_user_posts`, `get_users_posts`, `get_post`, `get_posts`,
`get_post_comments`, `get_balance`. All read-only. Listed on the official MCP Registry as
`com.igdataapi/igdataapi`.

## REST

```bash
curl "https://api.igdataapi.com/v1/users/natgeo/posts" \
  -H "x-api-key: ig_live_..."
```

Every response carries `credits_charged` and `balance_remaining`. Pages return `next_cursor`; pass it back as `cursor`.
Batches read many profiles, many posts, or the newest posts of many accounts in one request:
https://igdataapi.com/docs/batch

## SDKs

TypeScript, `npm install igdataapi`:

```ts
import { igdataapi } from 'igdataapi';
const api = igdataapi({ apiKey: process.env.IGDATAAPI_KEY! });
const { data } = await api.getUserPosts({ path: { username: 'natgeo' } });
```

Python, `pip install igdataapi`:

```python
from igdataapi import AuthenticatedClient
from igdataapi.api.users import get_user
client = AuthenticatedClient(base_url="https://api.igdataapi.com", token=KEY, prefix="", auth_header_name="x-api-key")
profile = get_user.sync("natgeo", client=client)
```

Both are generated from [openapi.yaml](openapi.yaml) by [sdk/generate.sh](sdk/generate.sh); the source
is in [sdk/typescript](sdk/typescript) and [sdk/python](sdk/python).

## Framework packages

Installable tools for agent frameworks. Each one carries the credit cost in every tool description, so
the model can see what a plan costs before it runs it.

| Package | Install | Source |
|---|---|---|
| LangChain and LangGraph | `pip install langchain-igdataapi` | [packages/langchain](packages/langchain) |
| LlamaIndex | `pip install llama-index-tools-igdataapi` | [packages/llama-index](packages/llama-index) |
| n8n | community node `n8n-nodes-igdataapi` | [packages/n8n](packages/n8n) |
| Claude Code | `claude plugin install igdataapi@igdataapi` | [plugins/igdataapi](plugins/igdataapi) |

The SDKs (`igdataapi` on npm and PyPI) and the framework packages (`n8n-nodes-igdataapi` on npm,
`langchain-igdataapi` and `llama-index-tools-igdataapi` on PyPI) are published, version 0.1.0.

## Pricing

1,000 free credits (50 calls) with no card. Prepaid credit packs from $10 to $600. Credits never expire.
Prices are provisional. Details: https://igdataapi.com/#pricing

## Support

hello@igdataapi.com. Security reports: https://igdataapi.com/.well-known/security.txt
