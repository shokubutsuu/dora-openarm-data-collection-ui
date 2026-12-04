# Copyright 2026 Enactic, Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""The desktop launcher that may run this data collection (fork only).

The launcher runs `dora run` with LAUNCHER_SESSION_ID set and shows this UI
in an iframe. Quitting tells it first, so it ends its session instead of
seeing the dataflow vanish. Without LAUNCHER_SESSION_ID, as when run by
hand, none of this does anything.
"""

import json
import os
import threading
import urllib.error
import urllib.request

DEFAULT_URL = "http://127.0.0.1:8080/"

# How long a quit waits for the launcher. It runs on this machine, so it
# answers at once or not at all.
NOTIFY_TIMEOUT_S = 1.0

_url = DEFAULT_URL
_quit_lock = threading.Lock()
_quitting = False


def configure(url):
    """Use the launcher at `url`."""
    global _url
    # The pages append paths ("status", "log") to it.
    _url = url.rstrip("/") + "/"


def session_id():
    """Return the launcher's session ID, or "" outside the launcher."""
    return os.getenv("LAUNCHER_SESSION_ID", "")


def info():
    """Return what the page needs about the launcher, or None without one."""
    if not session_id():
        return None
    return {"url": _url, "session_id": session_id()}


def start_quit():
    """Return whether this quit is the first, telling the launcher if so.

    Ending its session, the launcher asks this UI to quit too: that one,
    and any other repeat, must not send "quit" again.
    """
    global _quitting
    with _quit_lock:
        if _quitting:
            return False
        _quitting = True
    _notify_session_ending()
    return True


def _notify_session_ending():
    """Tell the launcher that this session is ending.

    Return whether it accepted. A launcher that doesn't answer doesn't stop
    the quit: it sees the dataflow end anyway.
    """
    if not session_id():
        return True
    request = urllib.request.Request(
        _url + "session/end",
        data=json.dumps({"session_id": session_id()}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=NOTIFY_TIMEOUT_S) as response:
            result = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, OSError, ValueError):
        return False
    return response.status == 202 and result.get("accepted") is True
