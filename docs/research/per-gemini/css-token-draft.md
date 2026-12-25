```python
css_content = """/* ==========================================================================
   Chromatic_Nodes Design System — Production Token & Component Sheet
   Creative North Star: "The Quiet Rig"
   Source of Truth: DESIGN.md
   Namespace Isolation: Strictly scoped to .chr-* and [class*="chr-"]
   ========================================================================== */

:root {
  /* ------------------------------------------------------------------------
     1. Colors — Primary & 7-Stage Pipeline Flow
     ------------------------------------------------------------------------ */
  --chr-color-studio-sky: #38bdf8;
  --chr-color-studio-sky-tint: rgba(56, 189, 248, 0.14);
  --chr-color-studio-sky-ring: rgba(56, 189, 248, 0.25);

  /* Stage-Coded Pipeline Spine (Canvas node stage identity only) */
  --chr-stage-host: #38bdf8;
  --chr-stage-prompt: #a855f7;
  --chr-stage-character: #ec4899;
  --chr-stage-control: #06b6d4;
  --chr-stage-sample: #14b8a6;
  --chr-stage-gate: #f43f5e;
  --chr-stage-output: #10b981;

  /* ------------------------------------------------------------------------
     2. Colors — Semantic Status & Privacy Masking
     ------------------------------------------------------------------------ */
  --chr-status-ready: #34d399;
  --chr-status-ready-tint: rgba(52, 211, 153, 0.14);
  --chr-status-caution: #f59e0b;
  --chr-status-caution-tint: rgba(245, 158, 11, 0.14);
  --chr-privacy-eye: #ef4444;
  --chr-privacy-eye-tint: rgba(239, 68, 68, 0.14);

  /* ------------------------------------------------------------------------
     3. Colors — Neutral Dark Charcoal Tonal Stack & Hairlines
     ------------------------------------------------------------------------ */
  --chr-canvas-base: #111318;
  --chr-surface-header: #181b22;
  --chr-surface-control: #20242e;
  --chr-surface-hover: #262b37;
  --chr-surface-active: #1a1e27;

  --chr-ink-primary: #eef1f7;
  --chr-ink-secondary: #9aa4b8;

  --chr-border-hairline: rgba(255, 255, 255, 0.09);
  --chr-border-hover: rgba(255, 255, 255, 0.18);

  /* ------------------------------------------------------------------------
     4. Typography (11px Legibility Floor — Zero Inter)
     ------------------------------------------------------------------------ */
  --chr-font-sans: "Segoe UI", system-ui, -apple-system, sans-serif;
  --chr-font-mono: ui-monospace, "Cascadia Mono", "SFMono-Regular", Menlo, Consolas, monospace;

  --chr-text-title-size: 13px;
  --chr-text-title-weight: 600;
  --chr-text-title-leading: 1.3;
  --chr-text-title-tracking: 0em;

  --chr-text-body-size: 12px;
  --chr-text-body-weight: 400;
  --chr-text-body-leading: 1.4;
  --chr-text-body-tracking: 0em;

  --chr-text-label-size: 11px;
  --chr-text-label-weight: 600;
  --chr-text-label-leading: 1.35;
  --chr-text-label-tracking: 0.02em;

  --chr-text-mono-size: 11px;
  --chr-text-mono-weight: 500;
  --chr-text-mono-leading: 1.4;
  --chr-text-mono-tracking: 0em;

  /* ------------------------------------------------------------------------
     5. Radii, Spacing & Layout Dimensions
     ------------------------------------------------------------------------ */
  --chr-radius-xs: 4px;
  --chr-radius-sm: 6px;
  --chr-radius-md: 10px;
  --chr-radius-pill: 999px;

  --chr-space-xs: 4px;
  --chr-space-sm: 6px;
  --chr-space-md: 8px;
  --chr-space-lg: 10px;
  --chr-space-xl: 12px;

  /* Zero-Reflow Inline Node Frame Dimensions */
  --chr-node-width-min: 420px;
  --chr-node-width-max: 440px;
  --chr-node-header-height: 32px;
  --chr-node-viewport-height: 296px;
  --chr-node-total-height: 408px;

  /* ------------------------------------------------------------------------
     6. Elevation & Mechanical Motion
     ------------------------------------------------------------------------ */
  --chr-shadow-floating-drawer: 0 14px 36px rgba(0, 0, 0, 0.55), inset 0 1px 0 rgba(255, 255, 255, 0.07);
  --chr-motion-snap: 160ms ease-out;
}

/* ==========================================================================
   Scoped Base & Utility Primitives (.chr-*)
   ========================================================================== */

[class^="chr-"],
[class*=" chr-"] {
  box-sizing: border-box;
  font-family: var(--chr-font-sans);
  color: var(--chr-ink-primary);
}

/* Telemetry & Tabular Nums (Mandatory for numeric readouts) */
.chr-telemetry,
.chr-mono {
  font-variant-numeric: tabular-nums;
}

.chr-mono {
  font-family: var(--chr-font-mono);
  font-size: var(--chr-text-mono-size);
  font-weight: var(--chr-text-mono-weight);
  line-height: var(--chr-text-mono-leading);
  letter-spacing: var(--chr-text-mono-tracking);
}

/* ==========================================================================
   Node Card & Zero-Reflow Viewport
   ========================================================================== */

.chr-node-card {
  background-color: var(--chr-canvas-base);
  color: var(--chr-ink-primary);
  border: 1px solid var(--chr-border-hairline);
  border-radius: var(--chr-radius-md);
  overflow: hidden;
  box-shadow: none; /* Flat-By-Default Rule */
  display: flex;
  flex-direction: column;
}

.chr-node-card--shoot {
  min-width: var(--chr-node-width-min);
  max-width: var(--chr-node-width-max);
  height: var(--chr-node-total-height);
}

.chr-node-header {
  height: var(--chr-node-header-height);
  min-height: var(--chr-node-header-height);
  background-color: var(--chr-surface-header);
  border-bottom: 1px solid var(--chr-border-hairline);
  padding: 0 var(--chr-space-md);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--chr-space-md);
}

.chr-node-title {
  font-size: var(--chr-text-title-size);
  font-weight: var(--chr-text-title-weight);
  line-height: var(--chr-text-title-leading);
  letter-spacing: var(--chr-text-title-tracking);
  color: var(--chr-ink-primary);
  margin: 0;
}

/* Stage-Coded Canvas Spine Accents (Node header/border indicator only) */
.chr-stage-badge {
  display: inline-flex;
  align-items: center;
  gap: var(--chr-space-xs);
  padding: 2px 7px;
  border-radius: var(--chr-radius-xs);
  font-size: var(--chr-text-label-size);
  font-weight: var(--chr-text-label-weight);
  letter-spacing: var(--chr-text-label-tracking);
  border: 1px solid var(--chr-border-hairline);
  background-color: var(--chr-surface-control);
}

.chr-stage-badge[data-stage="host"]      { color: var(--chr-stage-host);      border-color: rgba(56, 189, 248, 0.32); }
.chr-stage-badge[data-stage="prompt"]    { color: var(--chr-stage-prompt);    border-color: rgba(168, 85, 247, 0.32); }
.chr-stage-badge[data-stage="character"] { color: var(--chr-stage-character); border-color: rgba(236, 72, 153, 0.32); }
.chr-stage-badge[data-stage="control"]   { color: var(--chr-stage-control);   border-color: rgba(6, 182, 212, 0.32); }
.chr-stage-badge[data-stage="sample"]    { color: var(--chr-stage-sample);    border-color: rgba(20, 184, 166, 0.32); }
.chr-stage-badge[data-stage="gate"]      { color: var(--chr-stage-gate);      border-color: rgba(244, 63, 94, 0.32); }
.chr-stage-badge[data-stage="output"]    { color: var(--chr-stage-output);    border-color: rgba(16, 185, 129, 0.32); }

/* Zero-Reflow Fixed Tab Viewport */
.chr-node-viewport {
  height: var(--chr-node-viewport-height);
  min-height: var(--chr-node-viewport-height);
  max-height: var(--chr-node-viewport-height);
  overflow-y: auto;
  overflow-x: hidden;
  padding: var(--chr-space-lg);
  scrollbar-width: thin;
  scrollbar-color: var(--chr-surface-hover) transparent;
}

/* ==========================================================================
   Segmented Tabs
   ========================================================================== */

.chr-tabs {
  display: flex;
  width: 100%;
  background-color: var(--chr-surface-header);
  border-bottom: 1px solid var(--chr-border-hairline);
  padding: var(--chr-space-xs);
  gap: var(--chr-space-xs);
}

.chr-tab {
  flex: 1;
  appearance: none;
  background-color: transparent;
  color: var(--chr-ink-secondary);
  border: 1px solid transparent;
  border-radius: var(--chr-radius-sm);
  padding: 5px 8px;
  font-family: var(--chr-font-sans);
  font-size: var(--chr-text-label-size);
  font-weight: var(--chr-text-label-weight);
  line-height: var(--chr-text-label-leading);
  letter-spacing: var(--chr-text-label-tracking);
  cursor: pointer;
  transition: background-color var(--chr-motion-snap),
              color var(--chr-motion-snap),
              border-color var(--chr-motion-snap);
}

.chr-tab:hover {
  color: var(--chr-ink-primary);
  background-color: var(--chr-surface-hover);
}

.chr-tab[aria-selected="true"],
.chr-tab.chr-is-active {
  background-color: var(--chr-surface-control);
  color: var(--chr-ink-primary);
  border-color: var(--chr-color-studio-sky);
}

.chr-tab:focus-visible {
  outline: 2px solid var(--chr-color-studio-sky);
  outline-offset: 1px;
}

/* ==========================================================================
   Buttons & Icon Actions
   ========================================================================== */

.chr-btn {
  appearance: none;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--chr-space-sm);
  background-color: var(--chr-surface-control);
  color: var(--chr-ink-primary);
  border: 1px solid var(--chr-border-hairline);
  border-radius: var(--chr-radius-sm);
  padding: 5px 10px;
  font-family: var(--chr-font-sans);
  font-size: var(--chr-text-label-size);
  font-weight: var(--chr-text-label-weight);
  line-height: var(--chr-text-label-leading);
  letter-spacing: var(--chr-text-label-tracking);
  cursor: pointer;
  transition: background-color var(--chr-motion-snap),
              border-color var(--chr-motion-snap),
              opacity var(--chr-motion-snap);
}

.chr-btn:hover:not(:disabled) {
  background-color: var(--chr-surface-hover);
  border-color: var(--chr-border-hover);
}

.chr-btn:active:not(:disabled) {
  background-color: var(--chr-surface-active);
}

.chr-btn:focus-visible {
  outline: 2px solid var(--chr-color-studio-sky);
  outline-offset: 1px;
}

.chr-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.chr-btn--icon {
  width: 26px;
  height: 26px;
  padding: 0;
}

.chr-btn--pill-tight {
  border-radius: var(--chr-radius-xs);
  padding: 2px 6px;
}

.chr-btn svg {
  width: 14px;
  height: 14px;
  stroke: currentColor;
  stroke-width: 1.5;
  stroke-linecap: round;
  stroke-linejoin: round;
  fill: none;
  flex-shrink: 0;
}

/* ==========================================================================
   Chips & Semantic Status Pills
   ========================================================================== */

.chr-chip {
  appearance: none;
  display: inline-flex;
  align-items: center;
  gap: var(--chr-space-xs);
  background-color: var(--chr-surface-header);
  color: var(--chr-ink-secondary);
  border: 1px solid var(--chr-border-hairline);
  border-radius: var(--chr-radius-pill);
  padding: 3px 9px;
  font-family: var(--chr-font-sans);
  font-size: var(--chr-text-label-size);
  font-weight: var(--chr-text-label-weight);
  line-height: var(--chr-text-label-leading);
  letter-spacing: var(--chr-text-label-tracking);
  cursor: pointer;
  transition: background-color var(--chr-motion-snap),
              color var(--chr-motion-snap),
              border-color var(--chr-motion-snap);
}

.chr-chip:hover {
  background-color: var(--chr-surface-hover);
  color: var(--chr-ink-primary);
  border-color: var(--chr-border-hover);
}

.chr-chip[aria-pressed="true"],
.chr-chip.chr-is-selected {
  background-color: var(--chr-color-studio-sky-tint);
  color: var(--chr-color-studio-sky);
  border-color: var(--chr-color-studio-sky);
}

.chr-chip:focus-visible {
  outline: 2px solid var(--chr-color-studio-sky);
  outline-offset: 1px;
}

/* Status & Privacy Pills */
.chr-pill {
  display: inline-flex;
  align-items: center;
  gap: var(--chr-space-xs);
  border-radius: var(--chr-radius-pill);
  padding: 2px 8px;
  font-size: var(--chr-text-label-size);
  font-weight: var(--chr-text-label-weight);
  line-height: var(--chr-text-label-leading);
  letter-spacing: var(--chr-text-label-tracking);
  border: 1px solid var(--chr-border-hairline);
  background-color: var(--chr-surface-control);
  color: var(--chr-ink-secondary);
}

.chr-pill--ready {
  background-color: var(--chr-status-ready-tint);
  color: var(--chr-status-ready);
  border-color: rgba(52, 211, 153, 0.35);
}

.chr-pill--caution {
  background-color: var(--chr-status-caution-tint);
  color: var(--chr-status-caution);
  border-color: rgba(245, 158, 11, 0.35);
}

.chr-pill--privacy {
  background-color: var(--chr-privacy-eye-tint);
  color: var(--chr-privacy-eye);
  border-color: rgba(239, 68, 68, 0.4);
}

/* ==========================================================================
   Inputs, Textareas & Wired Read-Only States
   ========================================================================== */

.chr-field-label {
  display: block;
  margin-bottom: var(--chr-space-xs);
  color: var(--chr-ink-secondary);
  font-size: var(--chr-text-label-size);
  font-weight: var(--chr-text-label-weight);
  line-height: var(--chr-text-label-leading);
  letter-spacing: var(--chr-text-label-tracking);
}

.chr-input,
.chr-textarea,
.chr-select {
  width: 100%;
  background-color: var(--chr-canvas-base);
  color: var(--chr-ink-primary);
  border: 1px solid var(--chr-border-hairline);
  border-radius: var(--chr-radius-sm);
  padding: 5px 8px;
  font-family: var(--chr-font-sans);
  font-size: var(--chr-text-body-size);
  font-weight: var(--chr-text-body-weight);
  line-height: var(--chr-text-body-leading);
  letter-spacing: var(--chr-text-body-tracking);
  caret-color: var(--chr-color-studio-sky);
  transition: border-color var(--chr-motion-snap),
              box-shadow var(--chr-motion-snap);
}

.chr-input:focus,
.chr-textarea:focus,
.chr-select:focus {
  outline: none;
  border-color: var(--chr-color-studio-sky);
  box-shadow: 0 0 0 2px var(--chr-color-studio-sky-ring);
}

.chr-input:disabled,
.chr-textarea:disabled,
.chr-input[readonly],
.chr-textarea[readonly] {
  background-color: var(--chr-surface-header);
  color: var(--chr-ink-secondary);
  cursor: not-allowed;
}

/* ==========================================================================
   Sidecar & Floating Overlay Drawers (Exclusive Shadow Vocabulary)
   ========================================================================== */

.chr-floating-drawer {
  background-color: var(--chr-surface-header);
  border: 1px solid var(--chr-border-hairline);
  border-radius: var(--chr-radius-md);
  padding: var(--chr-space-xl);
  box-shadow: var(--chr-shadow-floating-drawer);
  isolation: isolate;
}

.chr-dense-grid-2 {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: var(--chr-space-md);
}

/* ==========================================================================
   Privacy Eye Auto-On Blur Masking
   ========================================================================== */

.chr-privacy-masked {
  filter: blur(18px) saturate(0.7);
  transition: filter var(--chr-motion-snap);
}
"""

with open("chromatic-tokens.css", "w", encoding="utf-8") as f:
    f.write(css_content)

print("Generated chromatic-tokens.css successfully. Bytes:", len(css_content))


```

```text
Generated chromatic-tokens.css successfully. Bytes: 15137


```

Your production `chromatic-tokens.css` file is ready


### What Is Included in `chromatic-tokens.css`

* **Full `:root` Design Token Register:** Defines every color (`--chr-color-studio-sky`, the 7 stage-coded pipeline spine variables, semantic status/privacy tones, and the 4 dark charcoal neutral steps), font stack (`Segoe UI` + `ui-monospace` with zero `Inter`), radius scale (`4px`–`999px`), spacing scale (`4px`–`12px`), `160ms ease-out` motion snap, and floating-drawer shadow vocabulary.


* **Strict `.chr-` Namespace Isolation:** Scopes base typography, box-sizing, and component rules exclusively to `[class^="chr-"]` / `[class*=" chr-"]` so styles never leak into or collide with ComfyUI's LiteGraph/Vue host DOM.


* **Zero-Reflow Node & Component Primitives:** Implements `.chr-node-card--shoot` (`420px–440px` width, `408px` total height, `32px` header, `296px` fixed tab viewport), `.chr-stage-badge[data-stage="..."]` for the 7 canvas pipeline roles, segmented `.chr-tabs`, `.chr-btn` (`14×14` `1.5px`-stroke inline SVG rules), `.chr-chip`, `.chr-pill--ready/caution/privacy`, `.chr-input`/`.chr-textarea` focus rings + wired read-only states, `.chr-floating-drawer`, and `.chr-privacy-masked`.



Drop `chromatic-tokens.css` into your shared frontend core (e.g., `ui-overrides/_studio_core/chromatic-tokens.css`) and import it at the top of your feature stylesheets (`.chr-shoot-`, `.chr-mem-`, `.chr-dash-`).