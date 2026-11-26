// Adapted from Miryoku, Copyright 2019 Manna Harbour
// SPDX-License-Identifier: GPL-2.0-or-later

#pragma once

// Thumb keys use this term. Home-row mods get a longer one in keymap.h so slow,
// overlapping rolls have more room before a letter turns into a modifier.
#define TAPPING_TERM 200
#define TAPPING_TERM_PER_KEY
#define NIX_HOME_ROW_MOD_TERM 250

// Quick Tap repeat stays disabled except for the Backspace override.
#define QUICK_TAP_TERM 0
#define QUICK_TAP_TERM_PER_KEY

// Same-hand chords with a home-row mod settle as taps. keymap.h exempts the
// thumb keys, so layers work with either hand.
#define CHORDAL_HOLD

// Home-row mods only: a cross-hand key pressed and released inside the hold
// makes it a modifier without waiting out the tapping term.
#define PERMISSIVE_HOLD_PER_KEY

// The per-key hook limits this typing guard to home-row Ctrl, Alt and GUI.
#define FLOW_TAP_TERM 150

// Letters have no Auto Shift; numbers and symbols do.
#define NO_AUTO_SHIFT_ALPHA
#define AUTO_SHIFT_TIMEOUT 240
#define AUTO_SHIFT_NO_SETUP

#undef MOUSEKEY_DELAY
#define MOUSEKEY_DELAY 0
#undef MOUSEKEY_INTERVAL
#define MOUSEKEY_INTERVAL 16
#undef MOUSEKEY_WHEEL_DELAY
#define MOUSEKEY_WHEEL_DELAY 0
#undef MOUSEKEY_MAX_SPEED
#define MOUSEKEY_MAX_SPEED 6
#undef MOUSEKEY_TIME_TO_MAX
#define MOUSEKEY_TIME_TO_MAX 64
