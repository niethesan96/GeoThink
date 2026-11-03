"""Keep diagnostic output from aborting work on legacy Windows consoles."""
import sys


def configure_console_logging():
    # Preserve the terminal's encoding. Unsupported symbols are escaped only in
    # console output; callbacks, saved records and the UI retain full Unicode.
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            reconfigure(errors="backslashreplace")
