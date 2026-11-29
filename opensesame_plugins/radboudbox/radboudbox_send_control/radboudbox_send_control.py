"""
This file is part of opensesame-plugin-radboudbox.

Copyright (C) 2016-2026 Bob Rosbag <mail@bobrosbag.nl>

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
"""

__author__ = "Bob Rosbag"
__license__ = "GPL-3.0-or-later"

from libopensesame.exceptions import OSException
from libqtopensesame.items.qtautoplugin import QtAutoPlugin
from ..radboudbox_item import RadboudboxItem

CMD_DICT = {'Calibrate Sound': ['C', 'S'],
            'Calibrate Voice': ['C', 'V'],
            'Detect Sound': ['D', 'S'],
            'Detect Voice': ['D', 'V'],
            'Marker Out': ['M'],
            'Pulse Out': ['P'],
            'Pulse Time': ['X'],
            'Analog Out 1': ['Y'],
            'Analog Out 2': ['Z'],
            'Tone': ['T'],
            'Analog In 1': ['A', '1'],
            'Analog In 2': ['A', '2'],
            'Analog In 3': ['A', '3'],
            'Analog In 4': ['A', '4'],
            'LEDs Off': ['L', 'X'],
            'LEDs Input': ['L', 'I'],
            'LEDs Output': ['L', 'O']
            }

PAUSE_LIST = ['Calibrate Sound', 'Calibrate Voice']

FLUSH_LIST = ['Detect Sound', 'Detect Voice']

# Tone is one character: a value after it would be read as a new command
VALUE_LIST = ['Marker Out', 'Pulse Out', 'Pulse Time', 'Analog Out 1', 'Analog Out 2']

# Not in the oldest firmware (2014), whose ID string ends with "Ready!";
# newer firmware adds a version after it (" 2015-11-18", " w:2018")
NEWER_FIRMWARE_LIST = ['Pulse Out', 'Pulse Time']

PAUSE = 1000

# The box answers Analog In with a number (2018 firmware: with a line end)
ANALOG_IN_LIST = ['Analog In 1', 'Analog In 2', 'Analog In 3', 'Analog In 4']
ANALOG_IN_TIMEOUT = 200  # (ms) for the answer
ANALOG_IN_QUIET = 20  # (ms) without a new digit: the answer is complete


class RadboudboxSendControl(RadboudboxItem):

    def reset(self):
        self.var.command = ''
        self.var.command_value = ''

    def prepare(self):
        super().prepare()
        self._check_init()
        if self.experiment.radboudbox_extended_mode == 'no':
            raise OSException('`radboudbox_send_control` item only works in Bitsi extended mode')
        self.command = self.var.command
        if self.command not in CMD_DICT:
            raise OSException(f"Unknown command '{self.command}', choose one "
                              f"of: {', '.join(CMD_DICT)}")
        # The 2014 firmware ignores the command, and may read its value as
        # the start of a new command
        id_string = self.experiment.radboudbox_id_string
        if self.command in NEWER_FIRMWARE_LIST and id_string is not None \
                and id_string.rstrip().endswith('Ready!'):
            raise OSException(
                f"'{self.command}' needs newer buttonbox firmware (2015-11-18 "
                f"or 2018); this box has the 2014 firmware ('{id_string}'). "
                f"For a pulse, use Send Trigger with pulse mode")

    def run(self):
        command_list = CMD_DICT[self.command]
        value_list = [ord(item) for item in command_list]
        # During a background collection its thread reads the input empty
        # anyway; a flush would only hit a byte it is reading: pyserial then
        # raises "device reports readiness to read but returned no data" in
        # the thread, or the byte is lost
        flush = self.command in FLUSH_LIST and \
            not self.experiment.radboudbox_get_buttons_locked
        if self.command in VALUE_LIST:
            # The value may be set by an earlier item
            value = self.var.command_value
            if not isinstance(value, int):
                raise OSException('Value should be an integer')
            if not 0 <= value <= 255:
                raise OSException('Value should be between 0 and 255')
            command_list = command_list + [str(value)]
            value_list.append(value)

        # The messages come after sending. Dummy mode also pauses for the
        # calibration, so the timing is the same.
        if not self.dummy_mode:
            if self.command in ANALOG_IN_LIST:
                # The answer comes on the port of the buttons
                if self.experiment.radboudbox_get_buttons_locked:
                    raise OSException(
                        f"'{self.command}' can't be read while "
                        f"`radboudbox_collect_buttons_bg_start` collects "
                        f"buttons in the background: put it after "
                        f"`radboudbox_collect_buttons_bg_wait`")
                self.experiment.radboudbox.clearEvents()
            if flush:
                self.experiment.radboudbox.clearEvents()
            for value in value_list:
                self.experiment.radboudbox.send(value)
        self.set_item_onset()
        if self.dummy_mode:
            self._show_message(f'Dummy mode enabled, NOT sending command: {command_list}')
        else:
            if flush:
                self._show_message('Flushed events')
            self._show_message(f'Sent command: {command_list}')
        if self.command in ANALOG_IN_LIST:
            value = 'NA' if self.dummy_mode else self._read_analog_in()
            self.experiment.var.set(f'analog_in_{self.name}', value)
            self._show_message(f'{self.command}: {value}')
        if self.command in PAUSE_LIST:
            self._show_message(f'Sound/voice calibration for {PAUSE} ms')
            self.clock.sleep(PAUSE)
            self._show_message('Sound/voice calibration done!')

    def _read_analog_in(self):
        """Reads the number the box sends after Analog In, with rusocsci's
        waitButtons(): digits and the line end only, so button presses in
        between are skipped (the next wait for buttons flushes them anyway).
        """
        allowed = list('0123456789\n')
        digits = ''
        t_end = self.clock.time() + ANALOG_IN_TIMEOUT
        while True:
            # The 2014 firmware sends no line end: after the first digit, a
            # short silence ends the answer
            wait = ANALOG_IN_QUIET if digits else t_end - self.clock.time()
            if wait <= 0:
                break
            character = self.experiment.radboudbox.waitButtons(
                maxWait=wait / 1000, buttonList=allowed, flush=False)
            if character is None or character[0] == '\n':
                break
            digits += character[0]
        if not digits:
            raise OSException(f"The Radboud Buttonbox did not answer "
                              f"'{self.command}' within {ANALOG_IN_TIMEOUT} "
                              f"ms")
        return int(digits)


class QtRadboudboxSendControl(RadboudboxSendControl, QtAutoPlugin):

    def __init__(self, name, experiment, script=None):
        RadboudboxSendControl.__init__(self, name, experiment, script)
        QtAutoPlugin.__init__(self, __file__)

    def apply_edit_changes(self):
        if not super().apply_edit_changes():
            return False
        self._update_command_value()
        return True

    def edit_widget(self):
        widget = super().edit_widget()
        self._update_command_value()
        return widget

    def _update_command_value(self):
        """Enables the value field only for commands that take a value."""
        self.line_edit_command_value.setEnabled(
            self.var.command in VALUE_LIST)
