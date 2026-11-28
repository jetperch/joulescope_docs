---
description: >-
  Definitions of the measurement terms used in the Joulescope guides, such
  as accuracy, bandwidth and burden voltage.
---

(glossary)=

# Glossary

Accuracy
: The average variation in the bias between measurements and truth. Good
  measurements are both accurate and precise.

Ammeter
: A device that measures electrical current.

Autoranging
: Automatic selection of the measurement range as the signal changes.  An
  autoranging shunt ammeter, such as a Joulescope, switches between shunt
  resistors so that it can measure both sleep and active currents while
  keeping the burden voltage low.

{ref}`Back-powering <low-power-design-arrange>`
: Unintended powering of an unpowered component through a signal that
  another component drives high.  The current flows through the input
  protection diodes of the unpowered component, which increases current
  consumption and can cause undefined behavior.

{ref}`Bandwidth <theory-bandwidth>`
: The frequency at which a measurement's gain falls to −3 dB, about 71% of
  the input amplitude.  Lower bandwidth spreads short events out in time and
  lowers their peaks, but does not change their charge or energy.

Brownout
: A supply voltage that falls below the minimum a circuit needs, without
  falling to zero.  A microcontroller typically resets on a brownout.
  Excessive burden voltage can cause one.

Burden Voltage
: The voltage drop that occurs through the test equipment device. For shunt
  ammeters, the burden voltage includes the voltage across the shunt
  resistor, connectors, fuses, and any additional resistance in the device.

Charge
: The total current over time, measured in coulombs (C).  Charge is the
  time integral of current, just as energy is the time integral of power.
  Battery capacity is usually stated in amp-hours (Ah) or milliamp-hours
  (mAh), which are also units of charge: 1 mAh = 3.6 C.

{ref}`Charge Injection <theory-charge-injection>`
: The charge that a switch, such as a MOSFET, couples into the circuit it
  switches through its capacitance each time it turns on or off.

Current
: The flow of electric charge per time from positive voltage to negative
  voltage, measured in amperes (A), often called amps. One amp is one coulomb
  of charge flowing per second. One coulomb is approximately 6.242 x 10¹⁸
  electrons, but electric current is defined opposite to the electron flow.

{ref}`Duty Cycle <low-power-budget-consumption>`
: The fraction of time that a product spends in a mode, such as active or
  sleep, or that a signal spends in a state.

{ref}`Dynamic Range <low-power-measuring-concerns>`
: The ratio between the largest and smallest values that a measurement can
  resolve.  Low-power products need a wide dynamic range, because they may
  sleep at microamps and draw tens of milliamps or more when active.

Energy
: The total power exerted over time, measured in joules (J). Energy is the
  time integral of power.

{ref}`Energy Budget <low-power-budget>`
: An estimate of the energy, or charge, that a product consumes in each of
  its modes, balanced against the energy or charge that its battery can
  deliver.  Used to estimate battery life.

{ref}`Ground Loop <theory-ground-loops>`
: A closed path formed by ground connections, such as a computer connected
  by USB to both a Joulescope and a debugger that share the target's ground.
  Ground loops cause noise and can let current bypass the current meter.

Insertion Loss
: The loss in signal power due to a device in the signal path, most commonly
  used in reference to radio frequency (RF) or telecommunications. See
  **Burden Voltage**.

{ref}`Leakage Current <theory-leakage>`
: Current that flows through equipment connected to the target, such as a
  debugger, logic analyzer or oscilloscope, rather than through the target
  itself.  Leakage adds error to low-current measurements.

{ref}`Linear Regulator <low-power-energy-or-charge>`
: A voltage regulator that drops the difference between its input and output
  voltages across itself, like a variable resistor.  Its input current equals
  its output current plus its quiescent current.  See **Low-Dropout
  Regulator**.

{ref}`Loading <theory-loading>`
: The change that an instrument causes in the circuit it measures, through
  its input impedance when connected in parallel, or its series impedance
  when connected in series.

Low-Dropout Regulator (LDO)
: A linear regulator that works with a small difference between its input and
  output voltages.  See **Linear Regulator**.

Multimeter
: A multifunction device that usually incorporates a voltmeter and shunt
  ammeter, at a minimum. A standard multimeter supports only one measurement
  quantity at a time.

Ohm’s Law
: The equation that relates voltage, current and resistance: V = I \* R

Oscilloscope
: A device that graphically displays one or more signals, usually voltages,
  varying over time as a two-dimensional plot with time on the x-axis and the
  signal on the y-axis.

Power
: The time-rate of doing work, measured in watts (W). Power is voltage
  multiplied by current.

Precision
: The amount of variation between measurements of the same value relative to
  each other. Good measurements are both accurate and precise.

Quiescent Current
: The current that a component draws for its own operation when it is idle
  or delivers no load current, such as the current a regulator consumes with
  no load.

Resistance
: The quantity of opposition to the flow of electric current.

Shunt Ammeter
: An ammeter that measures the voltage across a resistor, and then uses Ohm’s
  Law to compute current.

Shunt Resistor
: The resistor used by “Shunt Ammeters” to detect current using Ohm’s Law:
  I = V / R. Given a known R and a measured V, the ammeter computes I.

Sleep Current
: The current that a product draws in its lowest power mode.  For a product
  that sleeps most of the time, the sleep current often determines battery
  life.

Source Measure Unit (SMU)
: An instrument that combines a precision power supply with a meter, which
  measures the current that it supplies.

{ref}`Star Ground <theory-noise-star-ground>`
: A wiring method that connects every ground in a setup to a single point,
  so that no two ground wires form a loop.

{ref}`Switching Regulator <low-power-energy-or-charge>`
: A voltage regulator that converts power from one voltage to another by
  switching current through an inductor or capacitors.  Power is conserved
  between its input and output, minus its losses, so a step-down regulator
  delivers more current than it draws.

Universal Serial Bus (USB)
: The now ubiquitous standard for connecting computers and peripherals.
  Joulescope connects to the host computer using USB 2.0 high-speed operating
  at 480 Mbps.

Voltage
: The electric potential difference, measured in volts (V).

Voltmeter
: A device that measures electrical voltage.
