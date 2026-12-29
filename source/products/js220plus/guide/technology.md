---
created: 2024-03-05
description: >-
  The hardware changes that give the JS220+ nanoamp accuracy: guard traces,
  a lower-leakage range MOSFET and a redesigned analog front end.
---

(js220plus-technology)=

# Technology

The JS220+ leverages new components and techniques to achieve nanoamp
accuracy. The improvements include:

- Improved guard traces for reduced leakage.

- Replaced the 18 µA current range selection MOSFET with one with lower
  gate-source leakage.

- Redesigned analog front end for lower input bias current and better
  temperature stability.

- Redesigned anti-aliasing filter for improved temperature stability.

- Redesigned ADC reference and level shift for improved temperature stability.

- Redesigned voltage ESD solution, dramatically reducing leakage currents.

- Migrated to Rogers 4003C PCB material for both the main PCB and front panel
  PCB. Rogers 4003C has 1000x higher resistivity than FR4 for significantly
  reduced current leakage.

![JS220+ front panel with safety banana jacks](media/js220plus_image6.jpeg)

![JS220+ back panel with GPIO, USB and trigger connectors](media/js220plus_image7.jpeg)
