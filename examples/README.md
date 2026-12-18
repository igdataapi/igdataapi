# Examples

An agent that speaks MCP needs no code: connect `https://api.igdataapi.com/mcp` directly.

| Framework | Install | Source |
|---|---|---|
| LangChain, LangGraph | `pip install langchain-igdataapi` | [../packages/langchain](../packages/langchain) |
| LlamaIndex | `pip install llama-index-tools-igdataapi` | [../packages/llama-index](../packages/llama-index) |
| n8n | community node `n8n-nodes-igdataapi` | [../packages/n8n](../packages/n8n) |
| Claude Code | `claude plugin install igdataapi@igdataapi` | [../plugins/igdataapi](../plugins/igdataapi) |

Set `IGDATAAPI_KEY` from https://igdataapi.com/dashboard. New accounts start with 1,000 free credits, no card.

## Two rules worth putting in your system prompt

1. **Batch, never loop.** `get_users` takes many usernames and `get_posts` many shortcodes, each in one request.
2. **Every call is a read of Instagram.** 20 credits per call; empty results and failures are free.
