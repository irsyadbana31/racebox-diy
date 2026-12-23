# BOM v3 — Perubahan dari BOM v2 (23 Des 2026)

BOM v2 (`racebox-diy-bom-v2.csv`) belum final. Perubahan wajib:

| Designator | v2 | v3 |
|---|---|---|
| U1 | ESP32-S3-WROOM-1-N16R8 C2913202, SMT | Sama, **DNP + hand-solder**, keluarkan dari PnP SMT |
| U5 | ICM-42688-P C1850418 LGA-14 | **ICM-42607-M**, LCSC/footprint TBD verifikasi datasheet |
| J2 | IPEX-1 / u.FL C47986640 | **SMA** (antena QUESCAN QU1712B SMA-J), part TBD |
| Antena | tidak ada di BOM | QUESCAN QU1712B, pembelian terpisah, DC 3–6 V ≤40 mA |
| R1 | 10 Ω 0402 | ≥22 Ω rating ≥0,25 W atau active current limit (bias-tee) |
| U3 | MAX17048G+T10 C2682616 | Tetap |
| U4 | NEO-M9N-00B C5119087 | Tetap; V_USB pin 7 ke GND di skematik |

Jangan order dari BOM v2. BOM v3 final dibuat sesudah skematik EasyEDA
diperbaiki dan LCSC ICM-42607-M + konektor SMA terverifikasi live.
