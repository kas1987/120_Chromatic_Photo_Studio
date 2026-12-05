# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

- **Primary user:** The local studio operator, composing photoshoots inside ComfyUI on this machine.

## Product Purpose

Chromatic Photo Studio is the PerfectLab photoshoot pack. One registered node, `PerfectLabStudio`, turns a Session into prompt strings through `compose()`. The node calls that function when the graph runs. `POST /perfectlab/compose` is loopback-only and returns the same first prompt string, which the panel shows as Live text. Success means the text on screen is the string the node queues, with no second prompt builder in the panel.

## Positioning

One compose, shared by the node and the preview. A neighboring panel that assembles the prompt in the browser could not make the same claim.

## Operating Context

- **Session:** The photoshoot state stored in `node_data`: which sections are on, the picks, and the shot or session settings. A blank session composes an empty prompt.
- **Builders:** `compose()` calls the person, wardrobe, look, shoot, and series builders in `perfectlab_studio.py`.
- **Preview:** The panel sends the current `node_data` 200ms after the last edit, skips the send while the tab is hidden, and on a failed response keeps the last good text and shows the error.
- **Writes:** Wildcard and related overrides check `userdata` first. New writes go through the UserManager path check and replace a temp file into place. The older `user/default` folder is a read-only fallback.
- **Package:** `comfyui-perfectlab` (display name PerfectLab Studio), Python `>=3.10`, no pip dependencies. The registered node name stays `PerfectLabStudio`.

## Capabilities and Constraints

- **One render:** `scripts/preflight.py` fails if a panel script defines `liveText`, or if any web script other than `perfectlab_lib.js` contains the close-crop placement line. That file is the placement catalog mirrored from the engine.
- **Outside the reference ledger:** Photo Studio does not read or write `reference_library.db` and does not use port `8199`.
- **No hook ladder:** This pack does not take the Reference Studio git-hook ladder.
- **Model-aware prompts:** Natural language for Flux, Z-Image, and Qwen-Image. Comma tags for SDXL. The linter watches token budget, duplicates, unbalanced braces, and missing wildcard files.

## Brand Commitments

- **Local name:** Chromatic Photo Studio.
- **Shipped node name:** PerfectLab Studio / `PerfectLabStudio`. Do not rename the registered node or the package.
- **Voice:** Use Session, Compose, Live text, Userdata override, and Read-only fallback as defined in `GLOSSARY.md`.

## Evidence on Hand

- `GLOSSARY.md` and `docs/adr/0001-one-compose.md` — locked operator decisions from the 2026-11-29 grill.
- `perfectlab_studio.py`, `server_routes.py`, and `tests/test_compose.py` / `tests/test_session_compose.py` — the shared `compose()` path.
- `README.md` — upstream PerfectLab marketing. It is not the local positioning.
- **Absences not to fabricate:** No claim that this pack writes the reference library, serves `:8199`, or runs ComfyUI itself.

## Product Principles

1. **One compose:** The node and the preview call the same function. The panel does not assemble the prompt.
2. **Live text is the engine string:** What the operator reads is the first string `compose()` returns.
3. **Stay outside the reference ledger:** No reads or writes of `reference_library.db`, and no use of port `8199`.
4. **Userdata is the write root:** New override files land in userdata. The older folder is read-only.
