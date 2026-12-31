import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from agent import confirm, parse_action, render, run_tool


class RenderTests(unittest.TestCase):
    def test_empty_history(self):
        self.assertEqual(render([]), "")

    def test_preserves_roles_order_and_multiline_output(self):
        history = [
            {"role": "user", "content": "读取笔记"},
            {"role": "assistant", "content": '{"tool": "read_file", "path": "notes.txt"}'},
            {"role": "tool", "content": "第一行\n第二行"},
        ]
        expected = (
            "[user]\n读取笔记\n\n"
            '[assistant]\n{"tool": "read_file", "path": "notes.txt"}\n\n'
            "[tool]\n第一行\n第二行"
        )
        self.assertEqual(render(history), expected)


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


class FileToolTests(unittest.TestCase):
    def test_write_and_read_utf8_in_new_directory(self):
        with TemporaryDirectory() as root:
            path = str(Path(root) / "notes" / "example.txt")
            content = "第一行\n第二行\n"
            run_tool({"tool": "write_file", "path": path, "content": content})
            self.assertEqual(run_tool({"tool": "read_file", "path": path}), content)

    def test_missing_file_returns_error_message(self):
        with TemporaryDirectory() as root:
            path = str(Path(root) / "missing.txt")
            result = run_tool({"tool": "read_file", "path": path})
            self.assertIn("FileNotFoundError", result)


if __name__ == "__main__":
    unittest.main()
