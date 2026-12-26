"""
This file is part of opensesame-plugin-radboudbox.

Copyright (C) 2026 Bob Rosbag <mail@bobrosbag.nl>

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program.  If not, see <https://www.gnu.org/licenses/>.

SPDX-License-Identifier: GPL-3.0-or-later

Reads the buttons through the filter for their bounces, when Debounce time of
the init item is not 0. Without it the items read with rusocsci alone.
"""

__author__ = "Bob Rosbag"
__license__ = "GPL-3.0-or-later"

import collections

from .debounce import Debouncer

# (ms) a stop item ends a background collection within this time
STOP_POLL_TIME = 10


def read_button(box, timeout, allowed=None, flush=False):
    """rusocsci's waitButtons(): the next character of the box, or None after
    the timeout (s).
    """
    try:
        response = box.waitButtons(maxWait=timeout, buttonList=allowed,
                                   flush=flush)
    except UnboundLocalError:
        # rusocsci 0.9.2 raises this when the timeout has passed before its
        # first read (its loop never runs): no response
        response = None
    except ValueError as e:
        # Or pyserial's, when the timeout passes between rusocsci's check and
        # its setting of the read timeout (negative)
        if not str(e).startswith('Not a valid timeout'):
            raise
        response = None
    return response[0] if response else None


class ButtonReader:
    """The buttons of the box without their bounces. One for the experiment:
    a bounce can come after the item that took its press. Used by one thread
    at a time. The times are those of the clock of OpenSesame (ms).
    """

    def __init__(self, box, clock, debounce_time):
        self._box = box
        self._clock = clock
        self._debouncer = Debouncer(debounce_time)
        # Changes that are certain, for the item that collects now
        self._certain = collections.deque()
        # How many bounces were dropped since flush()
        self.bounces = 0

    def flush(self):
        """Drops what arrived until now, but still recognises the bounces of
        it that come later.
        """
        try:
            while characters := self._box.getButtons():
                now = self._clock.time()
                for character in characters:
                    self._debouncer.add(character, now)
        except UnicodeDecodeError:
            # Not from a button
            self._box.clearEvents()
        self._debouncer.discard()
        self._certain.clear()
        self.bounces = 0

    def wait(self, end, allowed, stop_event=None):
        """Waits until this time for one of the allowed characters (None:
        all). Returns it and when it came, or None and the time now. With a
        stop_event, the wait ends when it is set.
        """
        while True:
            now = self._clock.time()
            if stop_event is not None and stop_event.is_set():
                end = min(end, now)
            while self._certain:
                character, t = self._certain.popleft()
                if t <= end and (allowed is None or character in allowed):
                    return character, t
            held_until = self._debouncer.next_time()
            if now >= end and held_until is None:
                return None, now
            # At the end, a change from before it can still be held
            rest = end - now if now < end else float('inf')
            if stop_event is not None and now < end:
                rest = min(rest, STOP_POLL_TIME)
            if held_until is not None:
                rest = min(rest, held_until - now)
            self._read(rest)

    def _read(self, timeout):
        # At least 1 ms: with 0, rusocsci doesn't read
        character = read_button(self._box, max(timeout, 1) / 1000)
        now = self._clock.time()
        if character is not None and self._debouncer.add(character, now):
            self.bounces += 1
        self._certain.extend(self._debouncer.take(now))
