# SPDX-FileCopyrightText: 2026 Jetperch LLC
# SPDX-License-Identifier: Apache-2.0

"""Generate the figures for source/theory/charge_injection.md.

Both figures are illustrative, not measurements of a specific MOSFET.

Usage: python scripts/theory_charge_injection_figures.py

Needs numpy and matplotlib, which are not docs build dependencies.  The
figures are committed, so run this only when they change.
"""

import os
import numpy as np
import matplotlib.pyplot as plt
from diagram_util import save, THEORY_MEDIA as MEDIA, BLUE, RED, GRAY


plt.rcParams.update({
    'axes.spines.top': False,
    'axes.spines.right': False,
})

# Illustrative gate charge curve
Q_GS = 1.0      # nC to reach the plateau
Q_GD = 1.5      # nC across the Miller plateau
Q_G = 4.0       # nC total at the drive voltage
V_GP = 3.0      # V, plateau voltage
V_DRIVE = 5.0   # V, gate drive voltage


def fig_gate_charge():
    q = [0, Q_GS, Q_GS + Q_GD, Q_G]
    v = [0, V_GP, V_GP, V_DRIVE]
    fig, ax = plt.subplots(figsize=(6.0, 3.2))
    ax.plot(q, v, color=BLUE, linewidth=2)
    ax.set_xlim(0, 4.4)
    ax.set_ylim(0, 6.0)
    ax.set_xlabel('Gate charge')
    ax.set_ylabel('Gate voltage')
    ax.set_xticks([Q_GS, Q_GS + Q_GD, Q_G], ['$Q_{GS}$', '$Q_{GS} + Q_{GD}$', '$Q_G$'])
    ax.set_yticks([V_GP, V_DRIVE], ['$V_{plateau}$', '$V_{drive}$'])
    ax.grid(True, color='0.9', linewidth=0.8)
    ax.annotate('Miller plateau:\n$C_{GD}$ charges', xy=(Q_GS + Q_GD / 2, V_GP),
                xytext=(Q_GS + Q_GD / 2, 1.3), ha='center', fontsize=9, color=GRAY,
                arrowprops=dict(arrowstyle='-|>', color=GRAY))
    ax.text(0.55, 2.0, '$C_{GS} + C_{GD}$\ncharge', fontsize=9, color=GRAY, ha='right')
    fig.tight_layout()
    save(fig, os.path.join(MEDIA, 'theory_charge_injection_gate_charge.svg'))


def fig_injection():
    t = np.linspace(-50, 350, 2000)          # ns
    tau = 30.0                              # ns, gate RC time constant
    vg = np.where(t < 0, 0.0, V_DRIVE * (1 - np.exp(-np.clip(t, 0, None) / tau)))
    c_couple = 2e-12                        # F, illustrative coupling capacitance
    dvdt = np.gradient(vg, t * 1e-9)        # V/s
    i = c_couple * dvdt * 1e6               # µA
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6.0, 3.8), sharex=True)
    ax1.plot(t, vg, color=BLUE, linewidth=2)
    ax1.set_ylabel('Gate (V)')
    ax1.set_ylim(-0.3, 6)
    ax2.plot(t, i, color=RED, linewidth=2)
    ax2.fill_between(t, 0, i, color=RED, alpha=0.15)
    ax2.set_ylabel('Injected\ncurrent (µA)')
    ax2.set_xlabel('Time (ns)')
    q_pc = c_couple * V_DRIVE * 1e12
    ax2.text(120, i.max() * 0.55, f'area = charge = $C \\, \\Delta V$ = {q_pc:.0f} pC',
             fontsize=9, color=RED)
    for ax in (ax1, ax2):
        ax.grid(True, color='0.9', linewidth=0.8)
    ax2.set_xlim(t[0], t[-1])
    fig.tight_layout()
    save(fig, os.path.join(MEDIA, 'theory_charge_injection_pulse.svg'))


if __name__ == '__main__':
    fig_gate_charge()
    fig_injection()
