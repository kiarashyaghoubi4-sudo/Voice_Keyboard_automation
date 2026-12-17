
import unittest

from ai_parser import ParsedCommand, validate_command


class TestAIParser(unittest.TestCase):

    def test_press_key(self):
        command = ParsedCommand(
            action="press_key",
            key="W",
            text=None,
            keys=None
        )

        result = validate_command(command)

        self.assertEqual(
            result,
            {"action": "press_key", "key": "w"}
        )

    def test_type_text(self):
        command = ParsedCommand(
            action="type_text",
            key=None,
            text="hello",
            keys=None
        )

        result = validate_command(command)

        self.assertEqual(
            result,
            {"action": "type_text", "text": "hello"}
        )

    def test_hotkey(self):
        command = ParsedCommand(
            action="hotkey",
            key=None,
            text=None,
            keys=["ctrl", "c"]
        )

        result = validate_command(command)

        self.assertEqual(
            result["action"],
            "hotkey"
        )

    def test_unknown(self):
        command = ParsedCommand(
            action="unknown",
            key=None,
            text=None,
            keys=None
        )

        self.assertEqual(
            validate_command(command),
            {"action": "unknown"}
        )

    def test_invalid_key(self):
        command = ParsedCommand(
            action="press_key",
            key="invalid_key",
            text=None,
            keys=None
        )

        self.assertEqual(
            validate_command(command),
            {"action": "unknown"}
        )

    def test_invalid_hotkey(self):
        command = ParsedCommand(
            action="hotkey",
            key=None,
            text=None,
            keys=["hello", "world"]
        )

        self.assertEqual(
            validate_command(command),
            {"action": "unknown"}
        )

    def test_empty_text(self):
        command = ParsedCommand(
            action="type_text",
            key=None,
            text="",
            keys=None
        )

        self.assertEqual(
            validate_command(command),
            {"action": "unknown"}
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)