# -*- coding: utf-8 -*-
"""
WeeChat plugin to copy previous messages to clipboard.

Usage: /copy [n]
  Copies the last n messages (default 1) from the current buffer
  to the system clipboard, verbatim, without sender nicknames.
"""

import subprocess
import sys

try:
    import weechat
except ImportError:
    print('This script has to run under WeeChat (https://weechat.org/).')
    sys.exit(1)

SCRIPT_NAME = "copy"
SCRIPT_AUTHOR = "bob"
SCRIPT_VERSION = "0.1"
SCRIPT_LICENSE = "MIT"
SCRIPT_DESC = "Copy previous messages to clipboard without nicknames"


def copy_cb(data, buffer, args):
    """Callback for /copy command."""
    try:
        n = int(args.strip()) if args.strip() else 1
    except ValueError:
        weechat.prnt(buffer, f"{SCRIPT_NAME}: invalid argument '{args}', expected a number")
        return weechat.WEECHAT_RC_OK

    if n < 1:
        weechat.buffer(buffer, f"{SCRIPT_NAME}: n must be >= 1")
        return weechat.WEECHAT_RC_OK

    # Collect the last n lines from the buffer.
    # weechat.hdata_get_lines gives us access to the buffer's lines.
    own_lines = weechat.hdata_pointer(weechat.hdata_get("buffer"), buffer, "own_lines")
    if not own_lines:
        weechat.prnt(buffer, f"{SCRIPT_NAME}: no lines in buffer")
        return weechat.WEECHAT_RC_OK

    lines_hdata = weechat.hdata_get("lines")
    count = weechat.hdata_integer(lines_hdata, own_lines, "lines_count")
    if count == 0:
        weechat.prnt(buffer, f"{SCRIPT_NAME}: no lines in buffer")
        return weechat.WEECHAT_RC_OK

    # Walk the linked list of lines to collect all messages.
    line_hdata = weechat.hdata_get("line")
    line_data_hdata = weechat.hdata_get("line_data")

    first_line = weechat.hdata_pointer(lines_hdata, own_lines, "first_line")
    all_messages = []
    line = first_line
    while line:
        data_ptr = weechat.hdata_pointer(line_hdata, line, "data")
        if data_ptr:
            message = weechat.hdata_string(line_data_hdata, data_ptr, "message")
            all_messages.append(message)
        line = weechat.hdata_pointer(line_hdata, line, "next_line")

    if not all_messages:
        weechat.prnt(buffer, f"{SCRIPT_NAME}: no messages found")
        return weechat.WEECHAT_RC_OK

    # Take the last n messages.
    selected = all_messages[-n:]

    # Strip WeeChat color codes from each message.
    cleaned = [weechat.string_remove_color(msg, "") for msg in selected]

    text = "\n".join(cleaned)

    # Copy to clipboard via pbcopy (macOS).
    try:
        proc = subprocess.run(
            ["pbcopy"],
            input=text,
            text=True,
            check=True,
        )
        weechat.prnt(buffer, f"{SCRIPT_NAME}: copied {len(selected)} message(s) to clipboard")
    except FileNotFoundError:
        weechat.prnt(buffer, f"{SCRIPT_NAME}: pbcopy not found (macOS only)")
    except subprocess.CalledProcessError as e:
        weechat.prnt(buffer, f"{SCRIPT_NAME}: pbcopy failed: {e}")

    return weechat.WEECHAT_RC_OK


if __name__ == "__main__":
    weechat.register(SCRIPT_NAME, SCRIPT_AUTHOR, SCRIPT_VERSION, SCRIPT_LICENSE, SCRIPT_DESC, "", "")
    weechat.hook_command(
        SCRIPT_NAME,
        SCRIPT_DESC,
        "[n]",
        "n: number of previous messages to copy (default: 1)\n\n"
        "Copies the last n messages from the current buffer to the clipboard, "
        "verbatim, without sender nicknames.",
        "",
        "copy_cb",
        "",
    )
    weechat.prnt("", f"{SCRIPT_NAME} v{SCRIPT_VERSION} loaded — /copy [n]")
