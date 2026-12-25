# python-qrcode (qr cli) — behavioral pass

**Verdict**: behavioral pass — generated QR PNG files **bit-identical** vs oracle (same md5, real
1-bit grayscale PNG output). Closure is one pure package + pypng (pure); PIL is optional and never
needed for the PNG path.

**ROI**: 3.3MB binary — the single-file distribution story for a 5k-star utility whose install
instructions are otherwise pip-only.
