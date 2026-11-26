---
name: nix keymap viewer
colors:
  page: "#101722"
  surface: "#1d2a3d"
  ink: "#e8eef8"
  muted: "#a5b3c8"
  line: "#465774"
  accent: "#9dbdff"
  accent-wash: "#263d60"
  inactive: "#151e2c"
  dual-line: "#5f7fab"
typography:
  body:
    fontFamily: 'ui-sans-serif, "Segoe UI", sans-serif'
  title:
    fontSize: "1.75rem"
    fontWeight: 650
  key-label:
    fontSize: "0.875rem"
    fontWeight: 600
rounded:
  control: "8px"
  key: "10px"
---

# Design: nix keymap viewer

## Overview

A compact keyboard reference, not a keyboard editor. The user's confirmed plain offline page and shared 42-key view define the scope. These rules apply only to this viewer, not the firmware repository.

## Colors

The user requested dark mode. Dark blue-gray backgrounds keep light key legends readable. Blue identifies dual-function keys, the current layer's activation keys, selection, and keyboard focus. Disabled keys retain a text label as well as a muted surface. Native controls use the dark color scheme.

## Typography

Use installed UI fonts without external requests. Reserve monospace for actual QMK expressions. Key labels may be abbreviated; the detail view retains the source expression.

## Layout

The title and native layer selector precede two staggered six-column hands. The three left thumb keys occupy columns 4–6, the right thumbs columns 1–3, always in source order. At 780px and below, stack the hands without reordering keys. The selected-key details sit below the legend.

## Elevation & Depth

Use borders and tonal surfaces, not shadows or decorative effects.

## Components

The layer selector uses native keyboard interaction. Layer-tap keys navigate to their target layer when clicked or activated with Enter/Space; an active layer trigger returns to Base. Focus stays on the same logical key after navigation, and focusing alone never changes layers. Other key buttons show details. Buttons expose tap, hold, position, and hardware caveats through accessible labels and a live detail area. Transitions are limited to 150ms state changes and disabled for reduced motion. No images, downloads, or network assets are required.

## Do's and Don'ts

- Generate assignments from `../keymap.h`; never hand-edit the data in `index.html`.
- Show the current Base action for transparent keys, with inheritance explained in details.
- Mark held layer triggers without pretending their disabled layer slots are tap actions.
- Keep board-specific RGB caveats visible.
- Linux-mapped Swedish keys show their letter and a separate `Linux` caption, not a fake hold action or hardware restriction. Details name the required XKB option and explain that otherwise the keys are F22–F24. The viewer does not detect host configuration.
- Do not add editing, flashing, or simultaneous-layer simulation implicitly.
