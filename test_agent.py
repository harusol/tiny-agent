import unittest

from agent import parse_action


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


if __name__ == "__main__":
    unittest.main()
