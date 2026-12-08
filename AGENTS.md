# Chromatic Photo Studio

## Agent skills

### Issue tracker

GitHub Issues (`kas1987/120_Chromatic_Photo_Studio`) via `gh`. See `docs/agents/issue-tracker.md`.

### Triage labels

Default five-role vocabulary (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`). See `docs/agents/triage-labels.md`.

### Domain docs

Single-context layout (`GLOSSARY.md` + `docs/adr/` at repo root). See `docs/agents/domain.md`.



## Cross-Repo & D:\ Stack Contract

- **Master Matrix:** [`D:\.000_Studio_Brain\10-Repos\Cross_Repo_Contracts.md`](file:///D:/.000_Studio_Brain/10-Repos/Cross_Repo_Contracts.md) (Tier 1 repo code/ADRs win on conflict; mark stale notes `status: stale`).
- **D:\ Stack & Mutex:** [`C:\Users\kas41\docs\D_STACK_AGENT_SURFACE.md`](file:///C:/Users/kas41/docs/D_STACK_AGENT_SURFACE.md) — run `python -m chromatic_router status` before ComfyUI (`:8188`), LM Studio, or Ollama workloads.
- **Parallel Agents:** Main checkout = Cursor; parallel/headless work = sibling `.wt/<repo>/<name>` worktree; handoffs → `D:\.000_Studio_Brain\00-Inbox\`.
- **This Repo's Boundary:** SFW ComfyUI pack only; explicit non-interface with `:8199` and `D:\.116_Ref_Media\reference_library.db`.
