#!/usr/bin/python3
"""External AT-SPI consumer regression for the extracted review-only GTK app.

Run under a fresh Xvfb display and D-Bus session; queries originate in this
process, not from GTK/ATK objects in the target process. Not screen-reader or
physical-device certification. The target is never installed or published.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import gi

gi.require_version('Atspi', '2.0')
from gi.repository import Atspi, GLib  # noqa: E402

KEYS = ('heading', 'lead', 'preparation', 'principles')


def descendants(root):
    pending = [(root, 0)]
    visited = 0
    while pending:
        node, depth = pending.pop()
        if node is None:
            continue
        visited += 1
        if visited > 256 or depth > 16:
            raise AssertionError('Unexpected accessibility tree size')
        yield node
        for index in reversed(range(node.get_child_count())):
            pending.append((node.get_child_at_index(index), depth + 1))


def read_target(pid):
    """Read only the application whose OS process was launched by this test."""
    desktop = Atspi.get_desktop(0)
    if desktop is None:
        return []
    for index in range(desktop.get_child_count()):
        app = desktop.get_child_at_index(index)
        if app is not None and app.get_process_id() == pid:
            return [(node.get_name(), node.get_role()) for node in descendants(app)]
    return []


def check_nodes(rows, message):
    headings = [name for name, role in rows if role == Atspi.Role.HEADING]
    if message['heading'] not in headings or 'ISLAMGLOBAL' not in headings:
        return False
    names = [name for name, role in rows if role in (Atspi.Role.LABEL, Atspi.Role.HEADING)]
    return all(message[key] in names for key in KEYS)


def run(app, lang):
    messages = json.loads(app.with_name('Holding.json').read_text(encoding='utf-8'))
    assert lang in messages
    # Activate the registry on the fresh private bus before launching GTK.
    assert Atspi.init() in (0, 1)
    # A new target process with its own GTK main loop; no app imports.
    env = dict(os.environ, NO_AT_BRIDGE='0')
    target = subprocess.Popen(['/usr/bin/python3', str(app), '--language', lang],
                              env=env, stdout=subprocess.DEVNULL,
                              stderr=None)
    try:
        deadline = time.monotonic() + 15
        rows = []
        while time.monotonic() < deadline:
            if target.poll() is not None:
                raise RuntimeError('Target GTK process terminated before AT-SPI discovery')
            try:
                rows = read_target(target.pid)
                if check_nodes(rows, messages[lang]):
                    print('PASS external AT-SPI application PID, brand and heading roles, '
                          'four exact accessible localized labels:', lang)
                    return
            except GLib.Error:
                # Registry and application can race as the fresh bus starts.
                pass
            time.sleep(0.2)
        raise AssertionError(
            f'AT-SPI consumer could not verify all exact roles and labels for {lang}; '
            f'observed {len(rows)} target nodes')
    finally:
        if target.poll() is None:
            target.terminate()
            try:
                target.wait(timeout=3)
            except subprocess.TimeoutExpired:
                target.kill()
                target.wait(timeout=3)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('app', type=Path)
    parser.add_argument('lang', choices=('en', 'tr', 'ar'))
    args = parser.parse_args()
    run(args.app.resolve(), args.lang)


if __name__ == '__main__':
    main()
