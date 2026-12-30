#!/usr/bin/env bash
# Connects Claude Code and OpenAI Codex CLI in both directions over MCP.
set -euo pipefail

command -v claude >/dev/null || { echo "Install Claude Code first: npm i -g @anthropic-ai/claude-code" >&2; exit 1; }
command -v codex  >/dev/null || npm i -g @openai/codex

# Claude Code -> Codex: Claude can call Codex as an MCP tool (`codex mcp-server`).
if claude mcp get codex >/dev/null 2>&1 || grep -q '"codex"' "$(dirname "$0")/.mcp.json" 2>/dev/null; then
  echo "Skipping: MCP server 'codex' already configured for Claude Code."
else
  claude mcp add --scope project codex -- codex mcp-server
fi

# Codex -> Claude Code: Codex can call Claude Code as an MCP tool (`claude mcp serve`).
mkdir -p "$HOME/.codex"
if grep -q '^\[mcp_servers.claude-code\]' "$HOME/.codex/config.toml" 2>/dev/null; then
  echo "Skipping: 'claude-code' already present in ~/.codex/config.toml."
else
  cat "$(dirname "$0")/codex-config.toml" >> "$HOME/.codex/config.toml"
fi

echo "Done. Run 'codex login' (or set OPENAI_API_KEY) if you haven't authenticated Codex."
