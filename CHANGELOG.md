# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](http://keepachangelog.com/en/1.0.0/)
and this project adheres to [Semantic Versioning](http://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [7.3.0] - 2026-12-27

- added: *Debounce time* of the init item: drops the bounces of a button within this time (ms), also when they come after the item that took the press. The default is 10, also in experiments that were made with an earlier version; 0 is off, as before. With a debounce time, the variable bounces_[item name] of the collect buttons items is the number of bounces that were dropped
- fixed: an experiment that started at the moment that a BITSI 2018 was just back after its restart could still stop with "Could not open port": init now tries again for up to 2 s
- readme: a button also bounces when it is released

## [7.2.0] - 2026-12-26

- fixed: an experiment that started just after another one could stop with "Could not find the Radboud Buttonbox", "Could not open port" or "Could not access the Radboud Buttonbox": a BITSI 2018 restarts 0.6 s after its port was closed, and is then gone for 0.4 s. Init now waits up to 2 s for the box, and opens it again when it goes away while it is opened
- fixed: with a radboudbox_collect_buttons_bg_wait or radboudbox_collect_buttons_bg_stop item at the start of the next cycle of a loop (e.g. with run if), a button stopped the experiment with "Collecting buttons in the background failed: unsupported operand type(s) for -: 'float' and 'NoneType'", because the start item had been prepared for its next run already. Each registration now keeps the onset, the correct response and the other settings of its own run
- changed: in dummy mode with empty *Allowed responses*, only the keys A to H, S and V are responses, as the box sends only these; before, any key was
- changed: on Windows, two devices with the same COM port number are an error, and so is a box whose COM port number was changed while its port doesn't exist yet under the new number (disconnect and connect the box, or restart the computer); before, the second one only gave "Could not open port"
- changed: the error for a port that can't be opened lists the serial ports of the computer
- changed: the note in the init item says where to put it, instead of that an init item is needed
- readme: two boxes on one computer, Escape while an item waits for the box, services on Windows

## [7.1.4] - 2026-11-29

- changed: the error for a COM number of 10 or more on a port of an unknown box, and the warnings when the port settings can't be read (BITSI 2015 and 2018 on Windows: the registry key; BITSI 2015 on Linux: the latency timer), have the same layout as the port settings error: what is wrong or could not be read, the settings it should have, and where to check or set them (on Linux the commands to set the latency timer). Message text only
- readme: the warnings when the port settings can't be read

## [7.1.3] - 2026-11-29

- fixed: with garbage collection disabled (the default), OpenSesame collects garbage at the end of every sequence run, and that full collection holds Python's lock (the GIL) for about 20 ms (measured: 22 ms median, up to 37 ms), so a loop or sequence that ended during a background collection could still make its timestamps late. While a background collection runs, that collection now only collects the youngest objects (at most about 1 ms); after the last background item has ended the next sequence collects fully again. The same as opensesame-plugin-audio_low_latency 14.2.1, with which it is shared
- readme: the garbage collection during a background collection

## [7.1.2] - 2026-11-29

- fixed: with a background collection and a background playback or recording of opensesame-plugin-audio_low_latency (14.2.0 or later) at the same time, the protection of the background timing (the switch interval of 0.1 ms and, with the legacy backend, the replaced clock.sleep()) now stays until the last of them ends. Both plugins protect their background items in the same way, and now share it: before, the one that ended first could take it away from the other, or leave the switch interval at 0.1 ms after both had ended
- changed: the shared state radboudbox_saved_switch_interval (new in 7.1.0) is gone; the switch interval from before the first background item is kept in background_timing_saved_switch_interval, shared with opensesame-plugin-audio_low_latency
- readme: the protection of the background timing is shared with opensesame-plugin-audio_low_latency

## [7.1.1] - 2026-11-29

- fixed: radboudbox_send_control with Detect Sound or Detect Voice while radboudbox_collect_buttons_bg_start collected buttons in the background could stop the experiment with "Collecting buttons in the background failed: device reports readiness to read but returned no data", or drop a press: its flush emptied the input while the background thread read it. During a background collection it no longer flushes the input (its thread reads the input empty anyway); otherwise it flushes as before
- readme: Detect Sound / Voice flush the input, except during a background collection

## [7.1.0] - 2026-11-29

- fixed: the timestamps of radboudbox_collect_buttons_bg_start could be up to 20 ms late while the main thread ran Python code, e.g. a keyboard or mouse item or an inline script: the main thread kept Python's lock (the GIL) up to Python's switch interval of 5 ms, several times per button. While a background collection runs, the switch interval is now 0.1 ms; the bg wait or stop item restores it (also the end of the experiment)
- fixed: with the legacy backend, the timestamps of radboudbox_collect_buttons_bg_start were late while a sketchpad or another item with a duration ran, because pygame's delay keeps the GIL in its busy wait (the whole duration below 24 ms, the last 2-13 ms above it): measured up to 6 ms with durations of 100 ms and a median of 20-170 ms, up to 1 s, with durations of 5-20 ms one after the other. While a background collection runs, the plugin replaces OpenSesame's legacy clock.sleep() by one with the same timing whose busy wait lets the thread in; the bg wait or stop item restores it
- fixed: radboudbox_collect_buttons_bg_start dropped the presses that came between its onset and the moment its thread flushed the input (measured: 0.2-0.3 ms after the onset, up to about 1 ms); the input is now flushed right before the onset
- changed: radboudbox_collect_buttons_bg_start no longer waits 1 ms after starting its thread: the next item starts about 1 ms earlier
- readme: timing of the background items: what the plugin changes while a background collection runs, and what still delays its timestamps

## [7.0.1] - 2026-11-20

- fixed: in dummy mode, a background collection that no radboudbox_collect_buttons_bg_wait or _bg_stop item ended gave no warning at the end of the experiment; it now gives the same warning as with the box
- readme: where to place the background items: the start item and its wait or stop item in the same sequence, not the start item outside a loop and the wait or stop item inside it
- changed: the package needs pyserial 3.5 or later and RuSocSci 0.9.2 or later (was: any version); pip upgrades an older installed version
- changed: the error of radboudbox_collect_buttons_bg_start that its wait or stop item is missing also says where to put that item: in the same sequence, not in a loop after it

## [7.0.0] - 2026-11-20

- fixed: the responses of radboudbox_collect_buttons_fg and _bg_start did not count in OpenSesame's feedback variables (acc, avg_rt, total_responses, total_correct, total_response_time): a feedback item showed undefined, or only the responses of other items. They count now, as those of keyboard_response; acc and avg_rt of an experiment that also has other response items change accordingly
- fixed: no response within the timeout (logged as NA) was always incorrect when the correct response was None, OpenSesame's name for a timeout (e.g. no-go trials); it is correct now for None as for NA
- fixed: in dummy mode a key press was incorrect when the correct response had the other case (key 'a', correct response A); keys now match as in keyboard_response
- changed: no response within the timeout is logged as None instead of NA (response, response_[item name], responses_[item name] and time_responses_[item name]), as OpenSesame's own response items log it, and only the correct response None matches it, as in OpenSesame: an experiment that uses NA as correct response for a timeout needs None instead, and analysis scripts that look for NA in these columns need to look for None
- added: the variable inspector lists the variables of radboudbox_collect_buttons_fg and _bg_start before a run: also correct, acc, avg_rt and the other feedback variables, time_response_[item name], responses_[item name] and time_responses_[item name]

## [6.0.0] - 2026-11-08

- changed: the items that collect buttons have new names: radboudbox_wait_buttons is now radboudbox_collect_buttons_fg (foreground), radboudbox_get_buttons_start and radboudbox_get_buttons_wait are radboudbox_collect_buttons_bg_start and radboudbox_collect_buttons_bg_wait (background). Experiments made with an older version open and run as they are (the old names are aliases) and are saved with the new names; item names and log variables stay the same. An experiment saved with this version can't be used with an older version. Error messages name the items by their new names
- added: the radboudbox_collect_buttons_fg and _bg_start items have a setting *Number of responses* (1 or more, or infinite: all responses until the timeout; default 1, as before). The first response stays the response of the item; all responses and their timestamps are logged in responses_[item name] and time_responses_[item name], separated by ';'. These two log columns are new, also with 1 response
- added: radboudbox_collect_buttons_bg_stop ends the background collection of radboudbox_collect_buttons_bg_start right away (within 10 ms); the responses until then are logged. With it, number of responses infinite can have timeout infinite in radboudbox_collect_buttons_bg_start; a radboudbox_collect_buttons_bg_wait item that would then wait forever is an error, and so is radboudbox_collect_buttons_fg while such a collection runs. The start item needs a wait or a stop item (was: a wait item). In dummy mode such a collection takes one key
- changed: at the end of the experiment, a background collection that no wait or stop item ended is stopped, with a warning that its responses may be missing from the log file; before, closing the port ended it without a message

## [5.4.3] - 2026-11-08

- readme and package description: shorter description, typos and grammar in the list of items, the TSG link goes to the Buttonbox page (the same link as further on), documentation link with https
- item descriptions (shown for new items) say what each item does, in the same form for all items; items in saved experiments keep their description

## [5.4.2] - 2026-11-06

- changed: the licence is stated as GPL-3.0-or-later (README, `__license__`); the source files carry a copyright notice instead of the header of the OpenSesame example plugin; the copyright years in the README run from the first release; the authors e-mail is mail@bobrosbag.nl

## [5.4.1] - 2026-11-03

- fixed: a send trigger *Enable Pulse Mode* value other than 'yes' or 'no' (e.g. 'Yes' from a variable) was treated as 'no', so the value stayed on the box instead of a pulse; it now gives an error in the prepare phase, also in dummy mode

## [5.4.0] - 2026-10-30

- init has a new setting, *Wrong port settings*: *error* (the default, as before) stops the experiment when a port setting is wrong; *warning* writes the same text as a warning in the log, and the experiment continues
- init logs the box and its port settings: `radboudbox_type`, `radboudbox_port`, `radboudbox_driver`, `radboudbox_id_string`, `radboudbox_port_settings` (correct, incorrect or unknown), and the settings themselves (latency timer, transfer sizes, timeouts, FIFO buffers, ModemManager); `NA` in dummy mode and for settings the box or system doesn't have

## [5.3.0] - 2026-10-29

- the latency timer error on Linux has the layout of the port settings error on Windows: the current value, the command that sets it, a udev rule that sets it permanently, and how to check it
- on Linux, init warns when ModemManager runs and may use the BITSI 2018: the Teensy says it takes modem commands, so ModemManager opens its port when it is connected, unless a udev rule makes it ignore the box (`ID_MM_DEVICE_IGNORE`); the warning gives such a rule

## [5.2.0] - 2026-10-29

- init raises an error on Windows when the port of a BITSI 2018 (Teensy, a USB serial port) has Use FIFO buffers on, or a receive or transmit buffer other than Low (1) (registry values `ForceFifoEnable`, `RxFIFO` and `TxFIFO` of the port; a value that is not in the registry, because it was never changed, counts as its default: FIFO buffers on, buffers High (14 and 16)); the settings are read from the registry key of the connected box (by its USB serial number), also when another box had the same COM port name; a warning when the port's registry key can't be read or the connected box can't be told apart. The values are on the experiment as `radboudbox_fifo_settings`
- init raises an error on Windows when the buttonbox port (both types) is COM10 or higher
- on Windows, init lists all port settings of the box in one error, on several lines: COM port number and latency timer (BITSI 2015), COM port number and FIFO buffers (BITSI 2018), each marked correct or incorrect, with where to change them in the Device Manager and what to set The latency timer error on Linux is unchanged
- fixed: on Windows, the latency timer of a BITSI 2015 was read from the registry key of another box when two boxes had the same COM port name; it is read from the key of the connected box (by its USB serial number), and a warning when it can't be told apart. A registry key that can't be read is a warning instead of "An unexpected error occurred" (since 5.1.0)
- init raises an error on Windows when the port of a BITSI 2015 (FTDI) has USB transfer sizes other than 64 bytes (Receive and Transmit) or minimum read or write timeouts other than 0; they are in the port settings error with the latency timer. A latency timer that is not in the registry counts as the driver's default of 16 ms (an error; it was a warning). The values are on the experiment as `radboudbox_ftdi_settings`

## [5.1.2] - 2026-10-22

- fixed: send control Pulse Out and Pulse Time were an error on a BITSI 2015 with the 2015-11-18 firmware (ID string `BITSI_extend mode, Ready! 2015-11-18`), which has them (tested); they are now only an error with the 2014 firmware, whose ID string ends with `Ready!`
- readme: the BITSI 2018 Duemilanove is not a separate box, but the BITSI 2015 with the 2018 firmware; the three firmware versions of the BITSI 2015 and their ID strings, and the send control commands tested with the 2015-11-18 firmware
- init: the mode buttons in the error message name the boxes as BITSI 2015 (Duemilanove) and BITSI 2018 (Teensy)

## [5.1.1] - 2026-10-21

- fixed: a wait buttons item that waits for get buttons start to finish joins its thread instead of checking every ms; with the legacy backend, these checks held up the thread, and its response time came out 10-20 ms late (also in 4.6.0 and earlier)
- fixed: on Windows, a registry key of an FTDI device that can't be read made init fail with "An unexpected error occurred"; it is skipped, as intended (a warning when the latency timer can't be read)
- changed: in dummy mode, `time_response_<item>` is the time of the key press, as `response_time` is; it was taken after processing the response (up to 1 ms later in tests)
- code style: indentation and line length (no change in behavior)
- readme: the name of the developer of RuSocSci (Wilbert van Ham)

## [5.1.0] - 2026-10-21

- fixed: port autodetect takes the first buttonbox (FTDI, Arduino or Teensy USB device) instead of the device connected last; it took, for example, the serial port of an audio interface, and the experiment ran without the buttonbox (also in 4.6.0 and earlier)
- a device id that points to another USB device is an error that names the device and the buttonboxes found
- pyserial is a declared dependency (init uses it directly; rusocsci already installed it)
- fixed: init raises an error when the box is in another mode (simple or extended, set on the box itself) than Bitsi Extended Mode in the init item; before, triggers and commands were sent wrong without an error. The check uses the ID string the box sends at the start; without it, there is a warning in the log
- the ID string of the box is on the experiment as `radboudbox_id_string` (None when it didn't arrive)
- fixed: send control Tone sends no value; the box reads Tone as one character, so the value was read as the start of a new command (e.g. 77 turned the next command into a marker)
- send control Pulse Out and Pulse Time are an error on a box with the 2015 firmware (when its ID string arrived): it doesn't have them, and may read the value as a new command
- send control Analog In 1-4 reads the number the box sends back and logs it as `analog_in_<item name>` (NA in dummy mode); before, the answer was not read. An error when the box doesn't answer within 200 ms, or while get buttons start collects buttons in the background
- readme: the buttonbox types (BITSI 2015, BITSI 2018 Duemilanove and Teensy), how to set their mode, port autodetect, and which send control commands each type supports
- init raises an error when the latency timer of an FTDI port (BITSI 2015 and 2018 Duemilanove) is more than 1 ms: button presses could arrive up to 16 ms late. Read from sysfs on Linux and from the registry on Windows; a warning when it can't be read. The value is on the experiment as `radboudbox_latency_timer`

## [5.0.1] - 2026-10-18

- the help texts of the controls are shown next to them (`info`); the `tooltip` texts were never shown, because OpenSesame ignores that key
- the help text of the device id no longer says it is a device name: it is a number (0 is the device connected last), used with port autodetect

## [5.0.0] - 2026-10-18

- fixed: init raises an error when the buttonbox can't be found or opened, instead of continuing (later items failed with an unclear error, or the experiment ran without the box)
- fixed: init raises an error when rusocsci is missing, for an invalid dummy mode or bitsi extended mode, and for a device id that is not a number (with port autodetect)
- fixed: a second init item is an error in dummy mode too
- fixed: get buttons start and wait work in dummy mode (the wait item always failed)
- fixed: an error while collecting buttons in the background (e.g. a lost connection) is raised by the get buttons wait item; before, it was ignored and a later wait buttons item waited forever
- fixed: a timeout of 0 is an error (rusocsci's waitButtons() fails with it)
- fixed: send control gives a clear error for an empty or unknown command (was a KeyError)
- fixed: send trigger error messages for the pulse time
- code shared by the items is in `radboudbox_item.py`; no `py3compat`; only send trigger and send control have a GUI class
- changed: init no longer prints "No active radboudbox" at the start (it did even with verbose off)
- changed: a failure to close the buttonbox at the end of the experiment is a warning in the log
- changed: each setting is read once (this only matters for a setting with an expression)
- changed: get buttons start continues up to 1 ms sooner (it no longer polls for the start of the thread)
- the version label of the items reads the version from the installed package (set only in `pyproject.toml`)
- license metadata is the SPDX identifier `GPL-3.0-or-later` (it was the file `LICENSE.md`, which is removed; the license text is in `COPYING`)
- requires Python 3.10 or later
- readme: rusocsci is installed with the plug-in (there is no shipped copy), dummy mode
- changed: send trigger and send control set the onset (`time_<item>`) right after sending, and print their messages afterwards ("Sent ..."), so a slow console can't delay the trigger or the end of the pulse
- changed: in dummy mode, send trigger logs `time_<item>` and waits for the pulse time, and send control waits for the sound/voice calibration (1000 ms), as with the buttonbox

## [4.6.0] - 2025-09-28

- only create keyboard item in dummy mode (fixes all kinds of multi-threading problems)
- more precise placement of lock
- bg item always join the thread

## [4.5.0] - 2025-09-19

- reorganization of code to make it more robust

## [4.4.0] - 2025-09-05

- convert string handling to f-strings

## [4.3.0] - 2025-09-03

- wait_buttons, get_buttons_wait: moved timeout to run stage
- code cleanup

## [4.2.0] - 2025-07-17

- license cleanup

## [4.1.1] - 2024-06-03

- add 1 ms pause after start thread to compensate for initialization of buttonbox
    
## [4.1.0] - 2024-05-24

- enable pulse mode
    
## [4.0.0] - 2024-05-23

- code improvement for send control item and send trigger item
- checkbox bitsi simple and extended
    
## [3.1.0] - 2023-12-04

- fixed item dependency checks when running an experiment
    
## [3.0.1] - 2023-08-30

- fixed dependencies
    
## [3.0.0] - 2023-08-15

- new style api OpenSesame 4.0
- lots of small fixes and code cleanup
    
## [2.5.0] - 2023-08-13

Final release for OpenSesame 3 API

- small bugfixes
    
## [v2.4.0] - 2023-07-03

- removed some legacy code, multiprocessing with spawn on Linux should work now.
    
## [v2.3.0] - 2022-11-25

- new plugin code style
- debian packaging fixed

## v2.0.0 - 2021-04-15

- First release

[Unreleased]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/7.3.0...HEAD
[7.3.0]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/7.2.0...7.3.0
[7.2.0]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/7.1.4...7.2.0
[7.1.4]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/7.1.3...7.1.4
[7.1.3]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/7.1.2...7.1.3
[7.1.2]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/7.1.1...7.1.2
[7.1.1]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/7.1.0...7.1.1
[7.1.0]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/7.0.1...7.1.0
[7.0.1]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/7.0.0...7.0.1
[7.0.0]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/6.0.0...7.0.0
[6.0.0]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/5.4.3...6.0.0
[5.4.3]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/5.4.2...5.4.3
[5.4.2]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/5.4.1...5.4.2
[5.4.1]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/5.4.0...5.4.1
[5.4.0]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/5.3.0...5.4.0
[5.3.0]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/5.2.0...5.3.0
[5.2.0]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/5.1.2...5.2.0
[5.1.2]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/5.1.1...5.1.2
[5.1.1]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/5.1.0...5.1.1
[5.1.0]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/5.0.1...5.1.0
[5.0.1]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/5.0.0...5.0.1
[5.0.0]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/4.6.0...5.0.0
[4.6.0]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/4.5.0...4.6.0
[4.5.0]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/4.4.0...4.5.0
[4.4.0]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/4.3.0...4.4.0
[4.3.0]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/4.2.0...4.3.0
[4.2.0]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/4.1.1...4.2.0
[4.1.1]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/4.1.0...4.1.1
[4.1.0]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/4.0.0...4.1.0
[4.0.0]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/3.1.0...4.0.0
[3.1.0]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/3.0.1...3.1.0
[3.0.1]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/3.0.0...3.0.1
[3.0.0]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/2.5.0...3.0.0
[2.5.0]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/v2.4.0...2.5.0
[v2.4.0]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/v2.3.0...v2.4.0
[v2.3.0]: https://github.com/dev-jam/opensesame-plugin-radboudbox/compare/v2.0.0...v2.3.0
