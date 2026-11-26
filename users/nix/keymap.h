// Adapted from Miryoku, Copyright 2022 Manna Harbour
// https://github.com/manna-harbour/miryoku
// SPDX-License-Identifier: GPL-2.0-or-later

#pragma once

enum nix_layers {
    NIX_BASE,
    NIX_NAV,
    NIX_MOUSE,
    NIX_MEDIA,
    NIX_NUM,
    NIX_SYM,
    NIX_FUN,
};

// All mod-taps are home-row mods; the thumbs are layer-taps.
static bool nix_is_home_row_mod(uint16_t keycode) {
    return IS_QK_MOD_TAP(keycode);
}

uint16_t get_tapping_term(uint16_t keycode, keyrecord_t *record) {
    (void)record;
    return nix_is_home_row_mod(keycode) ? NIX_HOME_ROW_MOD_TERM : TAPPING_TERM;
}

bool get_permissive_hold(uint16_t keycode, keyrecord_t *record) {
    (void)record;
    return nix_is_home_row_mod(keycode);
}

// Thumb keys may hold with either hand. Home-row mods use the strict
// opposite-hands rule, including against same-hand thumbs, so a slow "a" +
// Space stays text instead of becoming GUI+Space.
bool get_chordal_hold(uint16_t tap_hold_keycode, keyrecord_t *tap_hold_record, uint16_t other_keycode, keyrecord_t *other_record) {
    (void)other_keycode;
    if (!nix_is_home_row_mod(tap_hold_keycode)) {
        return true;
    }
    return get_chordal_hold_default(tap_hold_record, other_record);
}

uint16_t get_quick_tap_term(uint16_t keycode, keyrecord_t *record) {
    (void)record;
    if (keycode == LT(NIX_NUM, KC_BSPC)) {
        return TAPPING_TERM;
    }
    return QUICK_TAP_TERM;
}

// Shift is exempt: capitals follow Space or a letter (camelCase), exactly
// where the typing guard would turn them back into letters.
uint16_t get_flow_tap_term(uint16_t keycode, keyrecord_t *record, uint16_t prev_keycode) {
    (void)record;
    bool shift = QK_MOD_TAP_GET_MODS(keycode) == MOD_LSFT;
    if (nix_is_home_row_mod(keycode) && !shift && is_flow_tap_key(keycode) && is_flow_tap_key(prev_keycode)) {
        return FLOW_TAP_TERM;
    }
    return 0;
}

enum nix_tap_dances {
    NIX_BOOT,
};

// Miryoku's double-tap guard prevents an accidental thumb chord from resetting.
static void nix_bootloader(tap_dance_state_t *state, void *user_data) {
    (void)user_data;
    if (state->count == 2) {
        reset_keyboard();
    }
}

tap_dance_action_t tap_dance_actions[] = {
    [NIX_BOOT] = ACTION_TAP_DANCE_FN(nix_bootloader),
};

// Miryoku's default CUA clipboard bindings, suitable for Linux and terminals.
#define NIX_REDO  KC_AGIN
#define NIX_PASTE S(KC_INS)
#define NIX_COPY  C(KC_INS)
#define NIX_CUT   S(KC_DEL)
#define NIX_UNDO  KC_UNDO

// The Linux XKB option swe:letters maps F22-F24 to å/ä/ö in either host layout.
#define NIX_ARNG KC_F22
#define NIX_ADIA KC_F23
#define NIX_ODIA KC_F24

// The Piantor has no RGB Matrix. Leave these Media slots unused on that board.
#ifdef RGB_MATRIX_ENABLE
#    define NIX_RGB_TOGGLE RM_TOGG
#    define NIX_RGB_MODE   RM_NEXT
#    define NIX_RGB_HUE    RM_HUEU
#    define NIX_RGB_SAT    RM_SATU
#    define NIX_RGB_VALUE  RM_VALU
#else
#    define NIX_RGB_TOGGLE KC_NO
#    define NIX_RGB_MODE   KC_NO
#    define NIX_RGB_HUE    KC_NO
#    define NIX_RGB_SAT    KC_NO
#    define NIX_RGB_VALUE  KC_NO
#endif

// Base follows the host layout. Symbols uses the Linux mappings above so the
// Swedish letters remain available without leaving the US host layout.
const uint16_t PROGMEM keymaps[][MATRIX_ROWS][MATRIX_COLS] = {
    [NIX_BASE] = LAYOUT_shared(
        KC_TAB,  KC_Q,         KC_W,         KC_E,         KC_R,    KC_T,       KC_Y,    KC_U,    KC_I,         KC_O,         KC_P,            KC_LBRC,
        KC_LCTL, LGUI_T(KC_A), LALT_T(KC_S), LCTL_T(KC_D), LSFT_T(KC_F), KC_G,       KC_H,    LSFT_T(KC_J), LCTL_T(KC_K), LALT_T(KC_L), LGUI_T(KC_SCLN), KC_QUOT,
        KC_LGUI, KC_Z,         KC_X,         KC_C,         KC_V,    KC_B,       KC_N,    KC_M,    KC_COMM,      KC_DOT,       KC_SLSH,         KC_RALT,
                     LT(NIX_MEDIA, KC_ESC), LT(NIX_NAV, KC_SPC), LT(NIX_MOUSE, KC_TAB),       LT(NIX_SYM, KC_ENT), LT(NIX_NUM, KC_BSPC), LT(NIX_FUN, KC_DEL)
    ),
    [NIX_NAV] = LAYOUT_shared(
        _______, TD(NIX_BOOT), KC_NO,   KC_NO,   KC_NO,   KC_NO,       NIX_REDO, NIX_PASTE, NIX_COPY, NIX_CUT,  NIX_UNDO, _______,
        _______, KC_LGUI,      KC_LALT, KC_LCTL, KC_LSFT, KC_NO,       KC_LEFT,  KC_DOWN,   KC_UP,    KC_RGHT,  CW_TOGG,  _______,
        _______, KC_NO,        KC_ALGR, KC_NO,   KC_NO,   KC_NO,       KC_INS,   KC_HOME,   KC_PGDN,  KC_PGUP,  KC_END,   _______,
                                             KC_NO, KC_NO, KC_NO,       KC_ENT, KC_BSPC, KC_DEL
    ),
    [NIX_MOUSE] = LAYOUT_shared(
        _______, TD(NIX_BOOT), KC_NO,   KC_NO,   KC_NO,   KC_NO,       NIX_REDO, NIX_PASTE, NIX_COPY, NIX_CUT, NIX_UNDO, _______,
        _______, KC_LGUI,      KC_LALT, KC_LCTL, KC_LSFT, KC_NO,       MS_LEFT,  MS_DOWN,   MS_UP,   MS_RGHT, KC_NO,    _______,
        _______, KC_NO,        KC_ALGR, KC_NO,   KC_NO,   KC_NO,       MS_WHLL,  MS_WHLD,   MS_WHLU, MS_WHLR, KC_NO,    _______,
                                             KC_NO, KC_NO, KC_NO,       MS_BTN2, MS_BTN1, MS_BTN3
    ),
    [NIX_MEDIA] = LAYOUT_shared(
        _______, TD(NIX_BOOT), KC_NO,   KC_NO,   KC_NO,   KC_NO,       NIX_RGB_TOGGLE, NIX_RGB_MODE, NIX_RGB_HUE, NIX_RGB_SAT, NIX_RGB_VALUE, _______,
        _______, KC_LGUI,      KC_LALT, KC_LCTL, KC_LSFT, KC_NO,       KC_NO,          KC_MPRV,      KC_VOLD,     KC_VOLU,     KC_MNXT,       _______,
        _______, KC_NO,        KC_ALGR, KC_NO,   KC_NO,   KC_NO,       KC_NO,          KC_NO,        KC_NO,       KC_NO,       KC_NO,         _______,
                                             KC_NO, KC_NO, KC_NO,       KC_MSTP, KC_MPLY, KC_MUTE
    ),
    // Digits follow number-row order so Super+digit is predictable; the
    // holding hand's pinkie provides Super, the left inner thumb Shift.
    [NIX_NUM] = LAYOUT_shared(
        _______, KC_GRV, KC_LBRC, KC_RBRC, KC_BSLS, KC_EQL,       KC_NO, KC_NO,   KC_NO,   KC_NO,   TD(NIX_BOOT), _______,
        _______, KC_1,   KC_2,    KC_3,    KC_4,    KC_5,         KC_NO, KC_LSFT, KC_LCTL, KC_LALT, KC_LGUI,      _______,
        _______, KC_6,   KC_7,    KC_8,    KC_9,    KC_0,         KC_NO, KC_NO,   KC_NO,   KC_ALGR, KC_NO,        _______,
                                  KC_DOT, KC_MINS, KC_LSFT,       KC_NO, KC_NO, KC_NO
    ),
    [NIX_SYM] = LAYOUT_shared(
        KC_TILD, KC_LCBR, KC_AMPR, KC_ASTR, KC_TILD, KC_RCBR,       NIX_ARNG, KC_NO,   KC_NO,   KC_NO,   TD(NIX_BOOT), _______,
        KC_PIPE, KC_LBRC, KC_DLR,  KC_PERC, KC_CIRC, KC_RBRC,       NIX_ADIA, KC_LSFT, KC_LCTL, KC_LALT, KC_LGUI,      _______,
        KC_COLN, KC_LPRN, KC_EXLM, KC_AT,   KC_HASH, KC_RPRN,       NIX_ODIA, KC_NO,   KC_NO,   KC_ALGR, KC_NO,        _______,
                                   KC_PLUS, KC_MINS, KC_UNDS,       KC_NO, KC_NO, KC_NO
    ),
    [NIX_FUN] = LAYOUT_shared(
        _______, KC_F12, KC_F7, KC_F8, KC_F9, KC_PSCR,       KC_NO, KC_NO,   KC_NO,   KC_NO,   TD(NIX_BOOT), _______,
        _______, KC_F11, KC_F4, KC_F5, KC_F6, KC_SCRL,       KC_NO, KC_LSFT, KC_LCTL, KC_LALT, KC_LGUI,      _______,
        _______, KC_F10, KC_F1, KC_F2, KC_F3, KC_PAUS,       KC_NO, KC_NO,   KC_NO,   KC_ALGR, KC_NO,        _______,
                              KC_APP, KC_SPC, KC_TAB,       KC_NO, KC_NO, KC_NO
    ),
};

// Chordal Hold handedness, used by get_chordal_hold() for home-row mods only.
// Unused Moonlander switches are never pressed.
const char chordal_hold_layout[MATRIX_ROWS][MATRIX_COLS] PROGMEM = LAYOUT_shared(
    'L', 'L', 'L', 'L', 'L', 'L',       'R', 'R', 'R', 'R', 'R', 'R',
    'L', 'L', 'L', 'L', 'L', 'L',       'R', 'R', 'R', 'R', 'R', 'R',
    'L', 'L', 'L', 'L', 'L', 'L',       'R', 'R', 'R', 'R', 'R', 'R',
                   'L', 'L', 'L',       'R', 'R', 'R'
);
