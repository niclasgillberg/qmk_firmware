#!/usr/bin/env python3
"""Generate the offline viewer from the 42-key LAYOUT_shared definitions."""

import argparse
import json
import re
from pathlib import Path


HERE = Path(__file__).resolve().parent
LAYER_NAMES = {"BASE": "Base", "NAV": "Navigation", "MOUSE": "Mouse", "MEDIA": "Media",
               "NUM": "Numbers", "SYM": "Symbols", "FUN": "Function"}
LABELS = {
    "KC_NO": "Off", "KC_SPC": "Space", "KC_TAB": "Tab", "KC_ESC": "Esc",
    "KC_ENT": "Enter", "KC_ENTER": "Enter", "KC_BSPC": "Bksp", "KC_DEL": "Delete",
    "KC_DELETE": "Delete", "KC_LCTL": "Ctrl", "KC_RCTL": "Ctrl", "KC_LSFT": "Shift",
    "KC_RSFT": "Shift", "KC_LALT": "Alt", "KC_RALT": "AltGr", "KC_ALGR": "AltGr",
    "KC_LGUI": "GUI", "KC_RGUI": "GUI", "KC_QUOT": "'", "KC_SCLN": ";",
    "KC_COMM": ",", "KC_DOT": ".", "KC_SLSH": "/", "KC_LBRC": "[", "KC_RBRC": "]",
    "KC_EQL": "=", "KC_GRV": "`", "KC_BSLS": "\\", "KC_MINS": "-", "KC_LCBR": "{",
    "KC_RCBR": "}", "KC_AMPR": "&", "KC_ASTR": "*", "KC_LPRN": "(", "KC_RPRN": ")",
    "KC_COLN": ":", "KC_DLR": "$", "KC_PERC": "%", "KC_CIRC": "^", "KC_PLUS": "+",
    "KC_TILD": "~", "KC_EXLM": "!", "KC_AT": "@", "KC_HASH": "#", "KC_PIPE": "|",
    "KC_UNDS": "_", "KC_INS": "Insert", "KC_LEFT": "Left", "KC_DOWN": "Down",
    "KC_UP": "Up", "KC_RGHT": "Right", "KC_HOME": "Home", "KC_END": "End",
    "KC_PGDN": "PgDn", "KC_PGUP": "PgUp", "CW_TOGG": "Caps Word", "KC_CAPS": "Caps Lock",
    "KC_AGIN": "Redo", "KC_UNDO": "Undo", "KC_MPRV": "Prev", "KC_MNXT": "Next",
    "KC_VOLD": "Vol -", "KC_VOLU": "Vol +", "KC_MSTP": "Stop", "KC_MPLY": "Play",
    "KC_MUTE": "Mute", "KC_PSCR": "Print", "KC_SCRL": "Scroll Lock", "KC_PAUS": "Pause",
    "KC_APP": "Menu", "QK_BOOT": "Boot", "MS_LEFT": "Mouse left", "MS_DOWN": "Mouse down",
    "MS_UP": "Mouse up", "MS_RGHT": "Mouse right", "MS_WHLL": "Scroll left",
    "MS_WHLD": "Scroll down", "MS_WHLU": "Scroll up", "MS_WHLR": "Scroll right",
    "MS_BTN1": "Click", "MS_BTN2": "Right click", "MS_BTN3": "Middle click",
    "RM_TOGG": "RGB on/off", "RM_NEXT": "RGB mode", "RM_HUEU": "Hue +",
    "RM_SATU": "Sat +", "RM_VALU": "Light +",
}
MOD_TAPS = {"LGUI_T": "GUI", "RGUI_T": "GUI", "LALT_T": "Alt", "RALT_T": "AltGr",
            "ALGR_T": "AltGr", "LCTL_T": "Ctrl", "RCTL_T": "Ctrl", "LSFT_T": "Shift", "RSFT_T": "Shift"}
MODIFIERS = {"C": "Ctrl", "LCTL": "Ctrl", "RCTL": "Ctrl", "S": "Shift", "LSFT": "Shift",
             "RSFT": "Shift", "A": "Alt", "LALT": "Alt", "RALT": "AltGr", "G": "GUI", "LGUI": "GUI"}
CLIPBOARD = {"NIX_COPY": "Copy", "NIX_PASTE": "Paste", "NIX_CUT": "Cut",
             "NIX_UNDO": "Undo", "NIX_REDO": "Redo"}
TRANSPARENT = {"_______", "KC_TRNS", "KC_TRANSPARENT"}
# The configured Linux XKB option, not QMK itself, gives these keys their letters.
LINUX_SWEDISH_KEYS = {"KC_F22": "Å", "KC_F23": "Ä", "KC_F24": "Ö"}


def layer_name(name):
    short = name.removeprefix("NIX_")
    return LAYER_NAMES.get(short, short.replace("_", " ").title())


def split_arguments(text):
    """Split macro arguments without splitting commas inside LT(), MT(), etc."""
    depth = 0
    start = 0
    result = []
    for index, char in enumerate(text):
        depth += (char == "(") - (char == ")")
        if depth < 0:
            raise ValueError("Unbalanced parentheses in keymap")
        if char == "," and depth == 0:
            result.append(text[start:index].strip())
            start = index + 1
    if depth:
        raise ValueError("Unbalanced parentheses in keymap")
    result.append(text[start:].strip())
    return result


def collect_defines(source, rgb):
    """Read object aliases and the current RGB_MATRIX_ENABLE conditional."""
    defines = {}
    stack = []
    active = True
    for line in source.replace("\\\n", "").splitlines():
        directive = re.match(r"\s*#\s*(\w+)\s*(.*)", line)
        if not directive:
            continue
        name, value = directive.groups()
        value = value.strip()
        if name in {"ifdef", "ifndef"}:
            if value != "RGB_MATRIX_ENABLE":
                raise ValueError(f"Unsupported conditional #{name} {value}; update the viewer generator")
            condition = rgb if name == "ifdef" else not rgb
            stack.append((active, condition))
            active = active and condition
        elif name == "else" and stack:
            parent, condition = stack[-1]
            active = parent and not condition
        elif name == "endif" and stack:
            active = stack.pop()[0]
        elif name in {"if", "elif", "else", "endif"}:
            raise ValueError(f"Unsupported or unmatched #{name}; update the viewer generator")
        elif name == "define" and active:
            match = re.match(r"(\w+)\s+(.+)", value)
            if match:
                defines[match[1]] = match[2].strip()
    if stack:
        raise ValueError("Unclosed preprocessor conditional")
    return defines


def describe(expression, defines, seen=()):
    code = expression.strip()
    if code in seen:
        raise ValueError(f"Circular keycode alias: {code}")
    if code in defines:
        key = describe(defines[code], defines, (*seen, code))
        return {**key, "tap": CLIPBOARD.get(code, key["tap"]), "code": code}
    key = {"tap": LABELS.get(code, code), "hold": "", "code": code, "binding": code,
           "disabled": code == "KC_NO", "transparent": code in TRANSPARENT}
    if re.fullmatch(r"KC_([A-Z]|[0-9]|F[1-9][0-9]?)", code):
        key["tap"] = code[3:]
    if code in LINUX_SWEDISH_KEYS:
        letter = LINUX_SWEDISH_KEYS[code]
        return {**key, "tap": letter, "caption": "Linux",
                "layoutNote": f"Types {letter.lower()} in US or Swedish layout; Shift types {letter}. "
                              "Requires the Linux XKB option swe:letters. Without it, Linux may treat this as a function or system-control key."}
    call = re.fullmatch(r"(\w+)\((.*)\)", code)
    if not call:
        return key
    function, body = call.groups()
    arguments = split_arguments(body)
    if function == "LT" and len(arguments) == 2:
        tap = describe(arguments[1], defines, seen)
        return {**key, "tap": tap["tap"], "hold": layer_name(arguments[0]), "holdLayer": arguments[0]}
    if function in MOD_TAPS and len(arguments) == 1:
        return {**key, "tap": describe(arguments[0], defines, seen)["tap"], "hold": MOD_TAPS[function]}
    if function in MODIFIERS and len(arguments) == 1:
        return {**key, "tap": f'{MODIFIERS[function]} + {describe(arguments[0], defines, seen)["tap"]}'}
    if function == "TD" and arguments == ["NIX_BOOT"]:
        return {**key, "tap": "Boot", "hold": "2 taps"}
    return key


def build_data(source):
    source = re.sub(r"/\*.*?\*/|//[^\n]*", "", source, flags=re.DOTALL)
    defines = {board: collect_defines(source, rgb) for board, rgb in [("piantor", False), ("moonlander", True)]}
    layers = []
    for match in re.finditer(r"\[(\w+)\]\s*=\s*LAYOUT_shared\s*\(", source):
        start = match.end()
        depth = 1
        end = start
        while end < len(source) and depth:
            depth += (source[end] == "(") - (source[end] == ")")
            end += 1
        if depth:
            raise ValueError(f"Unclosed LAYOUT_shared for {match[1]}")
        arguments = split_arguments(source[start:end - 1])
        if len(arguments) != 42 or any(not value for value in arguments):
            raise ValueError(f"{match[1]}: expected 42 keys, found {len(arguments)}")
        if any(layer["id"] == match[1] for layer in layers):
            raise ValueError(f"Duplicate layer {match[1]}")
        keys = []
        for expression in arguments:
            piantor = describe(expression, defines["piantor"])
            moonlander = describe(expression, defines["moonlander"])
            if piantor != moonlander:
                if not piantor["disabled"] or moonlander["disabled"]:
                    raise ValueError(f"Unsupported board-specific action: {expression}")
                moonlander["note"] = "Moonlander only; disabled on Piantor."
            keys.append(moonlander)
        layers.append({"id": match[1], "name": layer_name(match[1]), "keys": keys})
    if not layers or layers[0]["id"] != "NIX_BASE":
        raise ValueError("Expected NIX_BASE as the first LAYOUT_shared layer")
    ids = {layer["id"] for layer in layers}
    for layer in layers:
        for key in layer["keys"]:
            if key.get("holdLayer") and key["holdLayer"] not in ids:
                raise ValueError(f'Unknown held layer {key["holdLayer"]}')
    return {"layers": layers}


def render(source, template):
    data = json.dumps(build_data(source), ensure_ascii=True, separators=(",", ":")).replace("<", "\\u003c")
    if template.count("__KEYMAP_DATA__") != 1:
        raise ValueError("Viewer template must contain exactly one data placeholder")
    return template.replace("__KEYMAP_DATA__", data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=HERE.parent / "keymap.h")
    parser.add_argument("--output", type=Path, default=HERE / "index.html")
    parser.add_argument("--check", action="store_true", help="Fail if the generated page is missing or stale")
    args = parser.parse_args()
    try:
        result = render(args.source.read_text(), (HERE / "template.html").read_text())
        if args.check:
            if not args.output.exists() or args.output.read_text() != result:
                parser.exit(1, "Viewer is stale. Run python3 users/nix/viewer/generate.py\n")
            print("Viewer matches keymap.h")
        else:
            args.output.write_text(result)
            print(f"Generated {args.output}")
    except (OSError, ValueError) as error:
        parser.exit(1, f"Cannot generate viewer: {error}\n")


if __name__ == "__main__":
    main()
