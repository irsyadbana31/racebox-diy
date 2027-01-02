# Checklist Checkout JLCPCB — RaceBox Phase 5.6

**Produksi ditahan sampai tinjauan visual pemilik, pemeriksaan stencil, alokasi U8 dan uji termal selesai.**

[Berkas dan hasil pemeriksaan](../hardware/output/pcb1-phase5.6-perimeter-20270102/REVIEW.md) · [Kontrak](../hardware/interface-contract.json)

Hasil setelah buka ulang dari EasyEDA menunjukkan DRC 0/0, ERC 0 kesalahan dan 1 peringatan F1, serta 0 via pada pad SMT.

## 1. Verifikasi berkas

- [ ] **Gerber_PCB1.zip** — Cocokkan SHA-256 dengan manifest.json dan periksa keempat lapisan beserta berkas bor.
- [ ] **bom_jlc_smt_only.csv** — 57 nomor komponen unik untuk 146 penempatan SMT.
- [ ] **smt-cpl.csv** — 146 posisi di sisi atas. Gunakan cpl.csv hanya sebagai acuan lengkap untuk 157 referensi.

## 2. Fabrikasi PCB

- [ ] **Empat lapisan, 132 × 68 mm** — Periksa takikan antena U1 di X 24,5–44,5 dan Y 62,3–68,0 mm dengan radius 1,35 mm.
- [ ] **Tebal 1,6 mm dan stackup JLC04161H-3313** — Konfirmasi kontrol impedansi untuk GNSS dan USB serta ketersediaan stackup pada layanan Economic.
- [ ] **Tembaga luar 1 oz dan dalam 0,5 oz** — Konfirmasi dengan pabrik sebelum produksi.
- [ ] **914 via, termasuk 532 via grid GND** — Periksa 5 via di luar pad U2 dan 8 di luar pad U6. Kedua pad termal bebas via. POFV tidak diperlukan.
- [ ] **Target HASL** — Konfirmasi jenis HASL, warna hijau, dan opsi penghapusan nomor pesanan. Nama footprint TP2 masih memuat ENIG.

## 3. Perakitan SMT

- [ ] **Economic PCBA, SMT hanya di sisi atas** — Verifikasi kompatibilitas seluruh BOM dan persetujuan pabrik untuk konfigurasi ini.
- [ ] **Periksa stencil F1, U2 dan U6** — Periksa tiga fidusial dan posisi lubang perkakas bersama pabrik.

## 4. Pemeriksaan komponen

- [ ] **Periksa BOM dan alokasi U8** — R9, R10 dan R46 menggunakan C25879, 2,2 kΩ. Konfirmasi ketersediaan U8 C919459.
- [ ] **Periksa D7 dan D10–D19** — C461221, sebanyak 11 komponen. Periksa U4 C49652916 dan U5 C22461202.
- [ ] **Periksa orientasi dan polaritas** — Periksa pin 1 IC, C1/C2, dioda dan LED1–LED5 pada penampil penempatan.
- [ ] **Uji termal U2 dan U6 sebelum rilis** — Via perimeter terhubung ke empat lapisan GND. Verifikasi kontak dan tekanan pad termal silikon ke dinding belakang serta suhu saat berbeban. ICHG standar 1,0 A, maksimum 1,5 A hanya di ruangan sejuk. Pengisian 2,0 A dilarang.

## 5. Pemasangan manual

- [ ] **U1 · ESP32-S3-WROOM-1-N16R8** — Bawah, (34,5 / 52,5) mm, 180°. Periksa posisi antena terhadap takikan.
- [ ] **J5 · BH-21700-B1BJ001** — Bawah, (70 / 26,37) mm, 0°. Periksa polaritas sel.
- [ ] **BT1 · CR1220-A1** — Bawah, (70 / 52) mm, 0°. Lihat pilihan sel di manual-bom.csv.
- [ ] **J2 · KH-SMA-KE8-G** — Atas, (112,5 / 65,2) mm, 0°.
- [ ] **J6 · Header MSP3520** — Atas, (19 / 30,37) mm, 270°.
- [ ] **TP1 opsional dan TP2** — TP1 di atas, (114,6 / 43,2) mm, 90°. Biarkan pad cadangan TP2 terbuka.
- [ ] **RT1 · 103AT-2** — Gunakan kabel berisolasi dan penahan tarikan. Rekatkan sensor ke sel di sisi bawah.
