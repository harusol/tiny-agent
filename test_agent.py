import unittest
from unittest.mock import patch

from agent import confirm, parse_action


class ParseActionTests(unittest.TestCase):
    def test_plain_json(self):
        reply = '{"tool": "read_file", "path": "main.py"}'
        self.assertEqual(parse_action(reply), {"tool": "read_file", "path": "main.py"})

    def test_json_in_markdown(self):
        reply = 'Next step:\n```json\n{"tool": "done", "message": "ok"}\n```'
        self.assertEqual(parse_action(reply), {"tool": "done", "message": "ok"})

    def test_invalid_reply(self):
        for reply in ("no action", '{"tool": }'):
            with self.subTest(reply=reply):
                self.assertIsNone(parse_action(reply))


@patch.dict("os.environ", {"YOLO": "0"})
class ConfirmTests(unittest.TestCase):
    def test_enter_declines_by_default(self):
        with patch("builtins.input", return_value=""):
            self.assertFalse(confirm({"tool": "write_file"}))

    def test_accepts_y_ignoring_case_and_spaces(self):
        with patch("builtins.input", return_value=" Y "):
            self.assertTrue(confirm({"tool": "write_file"}))


if __name__ == "__main__":
    unittest.main()
