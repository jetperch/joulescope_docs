# Guide import review

Status: OPEN, maintainer questions only.  Items found while converting the
Word guides in `import/` to MyST (2026-10-24).  "Kept" means the published
text was preserved; "Changed" means the conversion changed it.

Re-checked against `source/` on 2026-11-29 with Matt.  All decisions are
made and applied except the questions below, which need product, regulatory
or vendor knowledge.  Once they are answered, move this plan to
`completed/`.


## Open questions

JS220 and JS220+:

1. `js220/guide/theory.md`: line 27 says the FPGA applies the calibration,
   and the voltmeter section says the host software applies it.  Which is
   right for the JS220?
2. `js220/guide/front_panel.md` and `overview.md` say the JS220 comes
   standard with a banana jack front panel, but the box contents list the
   binding post front panel.  (The JS220+ correctly has safety banana jacks.)
3. `js220/_specifications.md` and `js220plus/_specifications.md`: "3 V RMS/m"
   field strength; the usual unit is 3 V/m.  The JS220+ fragment also says
   "the JS220" in the RF paragraphs.
4. `js220/guide/compliance.md`: Directive 2004/108/EC was superseded by
   2014/30/EU.  Check against the declaration of conformity.
5. `js220/guide/theory.md`: "increase the minimum current range that may be
   affected by the higher input impedance" is unclear; "Many contemporary
   devices have input impedances of 1 MΩ" probably means test instruments.
6. `js220plus/guide/introduction.md`: "low-measurement instruments" probably
   means "low-current measurement instruments"; the "±1 nanoamp accuracy"
   claim holds only after trim calibration (YAML: 3 nA offset, ±1.0 nA with
   trim).
7. `js220_datasheet.yaml`: two rows named "Sampling frequency"; the second is
   the frequency accuracy (renamed for the JS320 and JS110).

JS110:

8. `js110/guide/compliance.md`: the FCC "Operation of this equipment in a
   residential area" sentence appears twice.  Delete the second copy?
9. `js110/guide/host_software.md`: line ~78 "The first view allows you to
   control" (probably the toolbar); **Clear Accumulators** vs **Clear
   Energy** for the same menu item.
10. `js110/guide/troubleshooting.md`: "the positive measurement limit is about
    five times the negative limit" for the same current range.  Confirm.
11. `js110/guide/typical_behavior.md`: references `step_2A.png` and
    `step_autorange.png` by their old file names.
12. `js110/guide/_in_the_box.md`: host computer requirements ("last five
    years", 500 MB / 1 GB) are stale; link to supported platforms instead?
13. `js110/guide/theory.md`: charge is written "C = ∫ I dt"; Q is usual.

All guides:

14. Maintenance: "Tra-Cal, located in Maryland" links to nscainc.com, and
    "ISO 17025:2017" should probably read "ISO/IEC 17025:2017".  Confirm the
    calibration provider.
15. GPIO (JS320, JS220): the compatible cable housing is now Molex C-Grid III
    90142-0010 (the original left the part number blank).  This was derived
    from distributor data for the 219658-1103 cable (C-Grid III female to
    female); molex.com was unreachable, so confirm against the Molex drawing.
16. The Ω character: the JS220 and JS110 guides now use U+03A9.  The JS320
    guide and YAML still use U+2126 (Ohm sign) in places.  Normalize?


## Decisions (2026-11-29)

* **License.**  The datasheet YAML is CC-BY-4.0 (SPDX line in each file,
  noted in `doc/datasheet_format.md` and on the Disclaimers page).  The guide
  prose and images stay all rights reserved.
* **Guide revisions.**  The online guides start new revisions: JS220, JS220+
  and JS110 2.0, JS320 2.1.
* **UI guide.**  The JS320 is listed with the JS220 and JS110; `i18n.md` no
  longer cites UI 1.1 / 1.1.11; the OpenGL setting points to the Settings
  widget.  The change log keeps its history.
* **CREDITS links** keep htmlpreview, now over https on the `main` branch.
  The JS110 udev rules link points to joulescope_driver `main`, as in the
  shared installation page.
* **10 A pulses.**  The JS320 and JS220 key features now match the YAML
  (< 50 ms, < 3 A average).  The JS320 Fuse chapter documents the fast trip:
  any sample at or above 10.3 A in a 61 µs window trips every enabled fuse
  after 32 windows, about 2 ms.  The JS110 YAML gives < 10 ms, so its key
  features keep 10 ms; its continuous range is now -1.5 A to 3 A.
* **Filter order.**  The JS320 filter is 2nd order (confirmed).
* **Validation spreadsheets.**  The JS320 and JS220 screenshots (identical,
  with a 0.00 "Expected Accuracy" on the 10 A range) are removed; the
  download link remains.  The preliminary steps now use the current UI.
* **Isolation part** "TLP2361(TPL,E" is kept as published.
* **Warranty claims** go to support@joulescope.com with a link to Contact.
* **Stale software wording** (JS220, JS110): joulescope_driver replaces the
  "pyjoulescope driver", Qt/PySide6 replaces QT/PySide2, macOS replaces Mac
  OS X, and "UI 1.0 or newer" is gone.  "UI 1.0.40 and later includes offset
  trim" stays as a feature history note.
* **JS220+ ordering** says the product is obsolete and points to the JS320.
* **YAML wins** where the prose contradicted it: JS220 filter bandwidth
  typical 310 kHz (rounded "300 kHz" elsewhere is within 280-350 kHz and
  kept); JS220 V± within ±14.5 V of I+; JS110 GPIO 1.8 V to VUSB - 0.2 V;
  JS110 typical burden 28 mV below 1 A; JS110 IN voltage -1 V to 15 V.


## Prose errata review, JS220, JS220+ and JS110 (2026-11-29)

Done as for the JS320 and UI guides.  Changed: number-unit spacing, the Ω
character, bold markup split across arrows or punctuation, pandoc math in
the JS110 theory equations, and typos and grammar ("low-cost of" → "low cost
of", "connecter", "inconsistences", "off by up ±0.25 nA" → "up to", "Mac OS"
→ "macOS", "15 V current range" → "voltage range", and others).  The front
panel replacement steps said "screws of the existing front panel" in the
last step; now "new front panel".  The open items are listed above.


## Earlier record (2026-10-24 to 2026-11-19)

Across all guides:

* Publisher address: Rockville, on the shared Contact and Disclaimers pages.
* "Most up-to-date version" link: `https://docs.joulescope.com/`.
* Section numbers: the Word "Table of contents" chapter is gone, so every
  chapter number is lower than in the PDF.  The JS320 overview chapters (1-3
  in the PDF) are merged into one "Overview" chapter.
* One shared Glossary, Contact and Disclaimers page replaces the per-guide
  "User's guide information"; each guide's change log is its own chapter.
  The Disclaimers copyright notice is scoped to the user's guides and
  datasheets, so it does not claim the Apache-2.0 software documentation.
  Datasheet PDFs (Sphinx "howto" class) get no appendices.
* OS and Python versions appear only in Getting Started → Installing the
  Joulescope UI → Supported platforms.  The JS110 Windows 7 WinUSB
  installation steps were replaced by a link there.
* One quick start for all instruments, `getting_started/_first_steps.md`;
  the JS110 has a short own quick start.
* Inline fuse icons and toolbar SVGs got a `viewBox` (24 px); the WEEE
  symbols render about 60 px tall; the JS220 guide's images got alt text.

JS320:

* Kept: Key benefits "2 million times per second" became "1 million"; the
  General specifications give 1000000 sps per channel.
* Changed: Voltage "Guaranteed" values gained the V unit (also JS220,
  JS220+); the second "Sampling frequency" row is "Sampling frequency
  accuracy" (also JS110); "CMMR" → "CMRR"; multi-line table labels joined;
  typos "active" → "activate", "coloumb" → "coulomb" (also JS220).
* `theory.md` image25 was a JS220 screenshot; replaced 2026-11-07.
* The isolation component table and host software repository table were
  rebuilt from the PDF.

Joulescope UI:

* `plugins.md` includes `docs/plugin.md` from pyjoulescope_ui;
  `meet_ui.md` says **Accrue**; the sample rate is 1,000,000 (JS320) or
  2,000,000 (JS110, JS220) samples per second.
* Typos fixed: "coulombs I", "the SI standard prefixes", "adjust", split
  bold "marke**rs", "as need", "graphics drive", "coloumb", "a one or more",
  "merchantability of fitness", change log "i8n".

JS220, JS220+ and JS110 datasheets:

* Every rendered datasheet cell was compared with the PDF text, and the
  JS220+ merged tables row by row.  The JS220+ YAML removes and re-adds the
  JS220 current ranges to keep the published row order after the new
  "10 A (≤ 2 A)" row.  The JS110 published min "4.4V" repeated the unit.
