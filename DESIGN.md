---
name: Chromatic Photo Studio
description: A night-desk instrument inside the Comfy node, with the live prompt as the subject and a spare cyan signal.
colors:
  night-void: "#111318"
  slate-glass: "#181b22"
  raised-slate: "#20242e"
  frame-line: "#343945"
  cool-paper: "#eef1f7"
  muted-slate: "#9aa4b8"
  cool-signal: "#38bdf8"
  signal-well: "#193243"
typography:
  title:
    fontFamily: "Segoe UI, system-ui, sans-serif"
    fontSize: "13px"
    fontWeight: 600
    lineHeight: 1.3
    letterSpacing: "0em"
  body:
    fontFamily: "Segoe UI, system-ui, sans-serif"
    fontSize: "12px"
    fontWeight: 400
    lineHeight: 1.4
    letterSpacing: "0em"
  label:
    fontFamily: "Segoe UI, system-ui, sans-serif"
    fontSize: "11px"
    fontWeight: 600
    lineHeight: 1.3
    letterSpacing: "0em"
  seed:
    fontFamily: "ui-monospace, Cascadia Mono, monospace"
    fontSize: "11px"
    fontWeight: 400
    lineHeight: 1.3
    letterSpacing: "0em"
rounded:
  thumb: "4px"
  control: "6px"
  card: "10px"
spacing:
  xs: "4px"
  sm: "6px"
  md: "8px"
components:
  button-primary:
    backgroundColor: "{colors.cool-signal}"
    textColor: "{colors.night-void}"
    rounded: "{rounded.control}"
    padding: "3px 8px"
    height: "25px"
  button-control:
    backgroundColor: "{colors.raised-slate}"
    textColor: "{colors.cool-paper}"
    rounded: "{rounded.control}"
    padding: "3px 8px"
    height: "25px"
  button-tab:
    backgroundColor: "transparent"
    textColor: "{colors.muted-slate}"
    rounded: "{rounded.control}"
    padding: "3px 8px"
    height: "25px"
  button-tab-selected:
    backgroundColor: "{colors.signal-well}"
    textColor: "{colors.cool-paper}"
    rounded: "{rounded.control}"
    padding: "3px 8px"
    height: "25px"
  chip:
    backgroundColor: "{colors.raised-slate}"
    textColor: "{colors.cool-paper}"
    rounded: "{rounded.control}"
    padding: "4px"
  chip-selected:
    backgroundColor: "{colors.signal-well}"
    textColor: "{colors.cool-paper}"
    rounded: "{rounded.control}"
    padding: "4px"
  card:
    backgroundColor: "{colors.night-void}"
    textColor: "{colors.cool-paper}"
    rounded: "{rounded.card}"
    padding: "0"
---

# Design System: Chromatic Photo Studio

## Overview

**Creative North Star: "The Night Desk"**

The panel is a glass instrument inside the Comfy node. Live text is the subject. Libraries, picks, and session controls stay quieter than the prompt the operator is about to queue.

The shoot card is a compact night surface, 408px tall, dense, and exact. Controls are small and precise. Cool Signal marks the header action, the selected control, focus, and live status. It does not paint the card.

**Key Characteristics:**

- A night card with a 36px header and a 36px tab row.
- Body type at 12px, with tabular figures.
- Cool Signal as a 2px focus ring, a selected hairline, and the one filled header button.
- The upstream PerfectLab orange, pink, and purple stay outside this panel.

## Colors

The shoot card is a narrow dark ramp. One cool signal marks the active control. Selection fills with a dark well, not with the signal itself.

### Primary

- **Cool Signal:** The header primary button, the focus ring, the selected tab and chip hairline, the checkbox accent, and the hover hairline. Inside this card it also replaces the legacy orange variable, so older orange classes render as the signal.

**The Signal Rule.** Cool Signal marks the header action, selection, focus, and live status. A region that is none of those stays on the slate ramp. The signal may fill the small header button. It does not fill the card, a tab, or a chip.

### Neutral

- **Night Void:** The card body and the well behind a result frame.
- **Slate Glass:** The header, the tab row, inset cards, and the floating tools pane.
- **Raised Slate:** Idle buttons, inputs, and chips.
- **Frame Line:** The 1px edge on the card, controls, chips, and frames.
- **Cool Paper:** Primary text, including the selected tab.
- **Muted Slate:** Idle tabs, hints, the seed readout, empty states, and captions.
- **Signal Well:** The fill behind a selected tab, pressed choice, or active chip.

A declared hover fill exists on the card and is unused. Hover today changes the control's edge to Cool Signal.

## Typography

**Body Font:** Segoe UI, with system-ui behind it.

**Label/Mono Font:** ui-monospace and Cascadia Mono, for the seed readout only.

**Character:** One sans at the operating size. The title is one step heavier. The seed is the only mono line, and it truncates.

### Hierarchy

- **Title** (600, 13px): The panel name in the header, and a preset heading.
- **Body** (400, 12px, 1.4): The card, controls, and live prompt. Counts use tabular figures.
- **Label** (600, 11px): Buttons, hints, and chip captions. Letter-spacing stays normal. Case stays as written.
- **Seed** (400, 11px, mono): The seed string in the header. It ellipsizes inside a 10rem cap.

**The Quiet Type Rule.** Do not add a display face or a size above the 13px title. The live prompt is the large element.

## Layout

The card is a column that fills the node width and holds a fixed 408px height. A 36px header and a 36px tab row sit above a scrolling viewport. Section navigation sticks to the top of that viewport. The prompt region is separated by a top hairline.

Gaps are 4px between choices, 6px in headers and tool rows, and 8px inside the viewport and result grid. Result frames flow from a 116px minimum. Preset chips use three columns.

Floating tools, search, and seed panes sit over the card, inset 8px from the sides and 38px from the top. Search and seed panes start lower, at 74px.

## Elevation & Depth

The card is flat. Depth at rest is a tonal step: Night Void, then Slate Glass, then Raised Slate, each edged by Frame Line. The card, chips, and inset blocks set their shadow to none.

The one lifted pane is the tools, search, or seed popover.

### Shadow Vocabulary

- **Popover** (`box-shadow: 0 14px 36px #0008`): The floating tools, search, and seed panes only.

**The Glass Lift Rule.** The shoot card stays flat. One soft shadow belongs on a floating tools, search, or seed pane, and nowhere else.

## Shapes

Controls, chips, and frames use a 6px corner. The card uses 10px. Chip images use 4px. A result image inside its frame uses 3px. Icon buttons are 26px squares. Text controls are at least 25px tall.

Hairlines are 1px and full. There is no side accent bar.

## Components

Precise instrument controls. Small, quiet, and exact.

### Buttons

- **Shape:** 6px corners. Text controls are at least 25px tall, with 3px by 8px padding. Icon buttons are 26px squares.
- **Primary:** Cool Signal fill and Night Void text. This is the header action.
- **Control:** Raised Slate fill, Frame Line edge, Cool Paper text, weight 600.
- **Tab:** Idle tabs are transparent with Muted Slate text. The selected tab uses Signal Well, a Cool Signal edge, and Cool Paper text.
- **Hover:** An enabled control's edge becomes Cool Signal. The fill does not change.
- **Focus:** A 2px Cool Signal outline, 1px outside the control.
- **Disabled:** 50% opacity.

### Chips

- **Style:** Raised Slate fill, Frame Line edge, Cool Paper caption, 6px corners, 4px padding. The image is square and cropped.
- **State:** The active chip uses Signal Well and a Cool Signal edge. Its shadow stays off.

### Cards / Containers

- **Corner Style:** 10px on the shoot card. 6px on inset blocks and result frames.
- **Background:** Night Void for the card. Slate Glass for the header, inset blocks, and result frames.
- **Shadow Strategy:** None on the card. Popover shadow only on a floating pane.
- **Border:** 1px Frame Line.
- **Internal Padding:** The header is 8px on the sides. The viewport and popovers use 8px. The card itself has no padding.

### Inputs / Fields

- **Style:** Raised Slate, Frame Line, 6px corners, the same 25px control height as a button.
- **Focus:** The 2px Cool Signal outline.
- **Disabled:** 50% opacity.

### Navigation

Tabs share one row under the header and flex to equal width. Idle text is Muted Slate. The selected tab is Signal Well with a Cool Signal edge. Long labels ellipsize.

### Live prompt

The prompt sits under the picks, on a transparent field, split from the editor by a top hairline. It wraps anywhere and does not clip to a max height inside the card. This is the string the operator is about to queue.

### Result frame

A frame is a Slate Glass block with a 6px corner and a 3px pad. The image is 4:3, contained, on Night Void. The caption is Muted Slate, and the label takes the remaining row.

## Do's and Don'ts

### Do:

- **Do** keep Cool Signal on the header action, the selected edge, focus, and live status.
- **Do** keep the shoot card flat, and use the popover shadow only on tools, search, and seed panes.
- **Do** set type at 12px, titles at 13px, and counts in tabular figures.
- **Do** leave Live text as the subject of the card.

### Don't:

- **Don't** fill the card, a tab, or a chip with Cool Signal.
- **Don't** bring the upstream PerfectLab orange, pink, or purple into this panel.
- **Don't** add a display face or a heading larger than the 13px title.
- **Don't** put a shadow on the card, a chip, or an inset block.
