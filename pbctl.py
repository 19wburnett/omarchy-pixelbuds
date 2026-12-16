#!/usr/bin/env python3
"""Send one JSON command to the pixelbuds-wear daemon.

Usage:
  pbctl.py '{"setting": "anc"}'                  # read
  pbctl.py '{"setting": "anc", "value": "aware"}' # write
  pbctl.py '{}'                                  # full state snapshot
"""

import json
import os
import socket
import sys
import time

SOCKET_NAME = "pixelbuds-wear.sock"
TIMEOUT = 6  # max pause between chunks while a response is streaming in
DEADLINE = 10  # total budget for one complete response, however slowly it arrives
MAX_RESPONSE_BYTES = 1024 * 1024  # a state snapshot is a few KB; refuse anything larger


def main():
    request = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
    runtime = os.environ.get("XDG_RUNTIME_DIR") or f"/run/user/{os.getuid()}"
    path = os.path.join(runtime, SOCKET_NAME)

    try:
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as sock:
            sock.settimeout(TIMEOUT)
            sock.connect(path)
            sock.sendall((json.dumps(request) + "\n").encode("utf-8"))
            data = b""
            deadline = time.monotonic() + DEADLINE
            while not data.endswith(b"\n"):
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise TimeoutError("timed out waiting for daemon response")
                sock.settimeout(min(TIMEOUT, remaining))
                chunk = sock.recv(65536)
                if not chunk:
                    break
                data += chunk
                if len(data) > MAX_RESPONSE_BYTES:
                    raise ValueError("daemon response exceeds size limit")
        print(data.decode("utf-8", "replace").strip())
    except (OSError, ValueError) as error:
        print(json.dumps({"ok": False, "error": str(error)}))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
