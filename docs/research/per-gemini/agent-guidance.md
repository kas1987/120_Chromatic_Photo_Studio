Research note only. Do not apply this file as an edit to `D:\.110_Chromatic_Nodes` `AGENTS.md`, `DESIGN.md`, or the studio memory hub. Photo Studio's rules are `GLOSSARY.md` and `docs/adr/0001-one-compose.md`.

To enforce `DESIGN.md` across Cursor, Claude Code, and local Qwen agents, update your workspace root `AGENTS.md` (which symlinks to `.cursorrules` and `CLAUDE.md`) and register the matching `ui_css` decision in `studio-memory-hub/ledger/memory_decisions.jsonl`.

### 1. Drop-In Update for `AGENTS.md`

Replace the **Status-First UI** bullet in `AGENTS.md` with this mandatory `DESIGN.md` governance block:

```markdown
- **Mandatory Design System (`DESIGN.md` — `Chromatic_Nodes`):**
  - Before writing or editing any HTML, CSS, SVG, or ComfyUI frontend widget/sidebar code, read `DESIGN.md` at the workspace root and call `get_domain_contract("ui_css")`[cite: 2, 3].
  - **Tokens & Palette:** Use only the `Chromatic_Nodes` dark charcoal layers (`#111318`, `#181b22`, `#20242e`, `#262b37`), `#38bdf8` (`studio-sky`) for active/focus controls, and the 7-stage canvas hues (`#38bdf8`, `#a855f7`, `#ec4899`, `#06b6d4`, `#14b8a6`, `#f43f5e`, `#10b981`) strictly for pipeline node identity—never decoratively inside controls[cite: 2].
  - **Typography & Telemetry:** Use `Segoe UI` / `system-ui` sans (`11px` floor—never smaller) and `ui-monospace` with `font-variant-numeric: tabular-nums` on all numeric readouts. Never use `Inter`[cite: 2].
  - **Zero-Reflow & Flat Surfaces:** Lock inline node tab viewports to fixed heights (`Δy: 0px` reflow on tab switch or seed roll)[cite: 2]. Keep cards flat at rest (`1px solid rgba(255, 255, 255, 0.09)`, `4px/6px/10px/999px` radii); reserve shadows exclusively for floating drawers[cite: 2].
  - **Prohibited Patterns:** Never use unicode emoji as UI icons (use `14×14` `1.5px`-stroke inline SVGs), never place text labels beside self-explanatory icon buttons, never use one-sided colored accent bars, and never overlay metadata badges over generated artwork outside designated minimal corner pills[cite: 2, 3].
  - **CSS Isolation:** Scope all custom classes exclusively to `.chr-<ns>-` (e.g., `.chr-shoot-`, `.chr-mem-`, `.chr-dash-`) and never modify third-party plugin source files[cite: 2, 3].

```

### 2. Sync the Rule into `studio_memory_mcp.py` & `memory_decisions.jsonl`

Add `DESIGN.md` to the `ui_css` contract in `studio-memory-hub/studio_memory_mcp.py` so agents querying `get_domain_contract("ui_css")` receive the same enforcement:

```python
    "ui_css": {
        "design_spec_path": "DESIGN.md",
        "css_namespace_pattern": r"^\.chr-[a-z0-9]+-",
        "invariants": [
            "All UI/CSS changes MUST conform to DESIGN.md (Chromatic_Nodes: 'The Quiet Rig').",
            "Use dark charcoal tonal layers (#111318-#262b37), #38bdf8 active accent, and 7-stage hues only for canvas node stage identity.",
            "Enforce >= 11px functional text, tabular-nums on numeric telemetry, and 0px downstream canvas reflow on tab/drawer interactions.",
            "Never use emoji icons, Inter font, drop-shadow glow halos at rest, one-sided accent bars, redundant labels next to self-explanatory icons, or badges over artwork.",
            "Scope all selectors to .chr-<ns>- and never edit third-party plugin files."
        ],
    },

```

And append this `locked_human` record to `studio-memory-hub/ledger/memory_decisions.jsonl` (superseding any earlier provisional UI note):

```json
{"decision_id":"dec_20261129T184600Z_des001","timestamp_utc":"2026-11-29T18:46:00+00:00","domain":"ui_css","rule":"All frontend, dashboard, sidebar, and ComfyUI override UI changes MUST strictly follow DESIGN.md (Chromatic_Nodes), including .chr-<ns>- CSS isolation, 11px legibility floor, tabular-nums telemetry, zero-reflow fixed viewports, and zero emoji/glow/artwork-overlay anti-patterns.","rationale":"Prevents coding agents from reverting to generic web templates or breaking ComfyUI canvas layout stability.","written_by":"kris-human","confidence_tier":"locked_human","source_evidence":"DESIGN.md","supersedes_id":null}

```

### 3. Verify Propagation Across All Agent Harnesses

1. Confirm `.cursorrules` and `CLAUDE.md` are symlinked (or synced) to the updated root `AGENTS.md` (`ls -la .cursorrules CLAUDE.md AGENTS.md`).


2. Run `python -c "import studio_memory_mcp; print(studio_memory_mcp.get_domain_contract('ui_css'))"` to verify the MCP tool returns the updated `DESIGN.md` invariants and locked decision.