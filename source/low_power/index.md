---
description: >-
  How to develop battery-powered and energy-efficient products: design for low
  power, budget energy and charge, estimate battery life, measure consumption
  and optimize.
---

(low-power)=

# Low-power design

No customer wants to change or recharge batteries.  Battery life is a
feature, often the one customers notice first, and it competes with every
other feature for the same energy.  Phones, wearables, toys, remote
controls and Internet of Things (IoT) sensors all live within a battery's
capacity.  Mains-powered products care too, to meet energy regulations and
reduce operating cost.

These pages describe a process that works for a first low-power product and
for the hundredth:

1. **Design** for low power from the start.  Decide the operating modes,
   choose components for their sleep current as well as their active
   current, and decide whether to budget energy or charge.
2. **Budget** the energy or charge that each mode consumes, and balance it
   against the battery to estimate battery life before you have hardware.
3. **Measure** the real consumption as soon as you have hardware, and keep
   measuring as the design changes.
4. **Optimize** where the measurements show the energy goes, one change at
   a time.

Low power consumption does not just happen.  Adding it late in a project,
after the components are chosen and the software is written, causes
redesigns and delays.  Each step feeds the next, and the measurements feed
back into the budget.

{doc}`design`
: Operating modes, requirements, component selection, back-powering,
  firmware configuration, and whether to design for energy or for charge.

{doc}`energy_budget`
: Build a consumption budget per mode, derate the battery, and estimate
  battery life, with a worked example and a spreadsheet to download.

{doc}`measuring`
: What makes current hard to measure, the instruments that can do it, and
  how to set up a measurement you can trust.

{doc}`optimizing`
: Where products waste energy, from the microcontroller and firmware to pull-up
  resistors, LEDs and solder flux, and how to decide what is worth fixing.

The electrical quantities used throughout, such as charge, energy and
power, are defined in the {doc}`/glossary`.


(low-power-talk)=

## The original talk

These pages started as the talk "You've Got the Power.  Manage it Wisely."
by Matt Liberty at the Embedded Online Conference in May 2020.  View the
[video](https://download.joulescope.com/conferences/2020/eoc2020/eoc2020_liberty_power.mp4)
and download the
[slides](https://download.joulescope.com/conferences/2020/eoc2020/eoc2020_liberty_power.pdf).

To hear about new articles, follow the [feed](site:feed.xml) in a feed
reader or sign up for the {doc}`newsletter </newsletter/index>`.

```{toctree}
:hidden:

design
energy_budget
measuring
optimizing
```
