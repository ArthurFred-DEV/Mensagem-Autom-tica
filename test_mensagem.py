import contextlib
from datetime import datetime
import io
import unittest
from unittest.mock import Mock, patch

import mensagem


class MessageCLITest(unittest.TestCase):
    def setUp(self):
        self.preview = ["--phone", "+12025550123", "--message", "Olá!", "--at", "14:30"]
        self.stdout = io.StringIO()
        self.stderr = io.StringIO()
        self.enterContext(contextlib.redirect_stdout(self.stdout))
        self.enterContext(contextlib.redirect_stderr(self.stderr))
        self.now = self.enterContext(patch.object(mensagem, "datetime"))
        self.now.now.return_value = datetime(2026, 1, 1, 14, 0)
        self.loader = self.enterContext(patch.object(mensagem, "load_sender"))

    def assert_bad_args(self, command, expected):
        with self.assertRaises(SystemExit) as result:
            mensagem.main(command)
        self.assertEqual(result.exception.code, 2)
        self.assertIn(expected, self.stderr.getvalue())
        self.loader.assert_not_called()

    def test_preview_is_offline_and_masks_phone(self):
        self.assertEqual(mensagem.main(self.preview), 0)
        self.assertIn("DRY RUN", self.stdout.getvalue())
        self.assertIn("0123", self.stdout.getvalue())
        self.assertIn("Olá!", self.stdout.getvalue())
        self.assertNotIn("+12025550123", self.stdout.getvalue())
        self.loader.assert_not_called()

    def test_invalid_inputs_are_rejected(self):
        for index, value, error in (
            (1, "12025550123", "country code"),
            (1, "+１2025550123", "country code"),
            (3, "  ", "message cannot be empty"),
            (5, "25:00", "24-hour time"),
            (5, "4:3", "24-hour time"),
        ):
            with self.subTest(value=value):
                command = self.preview.copy()
                command[index] = value
                self.assert_bad_args(command, error)

    def test_past_or_too_close_time_does_not_roll_to_tomorrow(self):
        self.assert_bad_args(self.preview[:-1] + ["13:30", "--send"], "30 seconds")
        self.now.now.return_value = datetime(2026, 1, 1, 14, 29, 45)
        self.assert_bad_args(self.preview + ["--send"], "30 seconds")

    def test_send_requires_confirmation(self):
        with patch("builtins.input", return_value="no"):
            self.assertEqual(mensagem.main(self.preview + ["--send"]), 1)
        self.loader.assert_not_called()

    def test_send_has_one_recipient_and_does_not_claim_delivery(self):
        sender = Mock()
        self.loader.return_value = sender
        with patch("builtins.input", side_effect=["+12025550123", "Olá!", "SEND"]):
            self.assertEqual(mensagem.main(["--at", "14:30", "--send"]), 0)
        sender.assert_called_once_with("+12025550123", "Olá!", 14, 30, wait_time=15)
        self.assertIn("verify delivery", self.stdout.getvalue())

    def test_time_is_rechecked_after_confirmation(self):
        self.now.now.side_effect = [
            datetime(2026, 1, 1, 14, 0),
            datetime(2026, 1, 1, 14, 29, 45),
        ]
        with patch("builtins.input", return_value="SEND"):
            self.assert_bad_args(self.preview + ["--send"], "30 seconds")

    def test_missing_dependency_is_reported(self):
        self.loader.side_effect = ModuleNotFoundError("pywhatkit")
        with patch("builtins.input", return_value="SEND"):
            self.assertEqual(mensagem.main(self.preview + ["--send"]), 1)
        self.assertIn("requirements.txt", self.stderr.getvalue())

    def test_sender_error_does_not_disclose_details(self):
        self.loader.return_value = Mock(side_effect=RuntimeError("private details"))
        with patch("builtins.input", return_value="SEND"):
            self.assertEqual(mensagem.main(self.preview + ["--send"]), 1)
        self.assertIn("Check WhatsApp Web before retrying", self.stderr.getvalue())
        self.assertNotIn("private details", self.stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
