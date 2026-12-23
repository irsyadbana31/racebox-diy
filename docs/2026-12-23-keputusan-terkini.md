# Keputusan Terkini RaceBox DIY — 23 Des 2026

Dokumen ini menggantikan klaim status lama di README/spec bila bertentangan.
Skematik v3 + BOM v2 di repo adalah **draft teraudit sebagian, belum siap
layout/order** sampai perbaikan di bawah diterapkan dan diverifikasi ulang.

## Keputusan terkunci

| Item | Keputusan |
|---|---|
| MCU | ESP32-S3-WROOM-1-N16R8 (C2913202), **DNP + hand-solder castellated**, pin map asli dipertahankan. EPAD opsional. |
| GNSS | u-blox NEO-M9N-00B, 25 Hz, 4 konstelasi. |
| IMU | **ICM-42607-M** (bukan ICM-42688-P, bukan ICM-45686). LCSC code + footprint/pinout wajib diverifikasi dari datasheet sebelum BOM final. |
| Fuel gauge | MAX17048 dipertahankan (divider ADC ditolak). |
| Antena | **QUESCAN QU1712B GPS** dipilih user 23 Des 2026: 1505–1606 MHz, GPS L1 / GLONASS L1 / Galileo E1 / BeiDou B1 / QZSS L1, gain patch 4 dBi, LNA 30±2 dB, NF ≤1,5 dB, DC 3–6 V ≤40 mA, konektor **SMA-J**, patch 25×25 mm di PCB 28×28 mm, 17 g. |
| Mounting | **Diparkir** — belum diputuskan (sasis/dasbor vs setir). |
| Coupon EPAD S3 | **Diparkir** — spec siap, belum dijalankan. |

## Perubahan skematik wajib (belum ada di v3)

1. **U10 SN74AHCT1G125 pin tertukar**: benar 1=OE, 2=A, 3=GND, 4=Y, 5=VCC.
   v3 menulis 3=A, 2=GND — LED bar mati, GPIO menggerakkan pin GND.
2. **Soft-power**: SW2 hanya ke QON BQ25601 tidak bisa mematikan unit
   (ship mode hanya via bit BATFET_DIS I2C). Tambah jalur SW2 ke GPIO
   (long-press → simpan log → BATFET_DIS) atau load-switch/EN control.
3. **Reverse polarity**: orientasi/analisis Q2 AO4407A salah tanda terhadap
   B_NEG terisolasi; crowbar PTC+SS34 tidak terbukti selamat dari datasheet.
   Desain ulang RPP P-MOS standar (DRN ke baterai, SRC ke beban, gate ke
   B_NEG) + zener gate, atau buktikan crowbar dengan hitungan I²t.
4. **PTC F1 derating**: Ihold 2,5 A @25 °C turun di bawah arus charge
   2,048 A pada 40–60 °C. Naikkan rating atau turunkan arus charge.
5. **NEO-M9N V_USB (pin 7) wajib GND** bila USB tidak dipakai (UBX-19014286).
   Koreksi callout: pin 14=LNA_EN, pin 18/19=SDA/SCL. Sediakan test pad SAFEBOOT_N.
6. **Bias-tee antena QU1712B**: konektor board berubah u.FL/IPEX-1 → **SMA**
   (antena SMA-J). Feed DC 3–6 V ≤40 mA: R1 10 Ω melanggar batas short
   <150 mA (perlu R ≥19–22 Ω rating ≥0,25 W atau active current limit),
   dan drop R harus dihitung agar antena tetap ≥3 V. Gain total
   4+30=34 dB melebihi gain eksternal maks NEO-M9N 30 dB — perlu attenuator
   / verifikasi overload. L4 27 nH SRF dekat band, verifikasi S-parameter
   1561–1606 MHz. C15 100 pF tidak wajib (DC-block internal M9N).
7. **ICM-42607-M**: ganti simbol/footprint/pinout dari ICM-42688-P,
   verifikasi register map + SPI mode dari datasheet 42607-M.
8. **S3 DNP**: tandai U1 DNP di BOM/PnP, footprint castellated hand-solder,
   EPAD opsional sesuai coupon (diparkir).

## Yang harus dikerjakan di EasyEDA GUI

Repo ini tidak memuat proyek EasyEDA (.eprj/.epru), hanya skematik gambar
v3 (PDF/SVG + source renderer) dan blueprint JSON. Perubahan 1–8 di atas
harus diterapkan saat skematik dibangun di EasyEDA Pro, lalu ERC + cek pin
terhadap datasheet + DRC. Renderer skematik repo tidak dijalankan pada
update dokumen ini.

## Status jujur

- Belum layout, belum order.
- Estimasi biaya lama (22 Des 2026) belum termasuk harga antena QU1712B.
- Mounting + coupon diparkir, jangan dijalankan tanpa keputusan user.
