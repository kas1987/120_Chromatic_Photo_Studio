# Compose Owns Adherence Lint and Model Profiles

- **Status:** accepted
- **written_by:** antigravity-agent
- **source_evidence:** grill-with-docs#2026-12-01
- **confidence_tier:** locked_human
- **supersedes_id:** null

## Context

Previously, `perfectlab_studio.compose()` handled prompt assembly while `web/perfectlab_studio_panel.js` separately implemented `lintPrompt()` and formatted `"Name · N"` `token_limit` strings for `series_nodes.py` to regex-parse back out. Additionally, `scripts/preflight.py` checked regex strings across `web/*.js` without running `node --check`, allowing a JS `SyntaxError` to pass preflight undetected.

## Decision

1. **`Compose` owns Adherence Lint:** `perfectlab_studio.compose()` runs `lint(config, prompts, metas)` and returns `issues` both in node execution and in `POST /perfectlab/compose`. `web/perfectlab_studio_panel.js` renders server `issues` and defines no `lintPrompt` function.
2. **Structured model-profile seam:** `Compose` resolves token budgets from structured `session.model_profile` + `session.token_budget` (retaining legacy `"Name · N"` `token_limit` string fallback for older saved workflows).
3. **JS syntax gate in `preflight.py`:** `scripts/preflight.py` runs `node --check` over all `web/*.js` files and forbids `lintPrompt` alongside `liveText`.
4. **Checkpoint detection stays a thin JS adapter:** Reading live `app.graph` loader widgets (`ckpt_name`, `unet_name`) remains in `web/perfectlab_studio_panel.js` and feeds `session.model_profile` into `Compose`.

## Consequences

- Prompt assembly and adherence linting share one testable Python surface in `pytest`.
- JS syntax regressions in `web/*.js` fail `scripts/preflight.py` immediately.

