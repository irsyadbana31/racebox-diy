# Laporan Audit BOM JLCPCB PCBA — RaceBox DIY v1

**Tanggal Audit:** 2026-12-21  
**File BOM:** [racebox-diy-bom-v1.csv](racebox-diy-bom-v1.csv) (salinan user: `/storage/emulated/0/Download/BOM_RaceBox_DIY_JLCPCB_v1.csv`)  
**Alat Verifikasi:** `@easyeda-ee-mcp/sidecar` (`auditBomAndStock`, `checkLiveStock: true`, `strictLiveStock: true`, `minStock: 10`)  
**Hasil Audit:** **99 komponen SMD · 49 baris unik LCSC · 0 error · 0 warning**

---

## Ringkasan Optimasi Biaya PCBA JLCPCB

- **Total Komponen SMD (1-sided Top Layer):** 99 buah (49 kode part LCSC unik).
- **Komponen `Basic` Library (`$0` extended feeder fee):** 14 baris unik mencakup `AO3400A`, `GZ1608D601TF`, `BLM18PG121SN1D`, hampir seluruh resistor `0402` (`10 Ω`, `22 Ω`, `100 Ω`, `220 Ω`, `470 Ω`, `1 kΩ`, `4.7 kΩ`, `5.1 kΩ`, `10 kΩ`, `100 kΩ`), dan seluruh MLCC utama (`100 nF`, `1 µF`, `10 µF`, `22 µF`).
- **Komponen `Extended` Library:** 35 baris unik (IC inti, konektor, induktor daya, dioda ESD, tantalum *hold-up*, *side-LED*, resistor feedback presisi `576 kΩ` / `732 kΩ`, dan holder baterai backup `CR1220-A1`).

## Perubahan Penting Hasil Audit Stok Live LCSC

1. **`V_BCKP` Hot-Start (Substitusi Stok Riil):** Pencarian live JLCPCB SMT menunjukkan superkapasitor SMD reflow `0,22 F–0,47 F` tidak tersedia pada stok SMT aktif JLCPCB saat ini (hanya varian *through-hole* `CBL5R5224CF-ZJ` Ø13,5 mm yang terlalu tinggi untuk bodi *compact*). Sebagai solusi *drop-in* yang **in-stock (5.211 pcs)** dan aman untuk *reflow* JLCPCB, `BT1` menggunakan **holder SMD `CR1220-A1` (`C48601334`)** (diisi baterai koin *rechargeable* **`ML1220` 3 V** setelah PCBA datang, atau **`CR1220` primer** bila resistor charger `R7` dilepas/DNP — karena `BAT54CLT1G` mencegah arus balik!). Dengan `I_BCKP = 45 µA`, daya simpan `ML1220`/`CR1220` bertahan **berminggu-minggu hingga berbulan-bulan**, jauh melampaui target ganti baterai `21700` di *paddock*.
2. **LED Indikator Atas *Side-Emitting*:** `SK6812SIDE-A` (`C5378721`, stok **34.991 pcs**, `4,0 × 1,6 mm`) dipilih agar cahaya 5× LED *lap delta* memancar langsung ke samping/atas bezel casing tanpa terhalang punggung layar `MSP3520`.
3. **Resistor Divider Feedback Presisi (1%):**
   - `TPS63020DSJR` (`Vref = 0,5 V`, target `3,38 V`): `R29 = 576 kΩ` (`C27012`, stok 37.625) & `R26 = 100 kΩ` (`C25741`, Basic) → `Vout = 0,5 × (1 + 576/100) = 3,380 V` tepat.
   - `TPS61023DRLR` (`Vref = 0,6 V`, target `5,00 V` `LCD_VCC`): `R30 = 732 kΩ` (`C27016`, stok 7.171) & `R27 = 100 kΩ` (`C25741`, Basic) → `Vout = 0,6 × (1 + 732/100) = 4,992 V` (deviasi 0,16%).
4. **Induktor RF & Daya:**
   - Bias-tee `NEO-M9N-00B` (`VCC_RF` → `RF_IN`): `LQG15HS27NJ02D` (`C12669`, stok 92.146) + `100 pF` C0G 0402 (`C106200`, stok 1,8 juta) + `10 Ω` (`C25077`, Basic).
   - `BQ25601RTWR` (`L1`) & `TPS61023DRLR` (`L3`): `SMNR4020-2.2UH` (`C135262`, stok 136.804).
   - `TPS63020DSJR` (`L2`): `CKCS4018-1.5uH/N` (`C354573`, stok 1.096).

## Komponen Manual Post-PCBA (Di Luar File Pick-and-Place SMD)

| Item | Jumlah | Keterangan |
| :--- | :--- | :--- |
| Soket *Female Bottom-Entry* 14-pin `2,54 mm` | 1× | Menghubungkan PCB *board-to-board* ke header modul layar `MSP3520` |
| Klip Kontak Pegas Daun `21700` (*case-mounted*) | 1 pasang | Terpasang di rongga bawah casing, disambung kabel silikon 20 AWG ke pad `BAT+`/`BAT-` |
| Baterai Koin `ML1220` (isi ulang) / `CR1220` (primer) | 1× | Dimasukkan ke holder `BT1` (`CR1220-A1`); jika pakai `CR1220` primer, biarkan `R7` **DNP** |
| Antena *Ceramic Patch* Aktif GPS L1 `25×25×4 mm` + kabel `u.FL` | 1× | Dipasang di bahu atas casing miring 45° (Tahap 3) |
| Sel `21700` Li-ion 3,7 V `5.000 mAh` *flat-top* | 1× (+ cadangan) | Baterai utama lepas-pasang (mis. Samsung 50E / Molicel P45B) |
