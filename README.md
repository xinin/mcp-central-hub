# MCP Hub

**Set up your MCP servers once, use them in every client.** MCP Hub runs on your machine, manages all your MCP servers in one place and serves them through a single endpoint to Claude Code, Claude Desktop, Codex, Copilot, Cursor and VS Code.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/screenshot-dark.png">
  <img alt="MCP Hub server list with profiles, tool counts and usage" src="docs/screenshot-light.png">
</picture>

## Features

- **One endpoint for every client:** `http://127.0.0.1:4747/mcp` bundles stdio, HTTP and SSE servers. Tools are named `server__tool`.
- **Connect and import with a click:** add the hub to your clients and move their existing servers into it.
- **Compact mode:** clients get three tools (`search_tools`, `describe_tool`, `call_tool`) instead of every tool definition, which saves a lot of context.
- **Profiles:** switch between sets of servers, and give each client its own endpoint, read-only if you like.
- **No secrets in plain text:** keychain, 1Password and environment references, and OAuth for remote servers.
- **Tool approval:** changed or new tools are held back until you approve them, so a server cannot slip new instructions to your agents.
- **Inspector and call log:** call any tool by hand, and see every call with its client, duration and result.

It needs nothing but Python 3.11+, only listens on `127.0.0.1`, and runs on macOS, Linux and Windows. The interface is in English and German.

## Getting started

**1. Run it.** You need Python 3.11 or newer; check with `python3 --version`. There is nothing to install with pip. In the repository folder:

```bash
python3 app.py
```

Open http://127.0.0.1:4747. Use `--port` or `PORT=…` for another port. On Windows, type `python` instead of `python3`.

> **macOS:** `/usr/bin/python3` is Python 3.9, which is too old. Install a newer one from [python.org](https://www.python.org/downloads/) or with `brew install python`.

**2. Add servers.** Click **+** → “Import…” to take over the servers of an installed client, or paste a configuration (Claude, Cursor, VS Code, Codex or `claude mcp add` commands). “Add server…” creates one by hand.

**3. Connect your clients.** Settings → Clients → “Connect clients” adds the hub to each installed client. See [Connecting clients by hand](#connecting-clients-by-hand) to do it yourself.

**4. Keep it running.** Your clients only find their tools while the hub runs. Leave the terminal open, or start it in the background with its output in a log file:

```bash
nohup python3 app.py --log ~/mcp-hub.log &     # macOS and Linux
```

```powershell
pythonw app.py --log $HOME\mcp-hub.log        # Windows, without a console window
```

## Connecting clients by hand

Each client needs one entry pointing at the hub.

```bash
# Claude Code
claude mcp add --scope user --transport http mcp-hub http://127.0.0.1:4747/mcp

# Codex
codex mcp add mcp-hub --url http://127.0.0.1:4747/mcp
```

Copilot and VS Code (`~/.copilot/mcp-config.json`):

```json
{ "mcpServers": { "mcp-hub": { "type": "http", "url": "http://127.0.0.1:4747/mcp", "tools": ["*"] } } }
```

Claude Desktop can only start local commands, so it uses the bridge that comes with the hub. The GUI shows this snippet with your real paths under Settings → Clients:

```json
{ "mcpServers": { "mcp-hub": { "command": "/opt/homebrew/bin/python3", "args": ["/path/to/mcp-hub/mcp_hub/bridge.py", "http://127.0.0.1:4747/mcp"] } } }
```

Other endpoints:

| URL | What the client gets |
| --- | --- |
| `/mcp` | All enabled servers |
| `/mcp/compact` | The same, in compact mode |
| `/p/<profile>/mcp` | Only the servers and tools of that profile, whichever profile is active in the GUI |
| `/p/<profile>/mcp/compact` | That profile in compact mode |

## Configuration

Your configuration lives in `~/.config/mcp-hub/` (on Windows `%APPDATA%\mcp-hub\`), never in the repository. Set `MCP_HUB_HOME` to use another folder. The servers are in `servers.json`, in the usual `mcpServers` format:

```json
{
  "mcpServers": {
    "grafana": { "command": "uvx", "args": ["mcp-grafana"], "env": { "GRAFANA_URL": "https://…" } },
    "remote": { "type": "http", "url": "https://example.com/mcp", "headers": { "Authorization": "Bearer ${keychain:remote/token}" } }
  }
}
```

Besides the usual fields (`command`, `args`, `env`, `cwd`, `type`, `url`, `headers`), an entry can have:

| Field | Meaning |
| --- | --- |
| `enabled: false` | Keep the server in the list, but do not start it |
| `disabledTools` / `enabledTools` | Hide tools, or offer only these (easiest via ⋯ → “Choose tools…”) |
| `description`, `tags` | Shown in the GUI only |
| `redactSecrets: true` | Replace secrets in this server’s responses before the agent sees them |
| `oauth` | Client ID, secret and scopes for providers without automatic registration |

### Secrets

Instead of a plain-text token, write a reference. The hub resolves it when it starts the server:

| Reference | Source |
| --- | --- |
| `${keychain:name}` | macOS keychain, Secret Service on Linux, Credential Manager on Windows |
| `${op://vault/item/field}` | 1Password CLI (`op` must be signed in) |
| `${env:NAME}` | The hub’s environment |

The lock icon next to a value in the editor moves it into the keychain for you. After changing a secret outside the hub, restart the hub (Settings → Server → “Restart hub”).

On Linux, the keychain needs the Secret Service (GNOME Keyring or KWallet) and `secret-tool` (package `libsecret-tools`).

### OAuth

Remote servers that use OAuth only need their URL. When the server asks for a sign-in, the list shows “Sign-in required”; a click opens the provider’s page. Tokens are stored in the keychain and refreshed automatically.

For providers without automatic client registration (GitHub, for example), create an OAuth app with the callback URL `http://127.0.0.1:4747/oauth/callback` and enter its client ID in the editor under “OAuth”.

## Security

- The hub only answers requests to `127.0.0.1`, `localhost` or `[::1]` on its own port, and rejects other websites (origin check, protection against DNS rebinding).
- **Tool approval:** the hub remembers every tool definition you have accepted. If a server changes a description or adds a tool later, that tool is hidden until you approve it in the GUI. A scanner flags typical signs of tool poisoning, such as hidden characters or “ignore previous instructions”.
- **Secrets in calls:** known secrets and common token formats are masked in the call log. With `redactSecrets` they are also removed from responses.

## Updating

Pull the new code with `git pull`, then restart the hub: Settings → Server → “Restart hub”, or stop it and start `python3 app.py` again. The hub only connects to the servers you add; it never checks for updates by itself.

## Troubleshooting

- **A server shows “error”:** hover over its status to see the error and the last line of its output. The inspector (⋯ → “Inspect”) starts the same entry directly.
- **A tool is missing in the client:** check that the server is enabled and green, and that none of its tools is waiting for approval. Then reconnect the client.
- **Port in use:** `lsof -iTCP:4747 -sTCP:LISTEN`. If you change the port, update the client URLs too.
- **“MCP Hub needs Python 3.11 or newer”:** start it with a newer Python (see [Getting started](#getting-started)).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Licensed under [MIT](LICENSE).
