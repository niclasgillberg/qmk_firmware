# nix keymap viewer

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Confirmed: offline HTML, CSS, and JavaScript, without a framework or server. A Python standard-library generator reads the QMK source.

## Users and purpose

Niclas uses this reference while learning and customizing the shared `nix` keymap. Select a layer and inspect its tap and hold actions across the shared 42-key arrangement.

## Constraints

The key assignments come from `users/nix/keymap.h`, not a separately maintained copy. Regenerate the page after keymap changes. The viewer is read-only and never connects to or flashes a keyboard. It shows shared logical positions, not both keyboards' physical shapes. Conditional Moonlander RGB assignments must not be presented as Piantor functionality.

## Evidence

The eight current layers and macros in `../keymap.h`, with physical position naming documented in `../readme.md`.
