#!/usr/bin/env bash
# openapi-python-client rewrites pyproject.toml on every run, and what it writes
# has no URLs at all. PyPI shows a package with no homepage as unattributed, and
# an agent checking whether a package is the official SDK for a domain has
# nothing to check against — which is exactly the question `sameAs` in our
# JSON-LD and the SDK docs page expect it to be able to answer.
#
# So: re-apply the metadata after every generation, idempotently.
set -euo pipefail
PY="$(cd "$(dirname "$0")" && pwd)/python/igdataapi/pyproject.toml"
[ -f "$PY" ] || { echo "no generated pyproject at $PY" >&2; exit 1; }

grep -q '^\[tool.poetry.urls\]' "$PY" && { echo "python metadata already present"; exit 0; }

python3 - "$PY" <<'PYEOF'
import re, sys, pathlib
p = pathlib.Path(sys.argv[1])
s = p.read_text()

# Description and keywords, so a search for the product finds the package.
s = s.replace(
    'description = "A client library for accessing igdataapi.com API"',
    'description = "Python client for igdataapi.com, a read-only API for public Instagram data: profiles, the posts of an account, posts and reels, and comments (beta). Not affiliated with or endorsed by Instagram or Meta."',
)
if 'license =' not in s:
    s = s.replace('readme = "README.md"', 'license = "MIT"\nreadme = "README.md"\nhomepage = "https://igdataapi.com/docs/sdks"\nrepository = "https://github.com/igdataapi/igdataapi"\ndocumentation = "https://igdataapi.com/docs"\nkeywords = ["instagram", "instagram-api", "api", "posts", "reels", "comments", "sdk", "igdataapi", "research", "mcp", "agent", "llm"]')

urls = '''
[tool.poetry.urls]
Homepage = "https://igdataapi.com"
Documentation = "https://igdataapi.com/docs"
"API reference" = "https://igdataapi.com/reference"
"Source code" = "https://github.com/igdataapi/igdataapi"
"Issue tracker" = "https://github.com/igdataapi/igdataapi/issues"
'''
s = s.replace('\n[build-system]', urls + '\n[build-system]')
p.write_text(s)
print("python package metadata applied")
PYEOF
