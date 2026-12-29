---
created: 2018-12-17
description: >-
  Install the Joulescope UI, connect the Joulescope JS110, and make a first
  measurement.
---

(js110-quick-start)=

# Quick start

Install and start the Joulescope UI, then connect the JS110 USB port to your
computer, as described in
{ref}`First steps <getting-started-first-steps>`.

The JS110 has **IN** and **OUT** ports.  Connect the **IN** port to your
power source.  If using a configurable power supply, set the voltage and
current suitable for your device under test.  The maximum voltage between
**IN+** and **IN-** should stay within -1 V to 15 V.  **IN** and **OUT** are
electrically isolated from USB, but the voltage between any port and USB
ground should never exceed ±48 V.

![JS110 IN port connected to the power source](media/js110_image12.jpeg)

Connect the Joulescope **OUT** port to the power input for your device under
test.

![JS110 OUT port connected to the device under test](media/js110_image13.jpeg)

Operate your device under test.  The Joulescope UI starts in the
**Multimeter** view, which shows current, voltage, power, charge, and energy.
For waveforms over time, select **View** → **Oscilloscope**.
