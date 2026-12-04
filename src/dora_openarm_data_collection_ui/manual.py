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

"""The operation manual shown on the task screen (fork only).

It is for what every task shares, such as starting up, aligning the arms
and what to do when something goes wrong. What one task needs goes in the
task's own fields instead.
"""

import yaml


def load(path, record_error):
    """Load the manual from the YAML file at `path`, or return None.

    The file is:

        title: Operation manual
        sections:
          - title: Aligning the arms
            steps: ["...", "..."]   # numbered
            bullets: ["...", "..."] # not numbered
            note: "..."             # highlighted

    A file that can't be used is reported with `record_error()`, so the
    task screen says so instead of silently showing no manual.
    """
    if not path:
        return None
    try:
        with open(path, encoding="utf-8") as file:
            loaded = yaml.safe_load(file)
    except FileNotFoundError:
        record_error("ui", key="manual_not_found", values={"path": path})
        return None
    except (OSError, yaml.YAMLError) as error:
        record_error("ui", key="manual_unreadable", values={"error": error})
        return None
    if not isinstance(loaded, dict) or not loaded.get("sections"):
        record_error("ui", key="manual_no_sections", values={"path": path})
        return None
    return loaded
