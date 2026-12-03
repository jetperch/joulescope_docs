---
description: >-
  Measure the current and energy consumption of a low-power product: why
  current is hard to measure, the instruments that can do it, and how to set
  up a measurement you can trust.
---

(low-power-measuring)=

# Measuring energy consumption

Once you have a prototype, or your first hardware, measure where you stand.
As the first of
[Akin's Laws of Spacecraft Design](https://spacecraft.ssl.umd.edu/akins_laws.html)
puts it, engineering is done with numbers, and analysis without numbers is
only an opinion.
The {doc}`energy budget <energy_budget>` is an estimate.  The measurement
tells you whether the design meets it, and which assumptions were wrong.


(low-power-measuring-how)=

## How instruments measure

Voltage
: A voltmeter measures voltage directly with amplifiers and an
  analog-to-digital converter (ADC).  This is the easy part.

Current
: Instruments do not count electrons.  They measure a side effect of
  current.  Galvanometers and Hall effect sensors measure the magnetic field
  around a conductor, but they are rarely sensitive enough for sleep
  currents.  A *shunt ammeter* measures the voltage across a known resistor,
  the shunt, and computes the current with Ohm's law.  Active circuits, such
  as transimpedance amplifiers, also convert current to voltage, but they
  are more complex and can have stability issues.

Power and energy
: An instrument that samples voltage and current at the same time multiplies
  them to get power, then sums power over time to get energy.  Summing
  current over time gives charge.


(low-power-measuring-concerns)=

## What makes current hard to measure

Dynamic range
: A low-power product may sleep at a few microamps and draw tens of
  milliamps or more when active, a range of 10,000 to 1 or more.  Measuring
  the sleep current accurately and the active current without clipping, in
  the same capture, takes an instrument with very wide dynamic range.

Bandwidth and sample rate
: An instrument that samples once per second shows only what changes once
  per second.  To see interrupts and other short events, you need time
  resolution on the scale of microseconds, which takes a bandwidth of tens to
  hundreds of kHz.  More bandwidth than your circuit can deliver adds
  nothing; see {ref}`low-power-measuring-bandwidth`.

Burden voltage
: A shunt ammeter in series with your product drops some voltage across its
  shunt and connections, which is called the burden voltage or insertion
  loss.  Too much, and the product's supply sags when it draws current.  The
  microcontroller can brown out and reset, and the measurement no longer
  shows how the product behaves.

Ease of use
: A measurement that is hard to make gets made less often, and the product
  suffers for it.

Accuracy and precision
: As with any measurement, the result must be close to the true value and
  repeatable.


(low-power-measuring-options)=

## Measurement options

Multimeter
: Good for static measurements only, because it reports a value about once
  per second.  Put the product into one mode, measure it, and repeat for each
  mode.  Then combine the values with the time in each mode, as in the
  energy budget.  This is tedious, and it misses everything that happens
  between readings.  Multimeters also often have a high burden voltage on
  their current ranges: 0.6 V is common, and 0.6 V of drop on a 1.8 V supply
  will not leave your product working normally.

Oscilloscope
: Good for seeing changes over time.  To measure current, insert a shunt
  resistor in the supply and measure the voltage across it.  Be careful:
  oscilloscope inputs are usually referenced to earth ground for safety, and
  the shunt usually is not.  Connecting a probe ground to either side of the
  shunt can short your supply to earth.  You can measure with two probes
  and subtract them, but the result has a large offset error.  A
  differential probe or a current probe works, at a cost.  You can isolate
  the setup with a battery-powered oscilloscope, or a battery-powered
  supply and target.  Never defeat the oscilloscope's earth connection: it
  is there to protect you.  Even then, oscilloscopes have 8 to 12 bits of
  resolution, which is not enough to measure from microamps to amps.  They
  show the active modes well, and the sleep current poorly.

Current clamps
: A clamp measures the magnetic field around a wire, so it adds no burden
  voltage.  DC clamps usually use a Hall effect sensor, and AC clamps
  usually use a coil.  Whether the clamp connects to a multimeter or to an
  oscilloscope, its practical resolution is about 1 mA, which is too coarse
  for sleep currents.

Bench multimeters with waveform capture
: These combine a high-resolution multimeter with oscilloscope-like
  capture.  They still have the multimeter's burden voltage, which limits the
  range you can use without affecting your product, so their usable dynamic
  range is lower than their digits suggest.

Source measure units (SMUs)
: An SMU is a power supply that measures its own output current, so it has
  no burden voltage in series with the product.  Check its dynamic response:
  how quickly it holds the voltage when the load current steps.

Electrometers and picoammeters
: These measure very small currents with active feedback ammeters, which
  have a much lower burden voltage and input bias current than a shunt.
  They suit static measurements of very small currents, at a high price.

Dedicated power analyzers
: High-end, dedicated equipment works well, at a high price.

Joulescope
: An autoranging shunt ammeter and voltmeter designed for this measurement.
  It switches shunt resistors fast enough that your product keeps running
  through current changes, so it keeps the burden voltage low across a range
  from nanoamps to amps.  It connects to a computer by USB to record and
  explore waveforms.  For the specifications of each instrument, see
  {doc}`/products/index`.


(low-power-measuring-multimeter-example)=

### Example: the error of a multimeter measurement

Consider a wireless sensor powered at 3.3 V.  Once per hour, it wakes,
takes a measurement, reports it over the radio, and goes back to sleep.
You measure the time in each mode with an oscilloscope or a logic analyzer.
Then you hold the product in each mode and read the current with a handheld
multimeter:

| Mode | Current | Time per hour | Energy per hour |
|---|---:|---:|---:|
| Radio | 200 mA | 0.05 s | 33.0 mJ |
| Active | 50 mA | 0.10 s | 16.5 mJ |
| Sleep | 1 µA | 3599.85 s | 11.9 mJ |
| **Total** | | | **61.4 mJ** |

Each energy is 3.3 V times the current times the time.  Sleep accounts for
19.4% of the total.

How good are these numbers?  The users manual of the
[Fluke 87V](https://www.fluke.com/en-us/product/electrical-testing/digital-multimeters/fluke-87v),
a popular handheld multimeter, gives these DC current specifications:

| Range | Resolution | Accuracy | Burden voltage (typical) |
|---|---|---|---|
| 600 µA | 0.1 µA | ±(0.2% + 4) | 100 µV/µA |
| 6000 µA | 1 µA | ±(0.2% + 2) | 100 µV/µA |
| 60 mA | 0.01 mA | ±(0.2% + 4) | 1.8 mV/mA |
| 400 mA | 0.1 mA | ±(0.2% + 2) | 1.8 mV/mA |
| 6 A | 0.001 A | ±(0.2% + 4) | 0.03 V/A |
| 10 A | 0.01 A | ±(0.2% + 2) | 0.03 V/A |

The accuracy is a percentage of the reading plus a number of counts, where
one count is the resolution of the range.

Burden voltage
: The radio current needs the 400 mA range, which drops
  1.8 mV/mA × 200 mA = 360 mV.  The product receives 2.94 V instead of
  3.3 V.  It may brown out.  If it has a switching regulator, it draws more
  current at the lower voltage, so the reading is higher than the current in
  normal use.  A smaller current does not always mean a smaller burden
  voltage, because each range has its own shunt: a full-scale reading on
  the 6000 µA range drops 0.6 V.

Resolution
: The sleep current needs the 600 µA range, where the accuracy is
  ±(0.2% × 1 µA + 4 × 0.1 µA) = ±0.402 µA, or 40% of the 1 µA reading.
  Because sleep is 19.4% of the energy, this one reading can put the total
  off by 7.8%.

You must also watch the burden voltage and the range for every reading, and
repeat every reading after each change that affects power.  When a
measurement takes this much effort, it gets made less often, and problems
surface late in the design.  An instrument that records current and voltage
continuously, over the whole dynamic range, removes these steps: see
{ref}`low-power-measuring-setup`.


(low-power-measuring-bandwidth)=

## How much bandwidth you need

Your product limits the bandwidth before the instrument does.  The supply,
the cables and the instrument all have some resistance, and your product has
capacitance on its supply input.  Together they form a low-pass filter with
bandwidth:

```{math}
f_c = \frac{1}{2 \pi R C}
```

With 10 µF of bypass capacitance, a modest value, and 0.1 Ω of supply
resistance, the system bandwidth is 160 kHz:

| Source resistance | Bandwidth with 1 µF | Bandwidth with 10 µF |
|---|---:|---:|
| 0.01 Ω | 16 MHz | 1.6 MHz |
| 0.1 Ω | 1.6 MHz | 160 kHz |
| 1 Ω | 160 kHz | 16 kHz |
| 10 Ω | 16 kHz | 1.6 kHz |
| 100 Ω | 1.6 kHz | 160 Hz |
| 1000 Ω | 160 Hz | 16 Hz |

So there is no reason to buy 100 MHz of measurement bandwidth for a product
with bypass capacitors.  Too little bandwidth misses events, though: an
instrument with a few hundred hertz of bandwidth will not show interrupts.
The {doc}`/theory/bandwidth` page explains how bandwidth changes what a
current pulse looks like, and why charge and energy stay accurate at any
bandwidth.


(low-power-measuring-setup)=

## Setting up the measurement

* Keep cables short to reduce noise pickup and resistance.
* Know your instrument's burden voltage and bandwidth, and your
  measurement requirements.
* Avoid ground loops.  Make sure the setup has a single path to earth
  ground, or is fully isolated.  Debug probes and USB serial adapters connect
  your product to your computer a second time, which can create other paths
  for current that bypass the instrument and add noise.  See
  {doc}`/theory/ground_loops` and {doc}`/theory/leakage`.
* Reduce noise with twisted pairs, a star ground and a quiet supply; see
  {doc}`/theory/noise`.
* Measure early and often.  Every change to the hardware or firmware can
  change the energy consumption, and the cost of a fix grows with the time
  between introducing a problem and finding it.
* Do not short out the power supply while probing your board.


(low-power-measuring-analyze)=

## Turning a capture into a budget

A long capture of a working product contains the measured version of your
energy budget: the sleep current, every wake-up, and how long and how often
each one happens.  To extract it, see {ref}`low-power-budget-measured`.
