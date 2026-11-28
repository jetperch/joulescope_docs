# SPDX-FileCopyrightText: 2026 Jetperch LLC
# SPDX-License-Identifier: Apache-2.0

"""Compute the charge budget example and draw its figure.

The example is the one in source/low_power/low_power_energy_budget.xlsx, from
the 2020 Embedded Online Conference talk.  This script prints every number
that source/low_power/energy_budget.md and optimizing.md quote, so the pages
can be checked against it.

Usage: python scripts/low_power_figures.py

Needs matplotlib, which is not a docs build dependency.  The figure is
committed, so run this only when it changes.
"""

import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from diagram_util import ROOT, BLUE


MEDIA = os.path.join(ROOT, 'source', 'low_power', 'media')
MODES = ['Detect', 'Active/RF', 'Sleep']
COMPONENTS = {            # µA in each mode
    'Microcontroller': [20000, 25000, 10],
    'Radio':           [10, 20000, 10],
    'Accelerometer':   [500, 500, 20],
    'Gyroscope':       [5000, 5000, 1.5],
    'ISR pull-up':     [18, 18, 0],
    'LDO':             [1.5, 1.5, 1.5],
    'LED':             [10000, 10000, 0],
}
DURATION = [0.2, 5.0]     # s per event, Detect and Active/RF
RATE = [10, 2]            # events per hour
CAPACITY = 1000           # mAh
TARGET = 180              # days


def budget(components=COMPONENTS, duration=DURATION):
    """Return (mode currents, duty cycles, average currents) in µA and fractions."""
    mode_i = [sum(c[k] for c in components.values()) for k in range(3)]
    duty = [d * r / 3600 for d, r in zip(duration, RATE)]
    duty.append(1 - sum(duty))
    avg = [i * d for i, d in zip(mode_i, duty)]
    return mode_i, duty, avg


def life_days(avg_ua, capacity_mah=CAPACITY):
    return capacity_mah / (avg_ua / 1000) / 24


def report():
    mode_i, duty, avg = budget()
    total = sum(avg)
    print('Mode current µA:', [round(x, 1) for x in mode_i])
    print('Duty cycle %:   ', [round(100 * x, 4) for x in duty])
    print('Average µA:     ', [round(x, 1) for x in avg])
    print('Share %:        ', [round(100 * x / total, 1) for x in avg])
    print(f'Total {total:.1f} µA, life {life_days(total):.1f} days')
    for derate in (0.8,):
        print(f'Derated {derate:.0%}: {life_days(total, CAPACITY * derate):.1f} days')

    no_led = {k: v for k, v in COMPONENTS.items() if k != 'LED'}
    t = sum(budget(no_led)[2])
    print(f'No LED: {t:.1f} µA, saves {100 * (1 - t / total):.1f} %, '
          f'{life_days(t):.1f} days, derated {life_days(t, 0.8 * CAPACITY):.1f} days')
    t = sum(budget(duration=[DURATION[0], DURATION[1] / 2])[2])
    print(f'Half RF time: {t:.1f} µA, saves {100 * (1 - t / total):.1f} %, '
          f'{life_days(t):.1f} days, derated {life_days(t, 0.8 * CAPACITY):.1f} days')
    accel = dict(COMPONENTS, Accelerometer=[500, 500, 2])
    t = sum(budget(accel)[2])
    print(f'Accelerometer sleep 2 µA: {t:.1f} µA, saves {100 * (1 - t / total):.1f} %')
    return avg


def figure(avg):
    total = sum(avg)
    fig, ax = plt.subplots(figsize=(6.0, 1.9))
    y = list(range(len(MODES)))[::-1]
    ax.barh(y, avg, height=0.55, color=BLUE)
    for yi, a in zip(y, avg):
        ax.text(a + 3, yi, f'{a:.1f} µA  ({100 * a / total:.0f} %)', va='center', fontsize=9)
    ax.set_yticks(y, MODES)
    ax.set_xlim(0, 230)
    ax.set_xlabel('Average current (µA)')
    ax.tick_params(axis='y', length=0)
    ax.grid(axis='x', color='0.88', linewidth=0.8)
    ax.set_axisbelow(True)
    fig.tight_layout()
    os.makedirs(MEDIA, exist_ok=True)
    fig.savefig(os.path.join(MEDIA, 'low_power_budget_modes.svg'))


if __name__ == '__main__':
    figure(report())
