# Chromatic Photo Studio

The PerfectLab photoshoot pack. One registered node, `PerfectLabStudio`, composes a session prompt from the persona, wardrobe, look, shoot, and series builders.

written_by: operator
source_evidence: confirmed session grill, 2026-11-29
confidence_tier: locked_human
supersedes_id: none

## Language

**Session**:
The photoshoot state the panel stores in `node_data`: which sections are on, the picks, and the shot or session settings. A blank session (no pick and no typed line) composes an empty prompt.
_Avoid_: graph, workflow

**Compose**:
The one Python function that turns a Session into prompt strings. The node calls it when the graph runs. The preview route calls the same function.
_Avoid_: a second prompt builder in the panel

**Live text**:
The first prompt string Compose returns, shown in the panel. The panel asks the loopback preview route for it and renders that response.
_Avoid_: a local copy of the session math

**Userdata override**:
A file under the Comfy user directory's `userdata` path (wildcards, arcs, tone, energy). It is checked first. Writes land there through the UserManager path check, via a temp file replaced into place.
_Avoid_: writing the older override folder

**Read-only fallback**:
The older `user/default` override folder. A file that exists only there is still read. New writes do not target it.
_Avoid_: a second write root

**Adherence Lint**:
Structured, non-blocking warnings returned by Compose alongside Live text (covering token budget, auto-trimmed slots, multi-select density, conflicting attributes, framing swaps, and unresolved syntax).
_Avoid_: client-side linter, panel check
