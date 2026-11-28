---
description: >-
  How probes and instruments load the circuit they measure: probe input
  impedance, probe types and ground leads, and the effects of loading on
  low-power circuits and energy measurements.
---

(theory-loading)=

# Measurement loading

You cannot measure a circuit without connecting to it, and every connection
becomes part of the circuit.  An oscilloscope probe, a multimeter, a logic
analyzer and a Joulescope all add impedance where they connect.  This effect
is called *loading*.  When it is small, the measurement shows the circuit as
it is.  When it is large, the measurement shows a different circuit: one
with your instrument in it.

Instruments connect in one of two ways:

In parallel
: Voltmeters, oscilloscope probes and logic analyzers connect across two
  points.  The current they draw is taken from the circuit, so their
  impedance should be *high*.

In series
: Ammeters break a connection and carry the current through themselves.
  The voltage they drop is taken from the circuit, so their impedance should
  be *low*.

A Joulescope does both: it measures voltage in parallel and current in
series.  The first part of this page explains the impedance of probes and
instruments.  The second part explains what loading does to low-power
circuits and energy measurements.


(theory-loading-impedance)=

## Input impedance is not just a resistance

Instrument datasheets usually state the input impedance as a resistance in
parallel with a capacitance, such as 10 MΩ ∥ 10 pF.  The connection to the
circuit also adds the inductance of the ground lead, as shown in
{numref}`theory-loading-model-figure`.

```{figure} media/theory_loading_model.svg
:name: theory-loading-model-figure
:alt: Circuit under test connected to a probe and instrument modeled as a resistance in parallel with a capacitance, with an inductive ground lead

A probe and instrument load the circuit with their input resistance and
capacitance, connected through the inductance of the ground lead.
```

The resistance matters at DC and low frequencies.  The capacitance matters
at high frequencies, because its impedance falls as frequency rises:

```{math}
X_C = \frac{1}{2 \pi f C}
```

| Frequency | Impedance of 10 pF |
|---|---:|
| 1 kHz | 16 MΩ |
| 1 MHz | 16 kΩ |
| 100 MHz | 160 Ω |

So a "10 MΩ" probe is a 10 MΩ load only at low frequencies.  On a 1 MHz
signal it loads the circuit like a 16 kΩ impedance, and on the fast edge of a
digital signal it loads it even more.
{numref}`theory-loading-impedance-figure` shows the input impedance of
typical probes over frequency.

```{figure} media/theory_loading_impedance.svg
:name: theory-loading-impedance-figure
:alt: Log-log plot of input impedance versus frequency for 1x passive, 10x passive, active and Z0 probes

Input impedance versus frequency for simple R ∥ C models of typical probes.
Each falls once its capacitance dominates its resistance.
```


(theory-loading-probe-types)=

## Probe types

1x passive probe
: A shielded cable straight to the instrument's 1 MΩ input.  It adds the
  cable's capacitance to the input capacitance, often 50 pF to over 100 pF
  in total, which limits its bandwidth to a few MHz and loads fast signals
  heavily.  Its advantage is full sensitivity for small signals.

10x passive probe
: The most common oscilloscope probe.  A 9 MΩ resistor in the probe tip
  forms a 10:1 divider with the instrument's 1 MΩ input, for a 10 MΩ load.
  A capacitor across the tip resistor, together with an adjustable capacitor
  at the probe head or the connector, matches the cable and input
  capacitance, so that the divider ratio is the same at every frequency.
  Adjust this *compensation* with the oscilloscope's square-wave calibration
  output until the square wave has flat tops, with neither rounded nor
  peaked corners.  A typical 10x probe loads the circuit with about 10 pF.
  The cost is a tenfold loss of sensitivity.

Low-impedance (Z0) passive probe
: A resistor in the probe tip, such as 450 Ω or 950 Ω, drives the
  instrument's 50 Ω input through a matched 50 Ω cable, for a 10:1 or 20:1
  divider.  The resistance is low, 500 Ω or 1 kΩ, but the capacitance is
  only a few tenths of a pF, so the impedance stays nearly constant to beyond
  1 GHz.  It is ideal for fast signals at low-impedance points, such
  as 50 Ω RF lines and strong digital drivers.  It is a poor choice wherever
  a 500 Ω or 1 kΩ load to ground would change the circuit.  On a 3.3 V
  signal, a 500 Ω probe draws 6.6 mA, thousands of times the sleep current
  of a typical low-power product.

Active probe
: An amplifier in the probe tip presents a high resistance with very low
  capacitance, often under 1 pF.  Active probes combine low loading with
  high bandwidth.  They cost more, need power from the instrument, and
  accept a limited input voltage range.

Differential probe
: Measures the voltage between two points, neither of which needs to be
  ground.  Use one to measure across a shunt resistor or another floating
  component without connecting the oscilloscope's ground to the circuit.
  See {ref}`low-power-measuring-options`.

Current probe
: Clamps around a wire and measures current through its magnetic field,
  with no series connection.  Current probes rarely resolve the microamp
  currents of low-power circuits; see {ref}`low-power-measuring-how`.


(theory-loading-ground-lead)=

## Ground leads

The ground lead completes the circuit through the probe.  A long ground clip
is an inductor, roughly 1 nH per mm of length.  A 15 cm ground lead adds
about 150 nH, which resonates with 10 pF of probe capacitance near 130 MHz.
Fast edges excite that resonance, and the measurement shows ringing and
overshoot that the circuit does not have.  The ground lead loop also picks
up magnetic fields, like the loops described in {doc}`noise`.

For fast signals, replace the ground clip with the short spring tip supplied
with most probes, and connect it to a ground right next to the signal.  The
ground lead also connects the circuit's ground to the instrument's ground,
which can form a ground loop; see {doc}`ground_loops`.


(theory-loading-source)=

## Probing a source with resistance

The circuit you probe has its own source resistance, such as the output
resistance of a driver or the resistors of a divider.  Together with the
probe capacitance, it forms a low-pass filter with bandwidth
{math}`f_c = 1/(2 \pi R C)`.  A 10 kΩ source with 10 pF of probe
capacitance has a time constant of 100 ns and a bandwidth of 1.6 MHz, no
matter how fast the oscilloscope is.  The measurement shows slower edges
than the circuit has, and the circuit itself slows down while you probe it.
This is the same RC filter that limits current measurements; see
{ref}`theory-bandwidth-system`.


(theory-loading-low-power)=

## Loading in low-power circuits

Low-power designs use high resistances, weak drivers and slow clocks to save
energy.  These are exactly the circuits that loading affects the most.


(theory-loading-high-impedance)=

### High-impedance nodes

To save current, low-power circuits often use resistors of 1 MΩ or more,
for example in a divider that lets the ADC measure the battery voltage.  A
probe in parallel with such a resistor changes the voltage you want to see.

For example, a divider made of two 10 MΩ resistors halves a 4.2 V battery to
2.1 V.  A 10 MΩ probe across the lower resistor puts 5 MΩ in its place, and
the voltage drops to 1.4 V, a third lower.  The ADC reading changes by the
same amount, so the firmware reads 2.8 V instead of 4.2 V, an empty battery,
while you probe it.

The probe also draws current from the circuit, which changes the current
you measure.  See {doc}`leakage` for the current that common instrument
inputs draw.


(theory-loading-capacitive)=

### Capacitive loading costs energy

Every time a signal rises, the driver charges the probe capacitance from the
supply.  Each full cycle of a signal that switches between 0 and *V* draws
an energy of *CV*² from the supply, and an average current of:

```{math}
I = C \, V \, f
```

A 10 pF probe on a 3.3 V signal that switches at 1 kHz adds 33 nA.  On a
1 MHz SPI clock it adds 33 µA, which can exceed the entire sleep budget of a
low-power product.  The added current is real.  When the driver is powered
through the Joulescope, the Joulescope measures it as part of the target's
consumption.

Probe capacitance also slows edges driven through high resistances.  The
10% to 90% rise time is 2.2 *RC*.  With a 1 MΩ pull-up, a 10 pF probe
stretches the rise time to 22 µs, and a 100 pF 1x probe to 220 µs.  A slow
edge spends more time between logic levels, which increases the current in
the input that receives it, and can delay or break communication.


(theory-loading-oscillators)=

### Oscillators

Low-power products often keep time with a 32.768 kHz crystal.  The crystal
oscillates at its rated frequency only with the load capacitance specified
in its datasheet, often 6 pF to 12.5 pF.  A probe on either crystal pin adds
its own capacitance, which shifts the frequency or stops the oscillator
completely.  A target that misbehaves only while you probe its crystal is a
common symptom.  To observe the clock, probe a buffered clock output
instead, such as a microcontroller clock output pin, or use an active probe.


(theory-loading-series)=

### Ammeters are series impedance

An ammeter must carry the current it measures, so it inserts a resistance in
series with the circuit.  A shunt ammeter, including a Joulescope, measures
the voltage across a shunt resistor.  That voltage, plus the drop across the
wires, fuses and connectors, is the burden voltage; see
{ref}`low-power-measuring-concerns`.  If the burden voltage is too large when
the target draws a burst of current, the target can brown out and reset.

The shunt resistance also forms a low-pass filter with the target's supply
capacitance, which limits how fast the measured current can change; see
{ref}`theory-bandwidth-system`.

A shunt ammeter trades these two effects against resolution.  A large shunt
resistance resolves small currents but drops too much voltage at large
currents.  A Joulescope autoranges, switching to a lower shunt resistance
within about 1 µs as the current rises, so the burden voltage stays small
across its whole range.  Each instrument's datasheet lists the shunt
resistance of each current range; see {doc}`/products/index`.


(theory-loading-joulescope)=

### The Joulescope's own inputs

The Joulescope voltage inputs have very high input impedance, so they draw
far less current than the 1 MΩ or 10 MΩ inputs of most oscilloscopes and
multimeters.  The general purpose inputs (GPI) have very low input leakage,
but they still add the input capacitance of a logic input, and they connect
the target's ground to the computer's ground.  See
{ref}`theory-leakage-joulescope`.


(theory-loading-guidance)=

## Reducing loading

* Probe low-impedance points, such as driver outputs, rather than
  high-resistance nodes, dividers and crystal pins.
* Use a 10x or active probe for fast signals.  Use a 1x probe only when you
  need its sensitivity for small, slow signals.
* Compensate 10x probes before use.
* Keep the ground connection as short as possible.  Use the spring tip for
  fast edges.
* Disconnect probes, logic analyzers and debuggers before you measure sleep
  current.
* Measure with and without the probe connected.  If the result changes, the
  probe is loading the circuit.
* Measure voltage with a separate pair of wires at the target, a Kelvin
  connection, so that the current in the supply wires does not add to the
  voltage you measure.
