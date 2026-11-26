import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import generate


class ViewerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = (generate.HERE.parent / "keymap.h").read_text()
        cls.data = generate.build_data(cls.source)

    def test_all_layers_have_42_keys(self):
        self.assertEqual(len(self.data["layers"]), 7)
        self.assertTrue(all(len(layer["keys"]) == 42 for layer in self.data["layers"]))

    def test_tap_hold_and_layer_actions(self):
        base = self.data["layers"][0]["keys"]
        self.assertEqual((base[13]["tap"], base[13]["hold"]), ("A", "GUI"))
        self.assertEqual((base[37]["tap"], base[37]["holdLayer"]), ("Space", "NIX_NAV"))
        self.assertEqual((base[38]["tap"], base[38]["holdLayer"]), ("Tab", "NIX_MOUSE"))
        self.assertEqual((base[16]["tap"], base[16]["hold"]), ("F", "Shift"))

    def test_transparent_and_disabled_are_distinct(self):
        nav = self.data["layers"][1]["keys"]
        self.assertTrue(nav[0]["transparent"])
        self.assertFalse(nav[0]["disabled"])
        self.assertTrue(nav[2]["disabled"])

    def test_symbols_group_brackets_around_the_symbol_pad(self):
        symbols = next(layer["keys"] for layer in self.data["layers"] if layer["id"] == "NIX_SYM")
        self.assertEqual([key["tap"] for key in symbols[:6]], ["~", "{", "&", "*", "~", "}"])
        self.assertEqual([key["tap"] for key in symbols[12:18]], ["|", "[", "$", "%", "^", "]"])
        self.assertEqual([key["tap"] for key in symbols[24:30]], [":", "(", "!", "@", "#", ")"])
        self.assertEqual([key["tap"] for key in symbols[36:39]], ["+", "-", "_"])
        self.assertTrue(all(not symbols[index]["transparent"] for index in (0, 12, 24)))

    def test_number_layer_follows_number_row_order(self):
        numbers = next(layer["keys"] for layer in self.data["layers"] if layer["id"] == "NIX_NUM")
        self.assertEqual([key["tap"] for key in numbers[13:18] + numbers[25:30]], list("1234567890"))
        self.assertEqual([key["tap"] for key in numbers[36:39]], [".", "-", "Shift"])

    def test_base_bracket_replaces_outer_escape(self):
        base = self.data["layers"][0]["keys"]
        self.assertEqual(base[11]["binding"], "KC_LBRC")
        self.assertEqual(base[36]["tap"], "Esc")
        self.assertEqual(base[22]["code"], "LGUI_T(KC_SCLN)")
        self.assertEqual(base[23]["binding"], "KC_QUOT")

    def test_swedish_column_uses_linux_letter_mappings(self):
        symbols = next(layer["keys"] for layer in self.data["layers"] if layer["id"] == "NIX_SYM")
        for index, letter, binding in [(6, "Å", "KC_F22"), (18, "Ä", "KC_F23"), (30, "Ö", "KC_F24")]:
            with self.subTest(letter=letter):
                key = symbols[index]
                self.assertEqual((key["tap"], key["caption"], key["binding"]), (letter, "Linux", binding))
                self.assertIn("swe:letters", key["layoutNote"])
                self.assertIn("Without it", key["layoutNote"])
                self.assertNotIn("note", key)  # Not a Moonlander-only feature.
        self.assertEqual([symbols[index]["tap"] for index in (19, 20, 21, 22)],
                         ["Shift", "Ctrl", "Alt", "GUI"])

    def test_changed_function_key_does_not_keep_a_false_swedish_label(self):
        source = self.source.replace("#define NIX_ARNG KC_F22", "#define NIX_ARNG KC_F21")
        key = next(layer for layer in generate.build_data(source)["layers"] if layer["id"] == "NIX_SYM")["keys"][6]
        self.assertEqual(key["tap"], "F21")
        self.assertNotIn("caption", key)

    def test_conditional_rgb_keys(self):
        media = next(layer["keys"] for layer in self.data["layers"] if layer["id"] == "NIX_MEDIA")
        self.assertEqual(media[6]["tap"], "RGB on/off")
        self.assertIn("disabled on Piantor", media[6]["note"])

    def test_custom_clipboard_binding_is_resolved(self):
        source = self.source.replace("#define NIX_COPY  C(KC_INS)", "#define NIX_COPY  C(KC_C)")
        copy = generate.build_data(source)["layers"][1]["keys"][8]
        self.assertEqual(copy["tap"], "Copy")
        self.assertEqual(copy["binding"], "C(KC_C)")

    def test_wrong_arity_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "expected 42 keys"):
            generate.build_data(self.source.replace("KC_TAB,  KC_Q,", "KC_Q,", 1))

    def test_unknown_keycode_is_not_guessed(self):
        key = generate.describe("CUSTOM_ACTION", {})
        self.assertEqual(key["tap"], "CUSTOM_ACTION")

    def test_alias_cycle_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Circular"):
            generate.describe("A", {"A": "B", "B": "A"})

    def test_unsupported_conditional_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Unsupported"):
            generate.build_data(self.source.replace("#ifdef RGB_MATRIX_ENABLE", "#if SOMETHING"))

    def test_nested_arguments(self):
        self.assertEqual(generate.split_arguments("LT(NAV, KC_SPC), LCTL(KC_A), KC_B"),
                         ["LT(NAV, KC_SPC)", "LCTL(KC_A)", "KC_B"])

    def test_script_data_cannot_close_its_element(self):
        source = self.source.replace("KC_TAB,  KC_Q,", "</script>, KC_Q,", 1)
        output = generate.render(source, "<script>__KEYMAP_DATA__</script>")
        self.assertEqual(output.count("</script>"), 1)
        self.assertIn("\\u003c/script>", output)

    def test_check_rejects_missing_and_stale_output(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "index.html"
            command = [sys.executable, str(generate.HERE / "generate.py"), "--output", str(output)]
            self.assertNotEqual(subprocess.run([*command, "--check"], capture_output=True).returncode, 0)
            subprocess.run(command, capture_output=True, check=True)
            subprocess.run([*command, "--check"], capture_output=True, check=True)
            output.write_text("stale")
            self.assertNotEqual(subprocess.run([*command, "--check"], capture_output=True).returncode, 0)


if __name__ == "__main__":
    unittest.main()
