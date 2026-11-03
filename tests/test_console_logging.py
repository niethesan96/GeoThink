import io
import unittest
from unittest.mock import patch

from console_logging import configure_console_logging


class ConsoleLoggingTests(unittest.TestCase):
    def test_legacy_windows_streams_do_not_abort_on_unicode(self):
        buffers = [io.BytesIO(), io.BytesIO()]
        streams = [io.TextIOWrapper(buffer, encoding="cp1252", errors="strict")
                   for buffer in buffers]
        with patch("sys.stdout", streams[0]), patch("sys.stderr", streams[1]):
            configure_console_logging()
            for stream in streams:
                print("[Validator] \u2713 valid \u2192 Mysuru", file=stream, flush=True)
        for buffer, stream in zip(buffers, streams):
            self.assertEqual(stream.encoding, "cp1252")
            self.assertIn(b"[Validator] \\u2713 valid \\u2192 Mysuru", buffer.getvalue())

    def test_utf8_keeps_symbols_and_capture_streams_remain_supported(self):
        buffer = io.BytesIO()
        stream = io.TextIOWrapper(buffer, encoding="utf-8")
        capture = io.StringIO()
        with patch("sys.stdout", stream), patch("sys.stderr", capture):
            configure_console_logging()
            print("\u2713 Mysuru", flush=True)
        self.assertEqual(buffer.getvalue().decode("utf-8").splitlines(), ["\u2713 Mysuru"])
