---
name: "Honeypot Lab"
description: "A restrained, ticket-wallet-inspired analyst workspace for reviewing locally generated SSH lab sessions."
colors:
  carrier-navy: "#17314d"
  navy-hover: "#25496c"
  signal-red: "#b9342b"
  crisp-paper: "#f5f7f8"
  ink: "#192838"
  muted: "#465564"
  rule: "#d5dfe3"
  carbon-purple: "#72516d"
  rail-paper: "#e7ecef"
  white-stock: "#ffffff"
  reviewed-green: "#315a49"
  focus-ochre: "#9a6f36"
typography:
  display:
    fontFamily: "Barlow Condensed, system-ui, sans-serif"
    fontSize: "28px"
    fontWeight: 700
    lineHeight: 1.2
  headline:
    fontFamily: "Barlow Condensed, system-ui, sans-serif"
    fontSize: "18px"
    fontWeight: 700
  title:
    fontFamily: "Barlow Condensed, system-ui, sans-serif"
    fontSize: "14px"
    fontWeight: 700
  body:
    fontFamily: "system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "13px"
  label:
    fontFamily: "system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "12px"
    fontWeight: 650
    letterSpacing: "0.06em"
rounded:
  none: "0"
spacing:
  xs: "7px"
  sm: "10px"
  md: "12px"
  lg: "16px"
  xl: "20px"
  2xl: "22px"
  3xl: "34px"
  4xl: "38px"
components:
  button-primary:
    backgroundColor: "{colors.carrier-navy}"
    textColor: "{colors.white-stock}"
    rounded: "{rounded.none}"
    padding: "9px 17px"
    height: "42px"
  button-primary-hover:
    backgroundColor: "{colors.navy-hover}"
    textColor: "{colors.white-stock}"
    rounded: "{rounded.none}"
    padding: "9px 17px"
    height: "42px"
  input-search:
    backgroundColor: "{colors.white-stock}"
    textColor: "{colors.ink}"
    rounded: "{rounded.none}"
    padding: "9px 11px"
    height: "42px"
  card-detail:
    backgroundColor: "{colors.white-stock}"
    textColor: "{colors.ink}"
    rounded: "{rounded.none}"
    padding: "20px"
  status-new:
    backgroundColor: "{colors.white-stock}"
    textColor: "{colors.signal-red}"
    rounded: "{rounded.none}"
    padding: "3px 7px"
  status-reviewed:
    backgroundColor: "{colors.white-stock}"
    textColor: "{colors.reviewed-green}"
    rounded: "{rounded.none}"
    padding: "3px 7px"
---

# Design System: Honeypot Lab

## Overview

**Creative North Star: "The Jet-age Ticket Wallet"**

The interface is a familiar analyst workspace translated through a crisp mid-century carrier vernacular. Carrier navy establishes the framing, crisp white stock separates working surfaces, and restrained signal-red accents mark unreviewed triage states. System UI keeps input and table behavior legible and native; Barlow Condensed supplies the only display voice.

The product remains an operating dashboard, not a travel poster or an incident console. Density is deliberate: desktop uses a persistent session table beside the selected detail, while mobile puts the active detail and timeline first and retains search, filters, and the session list.

**Key Characteristics:**
- Carrier navy masthead and primary controls
- Carbon-purple serial treatment for session IDs and event timestamps
- Red-bordered review status text and explicit simulation boundary
- Flat paper surfaces with hairline rules instead of decorative elevation
- Barlow Condensed only for brand and heading roles

## Colors

The palette is navy-led, white-stocked, and sparsely accented. The red is informational emphasis rather than a large field.

### Primary
- **Carrier Navy** (#17314d): Masthead, primary search/action controls, and the structural desktop frame.
- **Signal Red** (#b9342b): Unreviewed and attention-state text, with restrained accent use for status borders and current controls.

### Neutral
- **Crisp Paper** (#f5f7f8): Main application canvas.
- **Ink** (#192838): Default text and selected row/session text.
- **Muted Slate** (#465564): Supporting prose and count text.
- **Rail Paper** (#e7ecef): Fixed desktop navigation rail.
- **Rule** (#d5dfe3): Table and timeline dividers.
- **White Stock** (#ffffff): Controls, table, detail, and status surfaces.

### Tertiary
- **Carbon Purple** (#72516d): Tabular session serials and event timestamps.
- **Reviewed Green** (#315a49): Explicit reviewed status text.
- **Navy Hover** (#25496c): Primary control hover state.
- **Focus Ochre** (#9a6f36): High-contrast keyboard focus ring.

### Named Rules
**The Serial Rule.** Session IDs and event times use carbon purple and tabular numerals; they identify a journey, not severity.

**The Boundary Rule.** The header always distinguishes activity as `SIMULATED · HOST-ONLY`; no page treatment may imply external attack evidence.

## Typography

**Display Font:** Barlow Condensed (700) for page and product headings
**Body Font:** System UI stack (`system-ui`, `-apple-system`, `Segoe UI`) for prose and controls
**Label/Mono Font:** System UI at small label sizes with tabular numerals enabled globally

The pairing makes headings direct and condensed while preserving familiar, platform-native reading for data. Barlow Condensed is loaded locally for Latin and Latin Extended subsets in both 400 and 700 weights.

### Hierarchy
- **Display** (700, 28px, 1.2): Desktop `Lab sessions` page title; 24px on narrow mobile.
- **Headline** (700, 18px): Section and session detail headings.
- **Title** (700, 14px): Timeline event titles.
- **Body** (regular, 13px desktop / 12px compact): Supporting copy, table data, and event metadata.
- **Label** (650–700, 12px, 0.06em letter spacing): Table headers and status text.
- **Brand** (700, 19px desktop / 17px mobile, 0.04em letter spacing): Masthead identity.

### Named Rules
**The Native Reading Rule.** Long metadata, commands, search, and table values use system UI; decorative condensed type is reserved for brand and headings.

**The No-Drift Numeral Rule.** Keep tabular numerals enabled globally so timestamps and serial-like identifiers align.

## Layout

At desktop, a 68px carrier-navy masthead spans the viewport. A fixed 210px navigation rail begins below it, and the main workspace is offset with 34px horizontal and 38px vertical padding. The working area uses a 1.04fr/0.96fr split with a 22px gap, with session table minimum 390px and detail minimum 360px.

At 1150px and below, the table/detail split collapses to one column. At 760px and below, the masthead is 56px high, the rail becomes static and compact, main padding is 14px/16px, and the work area becomes a column. The detail is placed before the session table (`order: -1`) on mobile. At 430px and below, the test-client column is hidden, search takes a full row, and filter/search actions share the remaining row.

The spacing vocabulary is recurrence-based rather than a large decorative scale: compact 7/10/12px gaps for controls and mobile rows; 20/22px panels and gaps; 34/38px desktop workspace padding.

## Elevation & Depth

The system is flat. White, rail, and canvas surfaces create hierarchy through large neutral fields and hairline borders; no decorative shadows are used. Depth comes from tonal contrast, the active selected-row fill, and 1px rules.

**The Flat Stock Rule.** Selected state is conveyed by `eaf0f2` tonal fill and a table-row current marker, not by lift or shadow.

## Shapes

The form language is deliberately rectilinear: every control, panel, status, and field uses square corners (0px radius). Borders are 1px, typically `d5dfe3`, `c6d0d5`, or control-specific navy/slate strokes.

**The Ticket-Wallet Rule.** Favor flat white stock, square cuts, and hairline divisions; avoid pills, thick cards, soft radii, and ornamental geometry.

## Components

### Masthead
- **Character:** Full-width carrier-navy header, 68px desktop / 56px mobile.
- **Brand:** White Barlow Condensed 700, 19px / 17px.
- **Boundary:** Square 1px outlined label reading `SIMULATED · HOST-ONLY`, 12px desktop / 11px mobile.

### Navigation
- **Style:** Desktop rail is fixed at 210px with `e7ecef` fill; item is flat white stock with a `bec9ce` border.
- **Active:** The `Lab sessions` item remains explicit with `aria-current="page"` and familiar link weight.
- **Mobile:** Rail becomes static; the item becomes an inline compact control.

### Buttons
- **Shape:** Square, 42px minimum, 9px 17px padding.
- **Primary:** Carrier navy background, white text, navy 1px border.
- **Hover:** Navy hover `#25496c`.
- **Disabled:** `#aab1b4` background/border and not-allowed cursor.
- **Review action:** Compact 36px desktop / 32px mobile, 7px 12px / 6px 10px padding.

### Inputs / Fields
- **Style:** 1px `9da8ae` border, white stock, square corners, system UI.
- **Search:** 330px desktop maximum; full width on mobile.
- **Filter:** Native select control at 42px desktop / 38px mobile.
- **Focus:** 3px ochre outline with 3px offset.

### Session Table
- **Surface:** White stock, 13px desktop / 12px mobile.
- **Header:** 12px uppercase slate labels with 0.06em letter spacing.
- **Rows:** 12px 10px desktop / 9px 6px mobile padding and 1px rule dividers.
- **Hover:** `f0f3f5`.
- **Selected:** `eaf0f2` and `aria-current="true"`.
- **Serial:** Carbon-purple session ID link.

### Status
- **New:** Signal-red 12px bold text in a 1px current-color border.
- **Reviewed:** Reviewed-green 12px bold text in a 1px current-color border.
- **Case:** Uppercase in labels while underlying review state remains `new` or `reviewed`.

### Detail Card
- **Style:** White stock, 1px `c6d0d5` border, 20px padding desktop / 12px mobile.
- **Heading:** Session ID carbon purple inside a Barlow Condensed headline.
- **Meta:** 13px desktop / 12px mobile; supporting slate prose.

### Timeline
- **Structure:** Ordered vertical list with 1px rule between events.
- **Desktop rhythm:** 128px timestamp column, remaining content, 12px gap, 13px vertical padding.
- **Mobile rhythm:** Timestamp intrinsic width, remaining content, 8px gap, 7px vertical padding.
- **Timestamp:** Carbon purple, 12px, tabular and UTC-formatted.
- **Event title:** Barlow Condensed 700 at 14px desktop / 13px mobile.
- **Metadata:** 12px system UI with command text wrapping.

### Empty State
- **Style:** Flat text block with top rule, 22px vertical opening, headline 18px, supporting copy limited to 62ch and 1.6 line height.

## Do's and Don'ts

### Do:
- **Do** keep session detail and ordered events beside or immediately before the session list according to viewport.
- **Do** make the simulation boundary visible in every first viewport.
- **Do** use carbon purple only for serial-like identifiers and time columns.
- **Do** show review state as explicit text rather than relying on color alone.
- **Do** preserve native form controls and familiar table/search/filter behavior.

### Don't:
- **Don't** use ornamental travel emblems, large route graphics, or ticket silhouettes.
- **Don't** replace system UI reading text with Barlow Condensed.
- **Don't** introduce shadows, soft corners, gradients, or decorative elevation.
- **Don't** present locally generated lab sessions as real alerts or external attack evidence.
- **Don't** hide or de-emphasize the host-only/simulated boundary.
