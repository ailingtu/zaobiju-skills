# Zaobiju Skills

[中文](README.md)

Zaobiju (造币局) is Lingtu's product inventory and customer management system. This repository provides Claude Code / OpenClaw / Codex skill collections that integrate with its OpenAPI, enabling inventory and customer management directly within your AI coding assistant.

| | |
|---|---|
| Website | [lingtuzaowu.com](https://lingtuzaowu.com) |
| Demo | [demo.lingtuzaowu.com](https://demo.lingtuzaowu.com) |
| Self-hosted | Contact WeChat: yh8000m |

## Skills

| Skill | Purpose | Status |
|---|---|---|
| `inventory` | Product search, stock matrix, inbound/outbound | Ready |
| `customers` | Customer search, details, follow-up records | Backend not implemented |

## Quick Start

### 1. Install

```bash
git clone https://github.com/ailingtu/zaobiju-skills.git
cd zaobiju-skills
./setup.sh
```

`setup.sh` auto-detects installed platforms (Claude Code / OpenClaw / Codex) and installs accordingly.

### 2. Configure API Key

**Single-user mode**: add to `~/.zshrc` or `~/.bashrc`:

```bash
export ZAOBIJU_API_KEY="ltzj_xxx"
```

Generate the key in Zaobiju dashboard under "Personal Settings".

**Multi-user bot mode** (Feishu / WeChat): no service key required. Users bind via web login. See [CLAUDE.md](CLAUDE.md) "Multi-user Authentication" section.

> Never write API keys into skill directories or commit them to version control.

### 3. Verify

```bash
python3 inventory/scripts/inventory.py me
# Should return current user info if configured correctly
```

In Claude Code, type `/` — you should see both `inventory` and `customers` skills.

## Usage

Chat with your AI assistant to trigger skills:

- "Show me all finished goods in stock"
- "Search customers whose name contains 'Tech'"
- "Inbound 50 pens to Shenzhen warehouse, unit cost 12.3 CNY"

Multi-user mode with explicit identity:

```bash
python3 inventory/scripts/inventory.py stock --channel feishu --user-id ou_xxx
```

## Directory Structure

```
zaobiju-skills/
├── inventory/          # Inventory skill (self-contained)
├── customers/          # Customer skill (self-contained)
├── shared/scripts/     # Shared source + sync tool
├── setup.sh            # Install script
└── CLAUDE.md           # Project conventions (auth, API spec, multi-user workflow)
```

Each skill is self-contained — the shared HTTP client is vendored into each skill's `scripts/` directory via `sync_vendored.py`, supporting OpenClaw's per-directory distribution model.

## Development

See [CLAUDE.md](CLAUDE.md) "Skill Directory Conventions" for adding new skills. After modifying `shared/scripts/zaobiju_client.py`, run:

```bash
python3 shared/scripts/sync_vendored.py
```

Scripts use only the Python standard library — no pip dependencies required.

## License

MIT
