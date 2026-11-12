// SPDX-License-Identifier: GPL-2.0-or-later

#pragma once

// Set to 1 only after replacing the KC_NO entries below with your mapping.
#define MOONLANDER_MAPPING_READY 1

#if !MOONLANDER_MAPPING_READY
#    error "Map your remaining Moonlander switches in layout.h, then set MOONLANDER_MAPPING_READY to 1."
#endif

// Arguments are Piantor positions, viewed from above. Columns run left to right
// on BOTH hands. LT0..LT2 and RT0..RT2 are the thumbs, also left to right.
//
// Replace each kept Moonlander switch's KC_NO with one argument, such as L00.
// Use every argument exactly once. Removed switches must stay KC_NO.
// The output follows the stock Moonlander LAYOUT order: number row, three main
// rows, bottom row including the two large thumb keys, then six small thumbs.
// See users/niclas/readme.md for the physical-position reference.
#define LAYOUT_shared( \
    L00, L01, L02, L03, L04, L05,       R00, R01, R02, R03, R04, R05, \
    L10, L11, L12, L13, L14, L15,       R10, R11, R12, R13, R14, R15, \
    L20, L21, L22, L23, L24, L25,       R20, R21, R22, R23, R24, R25, \
                   LT0, LT1, LT2,       RT0, RT1, RT2 \
) LAYOUT( \
    KC_NO, KC_NO, KC_NO, KC_NO, KC_NO, KC_NO, KC_NO,       KC_NO, KC_NO, KC_NO, KC_NO, KC_NO, KC_NO, KC_NO, \
    L00,   L01,   L02,   L03,   L04,   L05,   KC_NO,       KC_NO, R00,   R01,   R02,   R03,   R04,   R05,  \
    L10,   L11,   L12,   L13,   L14,   L15,   KC_NO,       KC_NO, R10,   R11,   R12,   R13,   R14,   R15,    \
    L20,   L21,   L22,   L23,   L24,   L25,                       R20,   R21,   R22,   R23,   R24,   R25, \
    KC_NO, KC_NO, KC_NO, KC_NO, LT0,          KC_NO,       KC_NO,        RT2,   KC_NO, KC_NO, KC_NO, KC_NO, \
                                LT1,   LT2,   KC_NO,       KC_NO,  RT0,   RT1  \
)
