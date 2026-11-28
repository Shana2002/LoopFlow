---
name: LoopFlow
description: Tactile archival reel index and proofing desk in warm daylight card stock for local AI video generation, 1080p60 FFmpeg watermarking, and Chrome CDP Reels publishing.
colors:
  amber-primary: "#D97706"
  amber-bright: "#F59E0B"
  amber-hover: "#B45309"
  amber-ink: "#92400E"
  amber-tint: "#FEF3C7"
  paper-ground: "#F4EFE6"
  archival-rail: "#EAE3D5"
  archival-rail-deep: "#E1D8C6"
  bone-sheet: "#FFFDF9"
  inset-well: "#FAF7F2"
  proof-plate: "#141210"
  proof-well: "#1D1A17"
  proof-stage: "#0A0908"
  espresso-ink: "#1C1917"
  stone-secondary: "#44403C"
  stone-muted: "#57534E"
  dark-ink-muted: "#A8A29E"
  hairline-border: "#C9BFA9"
  hairline-subtle: "#DFD7C8"
  stamp-green: "#15803D"
  stamp-green-tint: "#DCFCE7"
  stamp-crimson: "#B91C1C"
  stamp-crimson-tint: "#FEE2E2"
  stamp-cobalt: "#1D4ED8"
  stamp-cobalt-tint: "#DBEAFE"
typography:
  title:
    fontFamily: "Barlow, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif"
    fontSize: "1.15rem"
    fontWeight: 700
    lineHeight: 1.1
    letterSpacing: "-0.02em"
  headline:
    fontFamily: "Barlow, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif"
    fontSize: "14px"
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: "0.02em"
  body:
    fontFamily: "Barlow, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif"
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.45
    letterSpacing: "0em"
  label:
    fontFamily: "Barlow, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif"
    fontSize: "13px"
    fontWeight: 600
    lineHeight: 1.2
    letterSpacing: "0em"
  mono-metric:
    fontFamily: "JetBrains Mono, ui-monospace, SFMono-Regular, Menlo, monospace"
    fontSize: "15px"
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: "0em"
  mono-stamp:
    fontFamily: "JetBrains Mono, ui-monospace, SFMono-Regular, Menlo, monospace"
    fontSize: "11px"
    fontWeight: 600
    lineHeight: 1.2
    letterSpacing: "0.05em"
  mono-log:
    fontFamily: "JetBrains Mono, ui-monospace, SFMono-Regular, Menlo, monospace"
    fontSize: "12px"
    fontWeight: 400
    lineHeight: 1.6
    letterSpacing: "0em"
rounded:
  xs: "2px"
  tight: "3px"
  sm: "4px"
  md: "6px"
  full: "50%"
spacing:
  xs: "4px"
  sm: "6px"
  md: "8px"
  base: "12px"
  lg: "16px"
  xl: "24px"
components:
  button-primary:
    backgroundColor: "{colors.amber-bright}"
    textColor: "{colors.espresso-ink}"
    typography: "{typography.label}"
    rounded: "{rounded.sm}"
    padding: "8px 13px"
  button-primary-hover:
    backgroundColor: "{colors.amber-primary}"
    textColor: "{colors.espresso-ink}"
  button-ink:
    backgroundColor: "{colors.espresso-ink}"
    textColor: "{colors.bone-sheet}"
    typography: "{typography.label}"
    rounded: "{rounded.sm}"
    padding: "8px 13px"
  button-ink-hover:
    backgroundColor: "#292524"
    textColor: "{colors.bone-sheet}"
  button-secondary:
    backgroundColor: "{colors.bone-sheet}"
    textColor: "{colors.espresso-ink}"
    typography: "{typography.label}"
    rounded: "{rounded.sm}"
    padding: "8px 13px"
  button-secondary-hover:
    backgroundColor: "{colors.inset-well}"
    textColor: "{colors.espresso-ink}"
  stamp-status:
    backgroundColor: "{colors.bone-sheet}"
    textColor: "{colors.espresso-ink}"
    typography: "{typography.mono-stamp}"
    rounded: "{rounded.tight}"
    padding: "3px 8px"
  segmented-tab:
    backgroundColor: "{colors.paper-ground}"
    textColor: "{colors.stone-muted}"
    typography: "{typography.label}"
    rounded: "{rounded.sm}"
    padding: "5px 11px"
  segmented-tab-active:
    backgroundColor: "{colors.espresso-ink}"
    textColor: "{colors.bone-sheet}"
  input-field:
    backgroundColor: "{colors.inset-well}"
    textColor: "{colors.espresso-ink}"
    typography: "{typography.body}"
    rounded: "{rounded.sm}"
    padding: "7px 10px"
  sheet-card:
    backgroundColor: "{colors.bone-sheet}"
    textColor: "{colors.espresso-ink}"
    rounded: "{rounded.md}"
    padding: "13px 16px"
  pipeline-step:
    backgroundColor: "{colors.inset-well}"
    textColor: "{colors.espresso-ink}"
    rounded: "{rounded.sm}"
    padding: "6px 10px"
  proof-plate:
    backgroundColor: "{colors.proof-plate}"
    textColor: "{colors.paper-ground}"
    rounded: "{rounded.md}"
    padding: "12px"
---

# Design System: LoopFlow

## Overview

**Creative North Star: "The Archival Reel Index"**

LoopFlow is built as a tactile archival reel index and proofing desk in warm daylight card stock, treating every daily vertical Reel as an inspectable physical record across three explicit pipeline stages: source acquisition, 1080p60 FFmpeg watermarking, and Chrome CDP publishing. Rather than adopting a glowing dark-mode media dashboard, the workspace anchors human input and configuration on sunlit paper and bone sheets while isolating live video proofing and terminal output inside high-contrast dark plates.

Hierarchy relies on tonal paper stepping, `1px` and `2px` hairline rules, and monospace stamped tokens instead of heavy elevation or decorative gradients. Every active control—from prompt entry and quick-tag chips to live watermark sliders—sits at flat rest until focused, clicked, or promoted to an explicit pipeline stage, keeping daily single-operator throughput crisp, scannable, and free of modal interruptions.

**Key Characteristics:**
- Daylight archival card stock (`#F4EFE6` paper ground, `#EAE3D5` utility rail, `#FFFDF9` bone sheets) contrasted with bordered dark media plates (`#141210`) for video proofing and execution logs.
- Single-hue Athal-amber accent (`#D97706` / `#F59E0B`) paired with espresso-carbon ink (`#1C1917`) so primary actions and focus rings remain unambiguous without white-on-amber contrast failures.
- Explicit stamped status vocabulary (`#15803D`, `#B91C1C`, `#1D4ED8`, `#92400E`) rendered in uppercase `JetBrains Mono` with tabular numerals.
- Flat-by-default structural planes separated by `1px` warm stone hairlines (`#C9BFA9`), reserving shadows strictly for floating notifications and tactile slider thumbs.
- Crisp `150ms`–`180ms` exponential ease-out (`cubic-bezier(0.16, 1, 0.3, 1)`) transitions that communicate state changes without decorative motion.

## Colors

The palette pairs warm uncoated paper neutrals with espresso-carbon ink, reserving Athal amber for primary focus and high-legibility ink stamps for pipeline telemetry.

### Primary
- **Amber Primary** (`#D97706`): Active pipeline borders, focus outlines (`2px solid`), progress bar fill, text selection highlight, and active inspector tab underline.
- **Amber Bright** (`#F59E0B`): Primary CTA button surface paired exclusively with Espresso Ink (`#1C1917`) label text for high daylight contrast; darkens to **Amber Hover** (`#B45309`) on hover or border stroke.
- **Amber Tint & Ink** (`#FEF3C7` / `#92400E`): Active stage step wash, drop-zone dragover highlight, and amber stamped badge surface/text pairing.

### Secondary
- **Stamp Green & Tint** (`#15803D` / `#DCFCE7`): Chrome CDP online confirmation, completed pipeline stages, copyright-check indicator icon, and success toasts (`#14532D` toast ground).
- **Stamp Crimson & Tint** (`#B91C1C` / `#FEE2E2`): Pipeline failure stamps, halted stages, and error toasts (`#7F1D1D` toast ground). *(Note: The shipped build uses `#B91C1C` rather than `#DC2626` for stronger contrast against light bone and rose tints.)*
- **Stamp Cobalt & Tint** (`#1D4ED8` / `#DBEAFE`): Active Chrome CDP publishing states (`uploading`, `countdown`, `closing`) and informational status stamps.

### Neutral
- **Paper Ground** (`#F4EFE6`): Root viewport backdrop, segmented control wells, and chip backgrounds; also serves as primary light ink (`--ink-on-dark`) inside dark plates.
- **Archival Rail & Deep Rail** (`#EAE3D5` / `#E1D8C6`): Sticky studio header, right-hand inspector rail, inspector tab strip, and range slider track.
- **Bone Sheet & Inset Well** (`#FFFDF9` / `#FAF7F2`): Primary editor cards (`.sheet`), inspector spec groups, and recessed form input/step wells.
- **Proof Plate & Stage** (`#141210` / `#1D1A17` / `#0A0908`): Bordered `9:16` proofing plate housing, toggle button well, terminal log well, and `9:16` / `16:9` video canvas.
- **Espresso Ink & Stone Ramp** (`#1C1917` / `#44403C` / `#57534E`): Primary body/heading ink and ink-button fill (`#1C1917`), secondary labels (`#44403C`), and muted metadata (`#57534E`), paired with `#A8A29E` muted ink on dark plates.
- **Hairline Borders** (`#C9BFA9` / `#DFD7C8`): Standard `1px` card/input/divider strokes (`#C9BFA9`) and internal section header rules (`#DFD7C8`).

### Named Rules
**The Espresso-on-Amber Rule.** Never place white or cream text on Amber Primary (`#D97706`) or Amber Bright (`#F59E0B`) buttons; pair amber button fills exclusively with Espresso Ink (`#1C1917`), and use Amber Ink (`#92400E`) on Amber Tint (`#FEF3C7`) for stamped badges.

**The Dark Plate Isolation Rule.** Reserve near-black surfaces (`#141210`, `#0A0908`) strictly for the Proof Plate and the Terminal Log Well so video framing and streaming logs retain dark-room contrast inside a daylight workspace.

## Typography

**Title & Headline Font:** `Barlow` (with `-apple-system, BlinkMacSystemFont, Segoe UI, sans-serif`)
**Body Font:** `Barlow` (with `-apple-system, BlinkMacSystemFont, Segoe UI, sans-serif`)
**Label / Mono Font:** `JetBrains Mono` (with `ui-monospace, SFMono-Regular, Menlo, monospace`)

**Character:** Semi-condensed, industrial `Barlow` gives forms and action controls compact clarity without feeling generic, while `JetBrains Mono` with `tabular-nums` turns timestamps, percentages, file paths, and status stamps into scannable ledger telemetry.

### Hierarchy
- **Title** (`700`, `1.15rem`, `1.1` line-height, `-0.02em` tracking): Studio wordmark (`LoopFlow`) in the sticky header.
- **Headline** (`700`, `14px`, `1.2` line-height, `0.02em` tracking, uppercase): Card section headings (`Source Input`, `Facebook Post & Render`) and inspector group titles (`12.5px`, `0.05em`).
- **Body** (`400`, `15px` root / `13.5px` inputs, `1.45`–`1.5` line-height): Prompt and caption textareas, workflow status messages, and instructional descriptions.
- **Label** (`600`, `12.5px`–`13px`, `1.2` line-height): Button labels, form field labels, and segmented control toggles.
- **Mono Metric** (`700`, `15px`, `1.2` line-height, `tabular-nums`): Live pipeline completion percentage (`0%`–`100%`) anchored beside the progress track.
- **Mono Stamp** (`600`, `11px`, `1.2` line-height, `0.05em`–`0.06em` tracking, uppercase, `tabular-nums`): Status stamps (`READY`, `1080P60`, `CDP POST`), `PROOF PLATE · 9:16` header, and step numbers (`01`–`03`).
- **Mono Log** (`400`, `12px`, `1.6` line-height, `tabular-nums`): Terminal log lines, file paths, character counters, and export metadata (`MB · timestamp`).

### Named Rules
**The Tabular Telemetry Rule.** Every numeric readout that updates or aligns across rows—percentages, step indices, character counters, file sizes, timestamps, and slider readouts—must use `JetBrains Mono` with `font-variant-numeric: tabular-nums` so digits never jitter during polling.

## Layout

LoopFlow organizes the studio as a sticky header (`10px 24px` padding), a full-width 3-stage pipeline strip (`8px 24px` padding), and a two-zone workspace below:

- **Desktop (`> 1240px`):** A fluid main workspace (`minmax(0, 1fr)`) paired with a `410px` right-hand Inspector rail separated by a `1px solid #C9BFA9` vertical hairline. Inside the main pane (`14px 20px 18px` padding, `16px` gap), the left editor stack (`12px` vertical gap) sits alongside a fixed-width `310px` bordered `9:16` Proof Plate.
- **Compact Workspace (`<= 1240px`):** The Inspector rail narrows to `360px` and the main pane collapses to a single column (`1fr`), placing the Proof Plate below the editor stack at `max-width: 240px` (`max-height: 380px`).
- **Single-Column Tablet (`<= 960px`):** The workspace stacks into one vertical column (`1fr`) with a horizontal `1px` divider replacing the vertical split; pipeline steps stack vertically (`1fr`) and the progress track wraps to full width.
- **Mobile (`<= 600px`):** Outer horizontal gutters tighten from `24px`/`20px` to `12px`. The three pipeline steps re-enter a compact `repeat(3, minmax(0, 1fr))` row (`6px` gap) that hides secondary `.step-detail` copy, and the primary `1-Click Generate & Post to FB` button promotes above secondary actions (`order: -1`).

Spacing follows a tight `4px` / `6px` / `8px` / `12px` / `16px` / `24px` rhythm, keeping the primary source editor, publishing controls, and live `9:16` preview visible together on desktop without vertical hunting.

## Elevation & Depth

This system is **flat by default**: structural depth comes from stepped warm paper grounds (`#F4EFE6` → `#EAE3D5` → `#FFFDF9`) and crisp `1px`–`2px` hairline borders rather than ambient drop shadows or frosted glass blur.

### Shadow Vocabulary
- **Toast Overlay** (`box-shadow: 0 8px 20px rgba(28, 25, 23, 0.22)`): Applied exclusively to `.toast` notifications floating at `z-index: 60` over the desk.
- **Slider Thumb Grip** (`box-shadow: 0 1px 2px rgba(28, 25, 23, 0.25)`): Micro-elevation separating the `16px` range slider thumb from its recessed `#E1D8C6` track.
- **Online Beacon Ring** (`box-shadow: 0 0 0 2px rgba(21, 128, 61, 0.22)`): Crisp `2px` ring around the `7px` active Chrome CDP indicator dot.
- **Proof Overlay Drop-Shadow** (`filter: drop-shadow(0 1px 3px rgba(0, 0, 0, 0.5))`): Keeps the previewed PNG watermark logo legible over bright video frames inside the `#0A0908` stage.

### Named Rules
**The Flat-By-Default Rule.** Sheets, buttons, pipeline cards, and the Proof Plate carry zero box-shadow at rest or on hover; state changes communicate through border darkening (`#C9BFA9` → `#1C1917`), background tint swaps, and a subtle `1px` active press (`translateY(1px)`).

## Shapes

The system uses crisp rectilinear card-stock geometry with restrained corner radii (`2px`–`6px`) and zero pill-shaped containers except for the `7px` status beacon dot (`50%`).

- **Micro Tags & Overlay Badges (`2px`):** Terminal log level tags (`OK`, `ERR`, `WARN`) and watermark fallback box.
- **Stamps & Inner Controls (`3px`):** Stamped status tokens, segmented control inner buttons, range slider track/thumb, inspector count pills, and proof plate toggle.
- **Interactive Primitives (`4px`, `--radius-sm`):** All buttons, inputs, textareas, selects, segmented outer tracks, quick-tag chips, pipeline step cards, export rows, and toasts.
- **Major Compartments (`6px`, `--radius-md`):** Sheet cards, drag-and-drop upload zone (`1.5px dashed`), Proof Plate housing (`2px solid #1C1917`), inspector spec groups, and terminal log well (`1.5px solid #1C1917`).
- **Aspect-Locked Proof Frame:** `9 / 16` vertical stage by default (`max-height: 540px`), toggling cleanly to `16 / 9` (`max-height: 240px`) when Landscape mode is selected.

## Components

### Buttons
Tactile, flat rectangular controls (`4px` radius, `8px 13px` default or `5px 10px` `--sm`) that pair `13px` Barlow Semibold text with `14px`–`15px` inline icons.
- **Shape:** Rectilinear (`4px` radius), `1px solid` border.
- **Primary (`--primary`):** Amber Bright (`#F59E0B`) fill, `#B45309` border, Espresso Ink (`#1C1917`) text; shifts to `#D97706` / `#92400E` on hover.
- **Ink (`--ink`):** Espresso Ink (`#1C1917`) fill and border with Bone Sheet (`#FFFDF9`) text for local render/save commitments; shifts to `#292524` on hover.
- **Secondary & Ghost:** Bone Sheet (`#FFFDF9`) with `#C9BFA9` hairline border (darkening to `#1C1917` on hover), or transparent `--ghost` buttons that reveal `#E1D8C6` rail tint on hover. All buttons depress `1px` on `:active`, use `2px solid #D97706` (`outline-offset: 2px`) on `:focus-visible`, and drop to `0.5` opacity when `:disabled`.

### Chips & Stamped Tokens
Compact inline metadata and tag insertion pills that separate live machine telemetry from clickable prompt/hashtag helpers.
- **Stamped Status Tokens (`.stamp`):** `3px` radius, `1.5px solid` border, `3px 8px` padding, `11px` uppercase `JetBrains Mono` (`0.05em` tracking). Variants: `--muted`, `--ok` (`#15803D` on `#DCFCE7`), `--amber` (`#92400E` on `#FEF3C7`), `--info` (`#1D4ED8` on `#DBEAFE`), and `--err` (`#B91C1C` on `#FEE2E2`).
- **Quick-Tag Chips (`.chip`):** `4px` radius, `1px solid #C9BFA9`, `#F4EFE6` fill, `#44403C` text (`12px` Medium, `4px 9px` padding), shifting to `#FFFDF9` with `#1C1917` border on hover.

### Cards / Containers
Structured paper sheets and inset spec groups with explicit internal header dividers.
- **Corner Style:** `6px` radius (`--radius-md`) for `.sheet`, `.spec-group`, and `.proof-plate`; `4px` radius for `.export-row` and `.preset-banner`.
- **Background:** Bone Sheet (`#FFFDF9`) resting over Paper Ground (`#F4EFE6`) or Archival Rail (`#EAE3D5`).
- **Shadow Strategy:** None; depth relies on `1px solid #C9BFA9` outer borders and `1px solid #DFD7C8` bottom dividers under `.sheet-head` and `.spec-group-head`.
- **Internal Padding:** `13px 16px` (`10px` gap) on workspace sheets; `14px` (`12px` gap) on inspector spec groups; `10px 12px` on export list rows.

### Inputs / Fields
Recessed warm-paper controls engineered for clear focus feedback and monospace path/number legibility.
- **Style:** `1px solid #C9BFA9`, `#FAF7F2` inset background, `4px` radius, `7px 10px` padding, `13.5px` Barlow (or `12px`–`12.5px` `JetBrains Mono` for UUIDs, URLs, and file paths). Range sliders use a `6px` `#E1D8C6` track with a `16px` `#1C1917` thumb that turns `#D97706` on hover.
- **Focus:** Transitions border to `#D97706`, lifts background to `#FFFDF9`, sets `caret-color: #D97706`, and shows a `2px solid #D97706` focus-visible ring.

### Navigation
Dual-tier switching separating source-mode selection from inspector sub-panes.
- **Segmented Controls (`.seg-group`):** `2px` inset padding on `#F4EFE6` with `1px solid #C9BFA9` border (`4px` radius); active `.seg-btn` flips to `#1C1917` fill with `#FFFDF9` text.
- **Inspector Tabs (`.inspector-tabs`):** 3-column flush grid on `#E1D8C6` separated by `1px solid #C9BFA9` right dividers. Active `.itab` lifts to `#FFFDF9` with a `2px` bottom rule in `#D97706` and an embedded `.itab-count` monospace badge.

### Signature Components: 9:16 Proof Plate & Pipeline Ledger Strip
- **9:16 Proof Plate (`.proof-plate`):** A `2px solid #1C1917` dark housing (`#141210`, `6px` radius, `12px` padding) containing an aspect-locked `#0A0908` stage (`9/16` or `16/9`), live CSS-scaled PNG logo and text watermark overlay layer, `#1D1A17` overlay toggle (`#FCD34D` when active), and `#2D2925`-bordered telemetry footer (`1080×1920`).
- **Pipeline Ledger Strip (`.pipeline-strip`):** Sticky-below-header bar holding three numbered stage cells (`01 Source`, `02 Render`, `03 Publish`) that transition from `#FAF7F2` muted to `#FEF3C7` active (`#D97706` border), `#F0FDF4` done (`#15803D` border), or `#FEF2F2` error (`#B91C1C` border), paired with a `7px` progress track and tabular completion readout.

## Do's and Don'ts

### Do:
- **Do** anchor all light workspaces on `#F4EFE6` Paper Ground, `#EAE3D5` Archival Rail, and `#FFFDF9` Bone Sheets separated by `1px solid #C9BFA9` hairlines.
- **Do** pair `#F59E0B` / `#D97706` amber button fills exclusively with `#1C1917` Espresso Ink text to guarantee daylight contrast.
- **Do** render every status token, step index, counter, file path, and progress metric in `JetBrains Mono` with `font-variant-numeric: tabular-nums`.
- **Do** keep live video proofing (`#141210` / `#0A0908`) and execution logs (`#141210`) inside bordered dark plates rather than dark-theming the entire page.
- **Do** enforce `prefers-reduced-motion: reduce` and keep transitions between `120ms` and `220ms` using `cubic-bezier(0.16, 1, 0.3, 1)`.

### Don't:
- **Don't** introduce glassmorphism (`backdrop-filter`), neon glows, or ambient drop shadows on `.sheet`, `.spec-group`, or `.proof-plate` surfaces.
- **Don't** put white (`#FFFFFF` / `#FFFDF9`) text on Amber Primary (`#D97706`) or Amber Bright (`#F59E0B`) backgrounds.
- **Don't** add pill radii (`9999px`) to buttons, chips, or stamped tokens—preserve the `3px`–`6px` archival card-stock geometry.
- **Don't** block the studio with modal `alert()` or `confirm()` dialogs; route transient feedback through the `#toast-tray` at bottom-right.
