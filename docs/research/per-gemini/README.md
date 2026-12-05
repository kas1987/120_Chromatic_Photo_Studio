# Gemini research for Studio Shoot

These snapshots come from the `_per_Gemini` folder in Chromatic Reference Studio. They support the four-tab Studio Shoot redesign. The visual authority is the existing Chromatic Nodes `DESIGN.md` and the Studio Memory `ui_css` contract.

- [Agent guidance draft](agent-guidance.md) preserves the source file named `Agents`. Use its review prompts for fixed-height layout, scoped styles, and numeric legibility. The sample rules and ledger record are Gemini proposals.
- [CSS token draft](css-token-draft.md) preserves the source file named `CSS`. It contains a Python example that writes a stylesheet. Use the charcoal surfaces, cyan focus, type scale, and control dimensions as reference. Define feature styles under the Studio Shoot root and prefix classes with `.chr-shoot-`. The draft's `:root` and broad `chr-` selectors reach beyond the feature.

## Apply to the four tabs

The fixed-height card keeps **Subject**, **Look & Scene**, **Shots**, and **Preview** in the same viewport.

- Use photo-backed tiles in **Look & Scene** so the operator can choose visually. Show the preset name and selection state beside or beneath the image.
- Use **Preview** to review output frames, mark keepers, and re-shoot a single frame. Pair each thumbnail with adjacent frame information and accessible controls. Keep the frame slot stable when a re-shoot completes.
