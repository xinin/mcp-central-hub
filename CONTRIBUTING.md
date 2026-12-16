# Contributing to MCP CentralHub

Bug reports, ideas and pull requests are welcome.

## Setup

You only need Python 3.11+; the hub uses the standard library alone. To work without touching your real configuration, give it a scratch folder and a free port:

```bash
MCP_HUB_HOME=/tmp/mcp-hub-dev PORT=4800 python3 app.py
```

`python3 -m mcp_hub` does the same as `python3 app.py`.

## Project layout

```
app.py               starts the hub
pyproject.toml       project metadata, the Python requirement and the version
mcp_hub/             all the code
  server.py          HTTP server: the MCP endpoints, the GUI and its JSON API
  hub.py             upstream servers, tool routing, approval, call log, statistics
  sessions.py        MCP sessions to servers over stdio and HTTP
  compact.py         compact mode (search_tools and friends)
  oauth.py, net.py   OAuth sign-in, safe redirects
  secrets_store.py   keychain, 1Password and env references (wincred.py on Windows)
  leaks.py           finding and masking secrets in calls
  scanner.py         flagging suspicious tool descriptions
  config_store.py    servers.json, settings and profiles
  importer.py        parsing configurations from other clients
  integrations.py    connecting the hub to installed clients
  inspector.py       the inspector’s direct connection to a server
  bridge.py          stdio bridge for Claude Desktop
  web/               the interface: index.html, app.css, i18n.js
scripts/             screenshots for the README
tests/               the test suite, with a dummy MCP server and OAuth provider
docs/                images for the README
```

Modules in `mcp_hub` import each other relatively (`from . import hub`). The exception is `bridge.py`: clients run it as a file, so it imports nothing from the package.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

The tests start their own hub with a temporary configuration and never touch yours. Keychain and OAuth tests are skipped where no keychain is available. Please add a test for every change in behavior.

## Rules

- **No dependencies, no build step.** Standard library only, one process. The interface files are served as they are; a new file in `mcp_hub/web/` needs an entry in `STATIC` in `server.py`.
- **No secrets in plain text.** Anything that handles credentials stores them in the keychain, never in `servers.json`.
- **Changes take effect immediately.** Saving syncs the hub, and clients are notified with `list_changed`.
- **Match the surrounding code.** Add a comment only when it prevents a likely mistake. No comments in the files under `web/`, since they are shipped to the browser.
- **English messages.** Errors from the hub, its API and the bridge are in English, because agents read them too.
- **Interface:** follow [DESIGN.md](DESIGN.md). Every visible text goes into `web/i18n.js` in German, English and Spanish. Check changes in light and dark mode and in every language.

## Commits and pull requests

One concern per commit, with an imperative subject under 72 characters and a gitmoji prefix, e.g. `✨ feat: …`, `🐛 fix: …`, `📝 docs: …`. In the pull request, say what changed, why, and how you tested it.

## Releases

The version lives only in `pyproject.toml`; it shows in the GUI and in the hub’s `serverInfo`.

1. Bump `version` in `pyproject.toml`.
2. If the interface changed, refresh the README images in `docs/` with `uv run scripts/screenshots.py` (or any Python with `pip install playwright`), and look at them. The script uses example data and fake client files, never your own configuration, and needs Google Chrome or `playwright install chromium`.
3. Commit as `🔖 release: v<version>` and tag it `v<version>`.

By contributing, you agree that your contributions are licensed under the [MIT License](LICENSE).
