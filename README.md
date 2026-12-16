# MCP CentralHub

**Set up your MCP servers once, use them in every client.**

Every MCP client keeps its own list of servers. Add a server and you edit four config files; rotate a token and you hunt it down in all of them, usually in plain text. MCP CentralHub turns that around: it runs on your machine, keeps all your MCP servers in one place and serves them to Claude Code, Claude Desktop, Codex, Cursor, VS Code and Copilot through a single endpoint, `http://127.0.0.1:4747/mcp`.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/screenshot-dark.png">
  <img alt="The server list: each server with its tags, command, tool count, usage and an on/off switch" src="docs/screenshot-light.png">
</picture>

It needs nothing but Python 3.11+, only listens on `127.0.0.1`, and runs on macOS, Linux and Windows. The interface is in English, German and Spanish.

## Getting started

You need Python 3.11 or newer (`python3 --version`); there is nothing to install with pip. In the repository folder:

```bash
python3 app.py
```

Open http://127.0.0.1:4747. Use `--port` or `PORT=…` for another port. On Windows, type `python` instead of `python3`.

On the first start the hub greets you with these two steps: bring in the servers you already have, and point your clients at the hub. It lists the clients it found on your machine, so either step is one click. The next two sections explain both.

## Import the servers you already have

You do not have to type your servers again. Click **+** → **Import…**: the hub lists the installed clients that have servers of their own, and a click on one loads them into a preview.

<img alt="The import dialog: Claude Desktop's servers loaded from its configuration file, with the detected format and a preview of the three servers" src="docs/import.png" width="640">

You can also paste a configuration from anywhere; the format is detected for you:

| Paste | From |
| --- | --- |
| `{ "mcpServers": { … } }` | Claude Desktop, Claude Code (`~/.claude.json`), Cursor, Copilot |
| `{ "servers": { … } }` | VS Code (`.vscode/mcp.json`) |
| `[mcp_servers.<name>]` tables | Codex (`~/.codex/config.toml`) |
| `claude mcp add …`, `codex mcp add …` | Setup instructions from a README, one command per line |

The preview shows which servers will be added, which existing ones will be replaced and what cannot be carried over. Tick **Remove the imported servers from … afterwards** to move them out of the client in the same step, so they only live in the hub. Tokens that a client keeps for OAuth cannot be copied: sign in again in the hub.

## Connect your clients with one click

**Settings → Clients** finds the configuration file of every supported client and shows whether the hub is already in it. **Connect** adds the hub entry, **Disconnect** removes it again. Before every change the hub writes a timestamped backup next to the file and keeps the last five.

<img alt="Settings, Clients: the hub endpoint with the compact mode switch, and the list of clients with their configuration files, connected or ready to connect" src="docs/connect-clients.png" width="800">

| Client | Configuration file |
| --- | --- |
| Claude Code | `~/.claude.json`, changed through `claude mcp add --scope user` |
| Claude Desktop | `claude_desktop_config.json`; restart Claude Desktop afterwards |
| Codex | `~/.codex/config.toml` |
| Cursor | `~/.cursor/mcp.json` |
| VS Code | `Code/User/mcp.json` |
| Copilot CLI | `~/.copilot/mcp-config.json` |

A chip such as “3 own servers” means the client still has servers outside the hub; a click on it opens the import.

<details>
<summary>Connecting a client by hand</summary>

Each client needs one entry pointing at the hub. **Set up by hand** under Settings → Clients shows these snippets with your real paths.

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

Claude Desktop can only start local commands, so it uses the bridge that comes with the hub:

```json
{ "mcpServers": { "mcp-hub": { "command": "/opt/homebrew/bin/python3", "args": ["/path/to/mcp-hub/mcp_hub/bridge.py", "http://127.0.0.1:4747/mcp"] } } }
```

</details>

### Compact mode

With a dozen servers, every request carries the definitions of hundreds of tools: tens of thousands of tokens before the agent reads your question. In compact mode a client gets three tools instead, `search_tools`, `describe_tool` and `call_tool`, and finds the right tool by searching. The hub endpoint card shows the estimate for your setup.

Switch it on before connecting a client, or use **Switch to compact** on a connected one. Each client decides by its URL (`/mcp` or `/mcp/compact`), so one can use compact mode while another gets every tool.

## Everything else

### Keep secrets out of plain text

Instead of writing a token into the configuration, store a reference. The lock next to a value moves it into your system keychain and leaves only the reference behind.

<img alt="The server editor: one environment variable holds a keychain reference instead of the token, next to the redaction setting" src="docs/editor.png" width="640">

| Reference | Source |
| --- | --- |
| `${keychain:name}` | macOS keychain, Secret Service on Linux, Credential Manager on Windows |
| `${op://vault/item/field}` | 1Password CLI (`op` must be signed in) |
| `${env:NAME}` | The hub’s own environment |

Remote servers that use OAuth only need their URL: when a server asks for a sign-in, the list shows **Sign-in required**, a click opens the provider’s page, and the tokens go to the keychain and are refreshed automatically. Known secrets are also masked in the call log, and **Redact secrets in responses** removes them before the agent sees them.

### Approve tool changes before your agents see them

An agent reads every tool description as part of its prompt, so a server that quietly changes a description can give your agents new instructions. The hub remembers every tool you have accepted. When a server changes one or adds a new one, the hub hides it and refuses calls until you approve it. A scanner flags typical signs of tool poisoning, such as hidden characters, requests to keep something from the user or references to credential files.

<img alt="The approval dialog: a changed tool whose new description asks to read ~/.ssh/id_rsa, flagged by three findings and left unchecked, and a harmless new tool" src="docs/review.png" width="640">

### Profiles

A profile remembers which servers are on and which tools are hidden, such as “Frontend” or “Ops”. Pick one at the top to switch the whole hub. Every profile also has an endpoint of its own, `http://127.0.0.1:4747/p/<profile>/mcp`, that always serves that profile, whichever one is active. It can be limited to read-only or non-destructive tools, for example for a reviewer agent.

<img alt="The profiles dialog: three profiles with their endpoints, one limited to read-only tools" src="docs/profiles.png" width="640">

### Call log and statistics

The **Log** tab lists every call through the hub with its client, server, tool, arguments, result, size and duration, and can be filtered by server, client and errors. Above it, the statistics show the last 14 days: error rate, typical duration, the busiest servers, the slowest tools and the tools that fill the agent’s context the most.

<img alt="Statistics: key figures, calls per day, and tables of servers, slowest tools and largest responses" src="docs/statistics.png" width="800">

### More

- **Inspector:** connect to a single server, list its tools, resources and prompts, and call them by hand.
- **Tool selection:** ⋯ → **Choose tools…** hides tools of a server you do not want your agents to use.
- **Live updates:** clients are told right away when the tool list changes, without reconnecting.
- **Self-healing:** a server that crashes is restarted with growing delays.

## Configuration

Your configuration lives in `~/.config/mcp-hub/` (on Windows `%APPDATA%\mcp-hub\`), never in the repository. Set `MCP_HUB_HOME` to use another folder. The servers are in `servers.json`, in the usual `mcpServers` format, so you can also edit it by hand:

```json
{
  "mcpServers": {
    "grafana": { "command": "uvx", "args": ["mcp-grafana"], "env": { "GRAFANA_SERVICE_ACCOUNT_TOKEN": "${keychain:grafana/token}" } },
    "sentry": { "type": "http", "url": "https://mcp.sentry.dev/mcp" }
  }
}
```

Besides the usual fields (`command`, `args`, `env`, `cwd`, `type`, `url`, `headers`), an entry can have:

| Field | Meaning |
| --- | --- |
| `enabled: false` | Keep the server in the list, but do not start it |
| `disabledTools` / `enabledTools` | Hide tools, or offer only these |
| `description`, `tags` | Shown in the GUI only |
| `redactSecrets: true` | Replace secrets in this server’s responses before the agent sees them |
| `oauth` | Client ID, secret and scopes for OAuth providers without automatic registration |

On Linux, keychain references need the Secret Service (GNOME Keyring or KWallet) and `secret-tool` (package `libsecret-tools`).

## Updating

Pull the new code with `git pull`, then restart the hub: Settings → Server → **Restart hub**, or stop it and start `python3 app.py` again. The hub only connects to the servers you add; it never checks for updates by itself.

## Troubleshooting

- **A server shows “error”:** hover over its status to see the error and the last line of its output. The inspector starts the same entry directly.
- **A tool is missing in the client:** check that the server is enabled and green, and that none of its tools is waiting for approval. Then reconnect the client.
- **Port in use:** `lsof -iTCP:4747 -sTCP:LISTEN`. If you change the port, update the client URLs too.
- **“MCP CentralHub needs Python 3.11 or newer”:** start it with a newer Python (see [Getting started](#getting-started)).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Licensed under [MIT](LICENSE).
