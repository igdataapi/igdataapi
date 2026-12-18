# SDKs

Both packages are generated from `../openapi.yaml`; nothing in them is written by hand except the small
wrapper in `typescript/src/index.ts` and the READMEs. Run `./generate.sh` after an API change.

| Package | Registry | Path |
|---|---|---|
| `igdataapi` | npm | `typescript/` |
| `igdataapi` | PyPI | `python/igdataapi/` |

Company rule: the generators run in Docker, not on the laptop. TypeScript in `node:24.22.1-alpine`
(`pnpm install && pnpm generate && pnpm build` in `typescript/`), Python in `ubuntu:24.04` with `python3-venv`
and `uv` (the Python lines of `generate.sh`).

Publishing needs an npm and a PyPI account (`igdataapi` on both):
`cd typescript && npm publish --access public`, and `cd python/igdataapi && uv build && uv publish`.
Published 2026-12-18: `igdataapi` 0.1.0, then 0.1.1 (8 credits per call), on npm and on PyPI (docs/15). On 2026-12-15 all the names were free (HTTP 404 from the registries): npm `igdataapi`,
`n8n-nodes-igdataapi` and the look-alikes that npm refuses (`igdata-api`, `ig-data-api`, `igdata_api`); PyPI
`igdataapi`, `langchain-igdataapi` and `llama-index-tools-igdataapi`; no `igdataapi` server in the MCP registry.
A name is only held once it is published, so check again before the first publish.
