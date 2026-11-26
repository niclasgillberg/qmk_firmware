"""Host check of the shared keymap's per-key tap-hold policy."""

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


@unittest.skipUnless(shutil.which("cc"), "requires a host C compiler")
class TapHoldTests(unittest.TestCase):
    def test_tap_hold_policy_per_key_type(self):
        # Compile the real config, hooks and layers as one flat 42-key row;
        # tap dance hardware is irrelevant here and is checked by QMK builds.
        source = r'''
#include <assert.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include "modifiers.h"
#include "quantum_keycodes.h"
#include "config.h"

typedef struct { bool pressed; } keyrecord_t;
typedef struct { uint8_t count; } tap_dance_state_t;
typedef void (*tap_dance_action_t)(tap_dance_state_t *, void *);
static void reset_keyboard(void) {}
// Stand-in for QMK's handedness check: false means "settle as tap".
static bool get_chordal_hold_default(keyrecord_t *tap_hold, keyrecord_t *other) {
    (void)tap_hold;
    (void)other;
    return false;
}
// Mock QMK's eligibility filter to check both inputs and the hotkey veto.
static bool flow_allowed = true;
static uint16_t excluded_flow_key = KC_NO;
static bool is_flow_tap_key(uint16_t keycode) {
    return flow_allowed && keycode != excluded_flow_key;
}
#define ACTION_TAP_DANCE_FN(fn) fn
#define PROGMEM
#define MATRIX_ROWS 1
#define MATRIX_COLS 42
#define LAYOUT_shared(...) {{__VA_ARGS__}}
#include "keymap.h"

enum { THUMB_L0 = 36, SHIFT_F = 16, SHIFT_J = 19 };

#ifndef QUICK_TAP_TERM_PER_KEY
#error "QMK must use the per-key Quick Tap hook"
#endif
#ifndef FLOW_TAP_TERM
#error "QMK must enable Flow Tap"
#endif
#if !defined(CHORDAL_HOLD) || !defined(PERMISSIVE_HOLD_PER_KEY) || !defined(TAPPING_TERM_PER_KEY)
#error "QMK must use Chordal Hold and the per-key tap-hold hooks"
#endif
#if defined(PERMISSIVE_HOLD) || defined(HOLD_ON_OTHER_KEY_PRESS) || defined(HOLD_ON_OTHER_KEY_PRESS_PER_KEY)
#error "Thumb layer keys must keep the default decision mode"
#endif

int main(void) {
    keyrecord_t record = {0};
    assert(QUICK_TAP_TERM == 0);
    assert(TAPPING_TERM > 0);
    assert(FLOW_TAP_TERM > 0);
    assert(NIX_HOME_ROW_MOD_TERM > TAPPING_TERM);
    for (uint32_t code = 0; code <= UINT16_MAX; ++code) {
        uint16_t expected = code == LT(NIX_NUM, KC_BSPC) ? TAPPING_TERM : 0;
        assert(get_quick_tap_term((uint16_t)code, &record) == expected);
    }

    // Home-row mods are GUI/Alt/Ctrl/Shift on A S D F and J K L ;. They all
    // share one term and decision rule; only Shift skips the typing guard.
    const uint16_t *base = keymaps[NIX_BASE][0];
    for (int i = 0; i < 42; ++i) {
        bool home_row_mod = (i >= 13 && i <= 16) || (i >= 19 && i <= 22);
        bool shift = i == SHIFT_F || i == SHIFT_J;
        assert(get_permissive_hold(base[i], &record) == home_row_mod);
        assert(get_tapping_term(base[i], &record) == (home_row_mod ? NIX_HOME_ROW_MOD_TERM : TAPPING_TERM));
        assert(get_flow_tap_term(base[i], &record, KC_B) == (home_row_mod && !shift ? FLOW_TAP_TERM : 0));
        // Only home-row mods defer to the handedness check.
        assert(get_chordal_hold(base[i], &record, KC_B, &record) == !home_row_mod);
    }
    assert(base[SHIFT_F] == LSFT_T(KC_F) && base[SHIFT_J] == LSFT_T(KC_J));
    assert(base[THUMB_L0] == LT(NIX_MEDIA, KC_ESC));
    assert(base[THUMB_L0 + 2] == LT(NIX_MOUSE, KC_TAB));

    // Every key, thumbs included, belongs to its hand.
    for (int i = 0; i < 42; ++i) {
        char expected_hand = i >= THUMB_L0 ? (i < 39 ? 'L' : 'R') : (i % 12 < 6 ? 'L' : 'R');
        assert(chordal_hold_layout[0][i] == expected_hand);
    }
    excluded_flow_key = LGUI_T(KC_A);
    assert(get_flow_tap_term(LGUI_T(KC_A), &record, KC_B) == 0);
    excluded_flow_key = KC_B;
    assert(get_flow_tap_term(LGUI_T(KC_A), &record, KC_B) == 0);
    excluded_flow_key = KC_NO;
    flow_allowed = false;
    assert(get_flow_tap_term(LGUI_T(KC_A), &record, KC_B) == 0);
}
'''
        with tempfile.TemporaryDirectory(prefix="nix-tap-hold-") as temporary:
            directory = Path(temporary)
            path = directory / "test.c"
            executable = directory / "test"
            path.write_text(source)
            command = ["cc", "-std=c11", "-Wall", "-Wextra", "-Werror"]
            for include in [HERE, ROOT / "quantum", ROOT / "quantum/keymap_extras", ROOT / "quantum/sequencer"]:
                command.extend(["-I", str(include)])
            command.extend([str(path), "-o", str(executable)])
            compiled = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(compiled.returncode, 0, compiled.stderr)
            subprocess.run([str(executable)], check=True)


if __name__ == "__main__":
    unittest.main()
