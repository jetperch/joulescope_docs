(theory)=

# Theory

These pages explain measurement concepts that apply to every Joulescope, and
to most other test instruments.  They answer common questions about why a
measurement looks the way it does.  For how a specific instrument works, see
the Theory of operation chapter in its user's guide, available from
{doc}`/products/index`.  For how to design, budget, measure and optimize a
battery-powered product, see {doc}`/low_power/index`.

{doc}`bandwidth`
: Why the same event shows a different peak at different sample rates, and
  how the instrument and your circuit each limit what you can see.

{doc}`leakage`
: How current through connected equipment, such as debuggers and logic
  analyzers, changes your sleep current measurements.

{doc}`ground_loops`
: How ground connections between equipment cause noise, ground voltage
  differences and current that bypasses the Joulescope.

{doc}`efficiency`
: How to measure power converter efficiency with two Joulescopes, without
  the instruments' burden voltage affecting the result.

{doc}`noise`
: Where noise in current measurements comes from, and how to reduce it with
  bandwidth, wiring, star grounding and a quiet power supply.

{doc}`loading`
: How probes and instruments change the circuit they measure, from probe
  impedance and ground leads to the effects on low-power circuits.

{doc}`charge_injection`
: Why switching a MOSFET injects charge, how it affects autoranging, and how
  Joulescope instruments minimize it.

To hear about new articles, follow the [feed](site:feed.xml) in a feed
reader or sign up for the {doc}`newsletter </newsletter/index>`.

```{toctree}
:hidden:

bandwidth
leakage
ground_loops
efficiency
noise
loading
charge_injection
```
