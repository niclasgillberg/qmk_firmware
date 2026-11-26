# nix: Miryoku-based QWERTY

An independent experimental keymap for the 42-key Piantor and modified Moonlander. `niclas` is unchanged. Edit `users/nix/keymap.h` to customize both keyboards, `config.h` for timing, and `rules.mk` for features.

The core assignments and timing are adapted from [Miryoku by Manna Harbour](https://github.com/manna-harbour/miryoku), using its QWERTY alpha alternative and default navigation and CUA clipboard bindings. Adapted code is licensed GPL-2.0-or-later. This is a standalone starting point, not the complete upstream Miryoku userspace.

## Base layout

Positions are viewed from above, left to right on each hand:

```text
Tab    Q       W       E       R       T       Y       U       I       O       P       [
Ctrl   A/GUI   S/Alt   D/Ctrl  F/Shift G       H       J/Shift K/Ctrl  L/Alt   ;/GUI   '
GUI    Z       X       C       V       B       N       M       ,       .       /       AltGr
                        Esc/Media Space/Nav Tab/Mouse   Enter/Sym Backspace/Num Delete/Fun
```

For dual-function keys, tap for the first action and hold for the second. The extra outer-column keys are Tab, Ctrl, GUI on the left and `[`, quote, AltGr on the right; these are plain keys. Other layers inherit the outer keys, except Symbols, whose left outer column provides `~`, `|`, and `:`.

Both hands mirror the same home-row order: GUI, Alt, Ctrl, Shift from pinkie to index. Semicolon stays on the right home-row pinkie, with GUI on hold. Auto Shift applies to numbers and symbols, not letters: holding an eligible key for 240 ms types its shifted version. Symbol legends assume the computer uses US layout unless a Swedish alternative is stated below.

### Tap-hold timing

| Key | Term | Decides hold when |
| --- | --- | --- |
| Home-row GUI/Alt/Ctrl/Shift | 250 ms | held past 250 ms, or a key on the **other** hand is pressed and released while it is held (Permissive Hold) |
| Layer thumbs | 200 ms | held past 200 ms |

Chordal Hold settles a home-row mod as a letter when the next key is on the same hand, thumbs included, so slow same-hand rolls such as `sd`, `as` or `a` + Space stay text. Same-hand chords therefore need the other hand's modifier: a capital S is J+S, and Ctrl+C is K+C, not D+C. Holding a home-row key past 250 ms before pressing the other key, or using the plain outer-column Ctrl and GUI keys, also works. Same-hand modifier+thumb combinations follow the same rule: GUI+Space is `;` + Space. Layer thumbs themselves are exempt when held first, so the layers combine with either hand. `chordal_hold_layout` in `keymap.h` defines the handedness for both keyboards.

### Backspace repeat

For the Backspace/Num thumb key, tap and release, then press again within 200 ms and keep holding to repeat Backspace instead of activating Numbers. A normal hold without the preceding quick tap still activates Numbers. The computer controls the repeat delay and speed. This window follows `TAPPING_TERM` in `config.h`.

Quick Tap repeat remains disabled for Space, the other layer-tap keys, and the home-row modifiers.

### Mod-tap typing guard

Flow Tap uses a 150 ms typing-context window for the home-row GUI, Alt and Ctrl. When one follows an eligible typing key within that window, QMK settles it as a tap instead of a modifier, even if held. After a pause, the normal tap-hold rules above apply. An intentional shortcut immediately after typing can therefore become a letter instead; briefly pause before starting the modifier chord.

The hook retains QMK's default eligibility and hotkey checks: letters, comma, dot, semicolon, slash, and Space count as typing. The custom F22–F24 Swedish keys do not count as preceding typing keys. Home-row Shift and the layer-tap keys are excluded as Flow Tap targets. Capitals usually follow Space or a letter (camelCase), exactly where the guard would turn them into letters; Chordal Hold and Permissive Hold still apply to Shift. `FLOW_TAP_TERM` in `config.h` controls the window; it is based on preceding typing, not a fixed delay after every modifier press.

### Swedish text

Keep using your existing computer shortcut to switch between US and Swedish layouts. The key next to P sends `KC_LBRC`: `[` in US mode and `å` in Swedish mode. The home-row semicolon and outer quote become `ö` and `ä`, respectively. GUI-on-hold is unchanged.

Symbols provides Å, Ä, Ö from top to bottom in the right hand's innermost column, at `R00`, `R10`, and `R20`, the Base Y/H/N positions. These work with the computer in US or Swedish mode through your existing Linux XKB option `swe:letters`. The right thumb still holds Symbols, while these positions can be reached by the index finger. The plain Shift/Ctrl/Alt/GUI keys to their right are unchanged.

| Symbols position | QMK alias | Sent key | Output with `swe:letters` |
| --- | --- | --- | --- |
| R00 | `NIX_ARNG` | F22 | å / Shift: Å |
| R10 | `NIX_ADIA` | F23 | ä / Shift: Ä |
| R20 | `NIX_ODIA` | F24 | ö / Shift: Ö |

Hyprland already enables `grp:win_space_toggle,swe:letters` in your `hyprland.lua`. The custom option is defined by `~/.config/xkb/rules/evdev` and `~/.config/xkb/symbols/swefn`, managed by your dotfiles' system role. The custom rules must load after the default rules, and the letter keys must explicitly use the `ALPHABETIC` type for `Group1`; otherwise defaults can override the letters or their Shift behavior. The firmware sends ordinary F22–F24 keycodes, and Linux maps those to the letters. No Compose key, Unicode-entry sequence, layout change, or modifier remapping is needed.

On another computer without this XKB option, these keys send F22–F24 instead of Swedish letters. Linux defaults may interpret them as touchpad or other system controls. Shift and Caps Lock are handled by Linux; Auto Shift does not capitalize these function-key mappings. QMK Caps Word is not automatically Swedish-aware, so use Shift for these letters. Base still follows the active computer layout as before. Other symbol keys also change meaning in Swedish mode, for example US `@` becomes `"`.

## Layers

| Hold | Layer | Actions on the other hand |
| --- | --- | --- |
| Left outer thumb, Esc | Media | Playback, volume, and Moonlander RGB |
| Left middle thumb, Space | Nav | Arrows, home/end, page movement, clipboard, Caps Word |
| Left inner thumb, Tab | Mouse | Cursor movement, scrolling, mouse buttons |
| Right inner thumb, Enter | Sym | Brackets, symbols, and operators |
| Right middle thumb, Backspace | Num | Numbers and unshifted punctuation |
| Right outer thumb, Delete | Fun | F1–F12, Print Screen, Scroll Lock, Pause, App |

On thumb layers, the holding hand has plain GUI, Alt, Ctrl, and Shift on its home row. Unused core positions are disabled so held keys do not leak letters. The normal thumb actions are mirrored onto the opposite hand where appropriate for repeat and editing.

### Numbers

Hold Backspace. The digits follow number-row order on the left hand:

```text
`   [   ]   \   =        (Auto Shift: ~ { } | +)
1   2   3   4   5
6   7   8   9   0

Left thumbs:  .   -   Shift
```

For Hyprland workspaces, hold Backspace first, then the right pinkie (plain GUI on this layer), then tap the digit. Add the left inner thumb (Shift) for GUI+Shift+digit. Pressing the pinkie before Backspace types `;`, because both are on the right hand.

Clipboard uses Shift+Delete for cut, Ctrl+Insert for copy, Shift+Insert for paste, and the dedicated Undo/Again keycodes. Some applications need the Undo/Again keys rebound. Change `NIX_UNDO`, `NIX_REDO`, `NIX_CUT`, `NIX_COPY`, and `NIX_PASTE` at the top of `keymap.h` if you prefer Ctrl+Z/Y/X/C/V.

### Symbols

All three bracket pairs surround the left-hand symbol pad, including your extra `~` at the top:

```text
~    {   &   *   ~   }
|    [   $   %   ^   ]
:    (   !   @   #   )

Left thumbs:  +   -   _
```

Opening brackets share one column and closing brackets another. The extra outer column holds `~`, `|`, and `:`. Parentheses no longer occupy the thumbs, leaving room for `+` and `-` alongside `_`. Square brackets also remain on Numbers. The right-hand inner column provides the Linux-mapped Swedish keys described above, without displacing the modifiers.

## Bootloader and lighting

Hold any layer thumb, then double-tap the top-row core pinkie key on the same hand: Q on the left, P on the right. A single tap does nothing. The six extra outer-column keys do not activate the bootloader.

On Moonlander, Media's right top row controls RGB toggle, animation, hue, saturation, and brightness. These positions are disabled on Piantor. Unlike upstream Miryoku, Shift does not reverse these controls; assign the corresponding QMK decrease/previous keycodes if needed. Caps Word is included, but its shifted Caps Lock override is not.

Upstream alternate Base/Extra/Tap switching, layer locks, Bluetooth/output controls, and optional thumb combos are not included. Their unused core positions are disabled. All seven layers are defined directly in one editable header instead of generated from upstream files.

## Physical mapping

The Moonlander adapter at `keyboards/zsa/moonlander/keymaps/nix/layout.h` is copied from your working `niclas` mapping, including its thumb positions and disabled switches. It is independent, so future mapping changes in one keymap do not change the other.

Its arguments use these shared Piantor positions:

```text
L00 L01 L02 L03 L04 L05       R00 R01 R02 R03 R04 R05
L10 L11 L12 L13 L14 L15       R10 R11 R12 R13 R14 R15
L20 L21 L22 L23 L24 L25       R20 R21 R22 R23 R24 R25
            LT0 LT1 LT2       RT0 RT1 RT2
```

## Keymap viewer

Open `users/nix/viewer/index.html` in a browser. The viewer uses a dark theme. Select a layer from the menu, or click one of the Base layer's layer-tap keys to view its target layer. Click the highlighted activation key again to return to Base. Other keys show their QMK expression when selected. Enter and Space activate focused key buttons too. Blue secondary labels show hold actions, with `2 taps` marking the guarded bootloader action. Transparent keys show their Base action, and RGB keys are marked as Moonlander-only. The three Swedish keys show Å/Ä/Ö with a `Linux` label; key details explain the required `swe:letters` option and underlying function keys.

The repository ignores the generated `index.html`. Generate it after a fresh checkout, or refresh it after editing `users/nix/keymap.h`:

```sh
just -f users/nix/justfile viewer
```

From `users/nix`, `just viewer` is enough. Without `just`, run `python3 users/nix/viewer/generate.py`.

The viewer works offline, needs no server, and does not access your keyboard or detect your computer's layout or XKB configuration. It displays one selected layer above Base, not combinations of simultaneously held layers. Unknown keycodes are shown verbatim. The generator supports the current RGB conditional and labels F22–F24 according to the documented Linux mapping; unsupported preprocessor conditions fail explicitly rather than guessing. It does not evaluate arbitrary C or resolve arbitrary keycodes from other files.

To test the generator or check whether the page matches the source:

```sh
python3 -m unittest discover -s users/nix/viewer -p 'test_*.py'
python3 users/nix/viewer/generate.py --check
```

## Build and flash

From the repository root:

```sh
qmk compile -kb beekeeb/piantor -km nix
qmk compile -kb zsa/moonlander -km nix
```

To flash, replace `compile` with `flash`. Flash both Piantor halves individually with the same firmware. Use the physical BOOTSEL/reset controls when switching from an existing keymap. This build does not include Vial support.

To check the per-key tap-hold policies, the home-row mod positions and the Chordal Hold handedness with a host C compiler:

```sh
python3 -m unittest discover -s users/nix -p 'test_tap_hold.py'
```
