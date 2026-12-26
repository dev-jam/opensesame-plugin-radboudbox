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

The bounces of the buttons: the contacts of a button can bounce, and one
press then gives several presses and releases within a few ms. The same
filter as in opensesame-plugin-bitsi. psychopy-radboudbox (0.2.0 and later)
and opensesame-plugin-radboudbox (7.3.0 and later) each have a copy of this
module, the same below the licence header: change them together.
"""

__author__ = "Bob Rosbag"
__license__ = "GPL-3.0-or-later"

# Buttons: upper case is a press, lower case its release
BUTTONS = 'ABCDEFGH'
# The default and the highest debounce time (ms). The bounces that were
# measured are 2 to 3 ms apart, the shortest real press took 32 ms
DEBOUNCE_TIME_DEFAULT = 10
DEBOUNCE_TIME_MAX = 100


def is_debounce_time(value):
    """Whether this is a debounce time: a number of ms, 0 is off."""
    return isinstance(value, (int, float)) and not isinstance(value, bool) \
        and 0 <= value <= DEBOUNCE_TIME_MAX


class Debouncer:
    """Drops the bounces of the buttons: a change within `time` of the
    previous change of that button, together with the change that undoes it
    within that time. A quick change that nothing undoes is a real one: it
    is held until that is certain, and later changes of other buttons wait
    for it, so that they stay in order. All times have the same unit and
    clock.
    """

    def __init__(self, time):
        self.time = time
        # Per button: the time of its last change, and the change that is
        # held: (character, time, number, wanted). The number keeps the order
        # of changes that have the same time
        self._last = {}
        self._held = {}
        self._number = 0
        # Certain changes that take() did not return yet
        self._certain = []

    def add(self, character, t):
        """Takes the next character of the box. Returns whether it ended a
        bounce, which is dropped.
        """
        button = character.upper()
        self._number += 1
        change = character, t, self._number
        if button not in BUTTONS:
            # The sound and voice key
            self._certain.append(change)
            return False
        held = self._held.pop(button, None)
        last = self._last.get(button)
        self._last[button] = t
        if held is not None:
            if held[0] != character and t - held[1] < self.time:
                return True
            self._confirm(held)
        if last is not None and t - last < self.time:
            self._held[button] = *change, True
        else:
            self._certain.append(change)
        return False

    def _confirm(self, held):
        *change, wanted = held
        if wanted:
            self._certain.append(tuple(change))

    def take(self, now):
        """Returns the changes that are certain now, [(character, time)] in
        the order of their times, each once.
        """
        for button, held in list(self._held.items()):
            if now - held[1] >= self.time:
                del self._held[button]
                self._confirm(held)
        self._certain.sort(key=lambda change: change[1:])
        first = min((held[1:3] for held in self._held.values()),
                    default=(float('inf'),))
        ready = [(character, t) for character, t, number in self._certain
                 if (t, number) < first]
        del self._certain[:len(ready)]
        return ready

    def next_time(self):
        """When the next change that is held is certain, or None."""
        if not self._held:
            return None
        return min(held[1] for held in self._held.values()) + self.time

    def discard(self):
        """Drops the changes until now. Their bounces that come later are
        still recognised.
        """
        self._certain.clear()
        for button, held in self._held.items():
            self._held[button] = *held[:3], False
