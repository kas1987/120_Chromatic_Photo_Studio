# ADR-0001 — One compose, one preview, userdata writes

written_by: operator
source_evidence: confirmed session grill, 2026-11-29
confidence_tier: locked_human
supersedes_id: none

## Decision

`compose()` in `perfectlab_studio.py` is the only session render. It calls the existing person, wardrobe, look, shoot, and series builders. The node’s `process` returns that result. `POST /perfectlab/compose` is loopback-only and returns the same first prompt string. The panel sends the current `node_data` 200ms after the last edit, skips the send while the tab is hidden, and on a failed response keeps the last good text and shows the error.

Wildcard lookup checks `userdata/perfectlab_wildcards` before `user/default/perfectlab_wildcards`. The older folder is a read-only fallback. Userdata writes go through the UserManager path check and replace a temp file into place.

`scripts/preflight.py` fails if any `web/*.js` file defines `liveText`, or if any web script other than `perfectlab_lib.js` contains the close-crop placement line. That one file keeps the line because it is the placement catalog mirrored from the engine, not a second composer. The panel does not assemble the prompt.

## Consequences

A close crop’s placement line comes from the engine. The generated chip lists in `perfectlab_libraries.js` stay. This pack does not take a hook ladder, and it does not own the reference library.
