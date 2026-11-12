# Shared Piantor and Moonlander keymap

Both keyboards use the same 42-key layers. Only the Moonlander's physical switch mapping is separate. Build each keyboard with the keymap name `niclas` so QMK loads this userspace directory.

## Edit the shared configuration

`users/niclas/keymap.h` contains your five-layer Piantor configuration recovered from `origin/niclas-kb`, commit `cf2712f3be` from November 19, 2024. Its original path was `keyboards/beekeeb/piantor/keymaps/niclas-km/keymap.c`. All key assignments and layer indices are preserved; only the layout macro changed to `LAYOUT_shared`.

Layers `0`, `1`, and `2` are your base layouts. Hold the left middle thumb key for layer `3`, numbers and symbols, or the right middle thumb key for layer `4`, navigation, media, and function keys. Layer `4` has `DF(0)`, `DF(1)`, and `DF(2)` keys for switching the base layout, plus `QK_BOOT` at its top-left position. Preserve the layer indices unless you also update the `MO(...)` and `DF(...)` references.

Make future layer changes in `users/niclas/keymap.h`, using `LAYOUT_shared(...)` for each layer. Put custom keycodes and helper definitions before the array. Shared callbacks, combos, and other keymap code can also live in this header, since each firmware includes it exactly once.

Copy shared settings from your existing `config.h` into `users/niclas/config.h`, and shared feature flags from `rules.mk` into `users/niclas/rules.mk`. Hardware-specific settings belong in the corresponding keyboard's `keymaps/niclas/` directory. If you prefer a separate file for shared behavior, create `users/niclas/niclas.c`, add `SRC += niclas.c` to the shared `rules.mk`, and keep the `keymaps` array out of that file.

The Piantor adapter at `keyboards/beekeeb/piantor/keymaps/niclas/keymap.c` needs no changes.

## Enter your Moonlander mapping

Edit `keyboards/zsa/moonlander/keymaps/niclas/layout.h`. The macro arguments name the shared Piantor positions, viewed from above:

```text
L00 L01 L02 L03 L04 L05       R00 R01 R02 R03 R04 R05
L10 L11 L12 L13 L14 L15       R10 R11 R12 R13 R14 R15
L20 L21 L22 L23 L24 L25       R20 R21 R22 R23 R24 R25
            LT0 LT1 LT2       RT0 RT1 RT2
```

For example, `L00` gets whatever keycode you assigned to the Piantor's top-left key on the active layer. Position names describe positions, not fixed letters or actions.

The macro's `LAYOUT(...)` output lists all 72 Moonlander switches, including those you removed. Every entry starts as `KC_NO`. Replace the entries for the switches you kept with their Piantor position names. Use all 42 position names exactly once, and leave the other 30 entries as `KC_NO`, not transparent keys.

To identify the Moonlander positions, this is the same argument order with labels from its stock base layer. Labels identify switches only, not the actions your new keymap will assign:

```text
   =    1    2    3    4    5   Left       Right   6    7    8    9    0    -
 Del    Q    W    E    R    T  Layer       Layer   Y    U    I    O    P    \
Bspc    A    S    D    F    G  Hyper         Meh   H    J    K    L    ;    '
Shft    Z    X    C    V    B                      N    M    ,    .    / Shft
   ` Pair AltSh Left Right   [large L]   [large R] Up Down    [    ] Layer
                        Space Bspc GUI       Alt Tab Enter
```

For example, if your Piantor's top-left position belongs on the Moonlander's stock `Del` switch, replace the first `KC_NO` on the second output row with `L00`. Thumb positions can go on any kept switches, including the large thumb keys.

Once you've filled and checked the mapping, set `MOONLANDER_MAPPING_READY` to `1`. Until then, the Moonlander build intentionally fails to prevent flashing an empty layout. This flag is a manual confirmation, not an automatic mapping validator.

## Build

From the repository root, with the QMK build environment installed:

```sh
qmk compile -kb beekeeb/piantor -km niclas
qmk compile -kb zsa/moonlander -km niclas
```

After checking your mapping, use the corresponding `qmk flash` command instead of `qmk compile` to flash each keyboard. Keep access to each board's physical bootloader/reset mechanism, or assign `QK_BOOT` somewhere in your shared layers.

The Moonlander adapter does not inherit the stock keymap's Oryx configuration or lighting controls. Keep Moonlander-only lighting code out of the shared layers unless it is guarded for that keyboard.
