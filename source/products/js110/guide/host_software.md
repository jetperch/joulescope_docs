---
created: 2018-12-17
---

(js110-host-software)=

# Host software

The Joulescope host software runs on a host computer and communicates with the
Joulescope instrument over USB 2.0 high-speed.

The software works with Microsoft® Windows®, Apple® macOS®, and Linux®.  See
the {ref}`supported platforms <supported-platforms>`.

(js110-installation)=

## Installation

Follow {ref}`Installing the Joulescope UI <getting-started-install-ui>`.

## Using the Joulescope UI

The {doc}`Joulescope UI User's Guide </software/joulescope_ui/index>`
describes the **Multimeter** and **Oscilloscope** views, markers and the
other features.  The JS110-specific settings are in the **Device Control**
widget:

* **Current Range** selects the active shunt resistor.  Most applications use
  **auto**, where the JS110 automatically selects the best range.  However,
  you can manually force the range.  Select **off** to disconnect power to
  the target device.
* **Voltage Range** selects the **15 V** range or the more sensitive **5 V**
  range.

## Energy and Charge

The Joulescope measures current and voltage two million times per second. It
then multiplies current by voltage to compute power. Joulescope then
integrates power over time to compute energy. It also integrates current to
compute charge. Joulescope displays energy in both the **Multimeter** view and
**Oscilloscope** view. This value starts accumulating when the software starts.
Use **Tools** → **Clear Accumulators** to reset it to zero at any time.

The energy value and charge value provide a simple measurement to observe
changes, especially for software. You can baseline the performance of an
operation by recording the measured energy or charge value. You can then make
changes, repeat the test, and observe the new energy or charge value. The
**Oscilloscope** view enables you to investigate in further detail.

## Open-source

The host software is open source and written in Python ({ref}`supported
platforms <supported-platforms>`). The host software consists of several layers:

| **Repo name** | **Python package name** | **Description** |
|----|----|----|
| pyjoulescope_ui | joulescope_ui | The Joulescope User Interface written in Qt/PySide6 |
| joulescope_driver | pyjoulescope_driver | The native Joulescope driver with Python bindings |
| pyjoulescope | joulescope | The Joulescope Python “driver” with a synchronous API, which enables scripting |

The joulescope package was designed so that you can script custom Joulescope
actions and integrate Joulescope into your applications.

See the GitHub repositories for the latest details.

> <https://github.com/jetperch/pyjoulescope_ui>
>
> <https://github.com/jetperch/pyjoulescope>

The [pyjoulescope_examples](https://github.com/jetperch/pyjoulescope_examples)
repository on GitHub holds runnable Python examples.
{doc}`Python examples </software/pyjoulescope_examples/index>` lists them by
task.  For new scripts, use `pyjoulescope_driver` and its examples: see
{ref}`python-package`.

Also see the {doc}`pyjoulescope documentation </software/pyjoulescope/index>`.

The Joulescope software depends upon other software and libraries. See
CREDITS.html for
[pyjoulescope_ui](https://htmlpreview.github.io/?https://github.com/jetperch/pyjoulescope_ui/blob/main/CREDITS.html)
and
[pyjoulescope](https://htmlpreview.github.io/?https://github.com/jetperch/pyjoulescope/blob/main/CREDITS.html).
