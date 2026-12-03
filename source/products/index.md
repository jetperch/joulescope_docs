(products)=

# Products

Each product has its own section, at `/en/products/<model>/`, with its
user's guide, datasheet and PDFs.

Active products are sold today.  Obsolete products are no longer sold, and
their documentation remains available here.

| Product | Status | Datasheet | User's guide |
|---|---|---|---|
| {doc}`Joulescope JS320 <js320/index>` | Active | {doc}`JS320 datasheet <js320/datasheet>` | {doc}`JS320 user's guide <js320/guide/index>` |
| {doc}`Joulescope JS220 <js220/index>` | Obsolete | {doc}`JS220 datasheet <js220/datasheet>` | {doc}`JS220 user's guide <js220/guide/index>` |
| {doc}`Joulescope JS220+ <js220plus/index>` | Obsolete | {doc}`JS220+ datasheet <js220plus/datasheet>` | {doc}`JS220+ user's guide <js220plus/guide/index>` |
| {doc}`Joulescope JS110 <js110/index>` | Obsolete | {doc}`JS110 datasheet <js110/datasheet>` | {doc}`JS110 user's guide <js110/guide/index>` |

The specification values behind each datasheet are also available as YAML
for tools and LLMs, next to the datasheet.  The JS220+ file contains only
the differences from the JS220 and names it with `inherits: js220`.  See
{doc}`datasheet_format` for the file format.

(products-js320-vs-js220)=

## JS320 compared with the JS220

The JS320 is the third-generation Joulescope, after the JS110 and the
JS220.  It looks similar to the JS220, but its internal design is new.  The
main goal was better accuracy for low-current products: those that sleep at
tens of nanoamps to a few microamps and draw 1 mA or less when active.

| | JS320 | JS220 |
|---|---|---|
| ADC | 24-bit delta-sigma, 18 effective bits | 16-bit SAR, 15 effective bits |
| Internal digital path | 64-bit | 34-bit |
| Analog anti-aliasing filter | 2nd order Bessel, linear phase | 6th order Butterworth |
| Accuracy during current range changes (Enwavify™) | That of any enabled current range | That of the 10 A range |
| On overflow | Tries the predicted current range first | Jumps to the maximum current range |

The JS320 also improves on the JS220 in these ways:

* The offset is stable to about a nanoamp over a day, and it improves in
  every current range.
* Step response overshoot is greatly reduced, so measured peaks better
  represent the real current.
* The voltage terminals leak much less current.
* The sampling clock is five times more accurate, which helps when
  synchronizing several instruments.
* Factory calibration is more accurate.
* The instrument consumes less power, so it heats itself less.
* FPGA firmware updates are more reliable, error conditions and host
  communication problems are handled better, and the USB buffers are twice
  as large.

For the reasons behind these changes, see
{ref}`Analog-to-digital conversion <js320-adc>`,
{ref}`Offset stability <js320-offset-stability>`,
{ref}`Autoranging in each Joulescope model <js320-autoranging-models>` and
{ref}`Filters and Frequency Response <js320-filters-and-frequency-response>`
in the JS320 user's guide.  For the specification values, compare the
{doc}`JS320 datasheet <js320/datasheet>` with the
{doc}`JS220 datasheet <js220/datasheet>`.

The JS220 remains an excellent instrument for products that draw more
current.

```{toctree}
:hidden:

JS320 <js320/index>
JS220 <js220/index>
JS220+ <js220plus/index>
JS110 <js110/index>
Datasheet YAML format <datasheet_format>
```
