<p align="center">
  <img src="resource/assets/anubis-hero.png" alt="Anubis Agent" width="100%">
</p>

# Anubis Agent ⚖️

<p align="center">
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.12%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.12+"></a>
  <a href="https://github.com/langchain-ai/langgraph"><img src="https://img.shields.io/badge/LangGraph-1.x-00BFFF?style=for-the-badge" alt="LangGraph"></a>
  <a href="https://www.deepseek.com/"><img src="https://img.shields.io/badge/LLM-DeepSeek-4D6BFE?style=for-the-badge" alt="DeepSeek"></a>
  <a href="https://img.shields.io/badge/Tests-2700%2B-green?style=for-the-badge"><img src="https://img.shields.io/badge/Tests-2700%2B-green?style=for-the-badge" alt="2700+ tests"></a>
  <a href="https://img.shields.io/badge/License-MIT-green?style=for-the-badge"><img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="License: MIT"></a>
  <a href="resource/USAGE.zh-CN.md"><img src="https://img.shields.io/badge/Lang-中文-red?style=for-the-badge" alt="中文"></a>
</p>

**A deep research agent kernel with long-term memory.** Every claim is weighed on the scales of evidence before it is reported. The kernel is middleware-first: memory, skills, sandbox, context governance, and reflection are pluggable cross-cutting concerns layered around a ReAct loop — not embedded agent logic. Each layer is independently designed, independently tested, independently verifiable, guarded by **2,700+ tests**.

---

## Highlights

<table>
<tr><td><b>A real terminal interface</b></td><td>Full-screen TUI (Textual) with side panel, live token usage in the status bar, slash-command palette, and settings screen — plus a traditional scrolling CLI (prompt_toolkit + rich) and a one-shot <code>anubis run</code> mode.</td></tr>
<tr><td><b>Five-layer long-term memory</b></td><td>Cognitive-science-inspired memory: Ebbinghaus decay with lazy strength computation (no background tasks), BM25 hybrid retrieval with write-back reinforcement, per-call <code>HumanMessage</code> recall injection that protects prompt caching, and non-blocking auto-consolidation that logs-and-skips instead of blocking the loop.</td></tr>
<tr><td><b>Context engineering governance</b></td><td>A live token budget resolved against the <i>real</i> model window at call time — no hardcoded thresholds. Dual strategies (compaction + externalization) keep long research sessions from overflowing without losing critical information.</td></tr>
<tr><td><b>Delegates and parallelizes</b></td><td>Route sub-tasks to external specialists (pi / codex / claude) via MCP, or spawn self-copy subagents with isolated context that share the parent's Docker sandbox — same artifacts, zero re-acquisition.</td></tr>
<tr><td><b>Sandbox isolation with path enforcement</b></td><td>Docker and local providers. Write-path whitelisting forces agent output into the mount area — nothing is lost to <code>--rm</code>. Warm pool, idle auto-destroy, cross-process lock, WSL2 executor.</td></tr>
<tr><td><b>A closed skill-evolution loop</b></td><td>Skills are prompt-level research knowledge bundles (not executable functions). When the effective rate drops below threshold, LLM-driven mutation runs through score gating and GitRatchet rollback — evolution can only move forward.</td></tr>
<tr><td><b>Use any model, degrade gracefully</b></td><td>Role-based routing chain (researcher / reporter) with automatic fallback on rate limits, timeouts, and 5xx — DeepSeek always sits at the chain tail as the ultimate fallback.</td></tr>
<tr><td><b>Evaluable by design</b></td><td>2,700+ tests guard every layer independently. A structured run journal records skill selections, memory encodes, compactions, and token budgets for post-hoc analysis.</td></tr>
</table>

---

## How It Works

```mermaid
flowchart LR
    U["Question"] --> P[prepare] --> L["LeaderAgent<br/>ReAct Loop"] --> F[finalize] --> A["Answer + Evidence"]
    subgraph MW["22 Middleware · every lifecycle hook"]
        direction TB
        BM[before_model<br/>memory recall · skill injection] --> M[model call]
        M --> AM[after_model<br/>consolidation · context governance]
    end
    L <--> MW
    MW --> T[tool calls]
    T --> SB["Docker Sandbox<br/>path-guarded"]
    T --> MC["MCP Servers<br/>stdio / sse / http"]
    T --> BT["Builtin Tools<br/>ddg · files · skills"]
```

### The Five-Layer Memory Stack

```mermaid
flowchart TB
    L5["L5 · Auto-Consolidation<br/>daemon worker · queue · log-and-skip"] -->|"every N turns"| L4
    L4["L4 · Middleware + Bootstrap<br/>per-call HumanMessage · set_turn_id"] -->|"recall"| L3
    L3["L3 · Store + Retriever<br/>MarkdownFileStore · BM25 · write-back reinforce"] -->|"strategies"| L2
    L2["L2 · Default Strategies<br/>Ebbinghaus decay · lazy strength · forgotten filter"] -->|"schema"| L1
    L1["L1 · Schema + Protocol<br/>MemoryTrace · 5 atomic ops · tools have no LLM"]
```

Memory strength is computed lazily at retrieve time — no background tasks, no scheduler to babysit:

```
strength = base × (1 − decay)^hours + log(1 + access) × 0.1 + importance × 0.05
```

---

## Quick Start

Requirements: **Python 3.12+**, optional Docker for the sandbox provider.

```bash
git clone https://github.com/fxl112233/anubis-agent.git
cd anubis-agent
pip install -e .

# First run (or anytime .env is missing) launches a setup wizard.
# Alternatively, copy the template and fill in at least one provider key:
cp .env.example .env

# Full-screen TUI (default)
anubis

# Traditional scrolling CLI
anubis cli

# One-shot deep research, then exit
anubis run "Compare LK-99 replication attempts since 2024" --no-expert
```

## CLI Usage

| Command | Description |
|---|---|
| `anubis` | Full-screen TUI (Textual): conversation + side panel, live token status bar, `/` command palette |
| `anubis cli` | Scrolling CLI with rich streaming and slash-command completion |
| `anubis run "<question>"` | One-shot research run; prints the final report and run ID. `--expert` (default) enables deep-research mode, `--no-expert` is lightweight |
| `anubis run ... --thread-id <id>` | Continue an existing research thread |
| `anubis run ... --no-artifact` | Skip writing the final report file |

### Slash Commands (chat modes)

| Command | Description |
|---|---|
| `/expert` / `/default` | Switch between deep-research and lightweight modes (thread state is kept) |
| `/model <provider> [model]` | Hot-swap the LLM mid-session |
| `/report` | Manually trigger report synthesis |
| `/skill <name>` | Override the active skill set |
| `/mcp reload` | Reload MCP tools without restarting |
| `/help`, `/exit` | Show all commands / quit |

## Configuration

All configuration lives in `.env` (template: [`.env.example`](.env.example)). At least one provider key is required; each provider can be disabled with `{NAME}_ENABLED=false` and its default model overridden with `{NAME}_MODEL`.

| Provider | Env var | Notes |
|---|---|---|
| DeepSeek | `DEEPSEEK_API_KEY` | Default provider; tail of every fallback chain |
| OpenAI | `OPENAI_API_KEY` | Any OpenAI-compatible base URL supported |
| Qwen | `QWEN_API_KEY` | OpenAI-compatible endpoint |
| Anthropic Claude | `ANTHROPIC_API_KEY` | Requires `pip install langchain-anthropic` |
| Google Gemini | `GEMINI_API_KEY` | Requires `pip install langchain-google-genai` |
| Moonshot / Kimi | `MOONSHOT_API_KEY` | OpenAI-compatible endpoint |

Model behavior profiles (routing, budgets, expert mode) live in [`anubis/backend/agents/config/profiles/`](anubis/backend/agents/config/profiles/): `fast.yaml`, `general.yaml`, `expert.yaml`.

## Project Layout

```
anubis/backend/
├── app/                  # CLI, TUI (Textual), setup wizard, stream services
├── agents/
│   ├── leader/           # LeaderAgent ReAct loop + prompts
│   ├── middlewares/      # 22 lifecycle middlewares (memory, skills, governance…)
│   ├── memory/           # five-layer long-term memory stack
│   ├── context_engineering/  # live token budget, compaction + externalization
│   ├── skill/            # builtin skills + closed evolution loop
│   ├── multiagent/       # MCP delegation, self-copy subagents, specialist runtimes
│   ├── sandbox/          # Docker/local sandboxes with path enforcement
│   ├── mcp/              # MCP client, loader, health, credential guards
│   ├── config/           # provider config, model router, fallback chain
│   ├── reporting/        # report synthesis
│   ├── journal/          # structured run journal
│   └── observability/    # events and traces
└── tests/                # 2,700+ tests across every layer
```

## Development

```bash
# Full test suite
pytest

# Run a single layer (unit tests are organized per module)
pytest anubis/backend/tests/v1/unit/memory

# Integration tests (CLI chat/run, agent loop e2e)
pytest anubis/backend/tests/v1/integration
```

## License

MIT License — 随意使用、修改、商用，保留 License 声明即可。

如果这个项目对你有帮助，欢迎点个 ⭐ [Star](https://github.com/fxl112233/anubis-agent)！

有问题欢迎提 [Issue](https://github.com/fxl112233/anubis-agent/issues)
