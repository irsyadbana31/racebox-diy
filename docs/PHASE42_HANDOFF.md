# RaceBox DIY Compact v3 — Phase 4.2 Handoff (`100 × 100 mm`)

**Diperbarui:** 2026-12-26 (UTC ~13:54)  
**Repo:** `/data/home/repos/racebox-diy` (branch `main`, base commit `4dd4d1c`, perubahan re-export pasca sync LCSC & TP1 belum di-commit/push)  
**Project EasyEDA Pro:** `RaceBox DIY Compact v3` (`projectId=d871f69816c848778a777c79a244f862`, `pcbId=e28c279a3001edce`, EasyEDA Pro `4.1.140`)  
**Release Bundle:** `hardware/output/pcb1-phase4.2-20261226/`  
**Prinsip Routing:** Mengikuti panduan **PajoPCB** (placement & alur sinyal, critical nets dulu, PDN lebar tanpa neck-down, return path & GND stitching di setiap transisi layer cepat, ESD di titik masuk tanpa bypass, geometri 45° bersih tanpa stub/sudut lancip, 4-layer `ESP32_ANT_KEEPOUT` 0% tembaga).

---

## 1. Status Final — **SEMUA GATE PASS · NATIVE DRC 0/0 · ERC 6/6 0/0 · SIDECAR LIVE STOCK 0 ERROR**

| Gate / Verifikasi | Hasil Terukur | Status |
|---|---|---|
| **GUI `File → Save All` + Cold Reopen (`Close All` → Reopen)** | `137` komp · `2495` track · `376` via (`117` GND) · **`L15 = 0` track** · **`4/4` pours `present`** | **PASS** |
| **Native DRC (`easyeda_drc_run`)** | **`0` error · `0` warning (`passed: true`)** (termasuk `Import Changes = 0` pasca sync `C15/C17/U4` & geser `TP1`) | **PASS** |
| **ERC Skematik (`6/6` sheet)** | **`0` error · `0` warning (`passed: true`)** pada seluruh 6 sheet | **PASS** |
| **`sidecar_audit_snapshot` (`checkLiveStock=true`, `strictLiveStock=true`, `enrichFromLiveBridge=true`)** | **`passed: true` · `errorCount: 0`** · `padOverlapCount: 0` · `silkOffBoardCount: 0` · **`18` Basic / `38` Extended** (`131` SMT Top, `0` out-of-stock, `0` MPN mismatch) | **PASS** |
| **`make check` (`EXPORT_DIR=hardware/output/pcb1-phase4.2-20261226`)** | `export_verify` PASS (`100.000×100.000 mm`, `18` Gerber, `0` OOB) · `check_contract` PASS (`cpl=137`, `fixed=15`, `bom_rows=62`, `manifest_sha_ok=8`, `errors=0`) · exit `0` | **PASS** |
| **4-Layer Gerber `ESP32_ANT_KEEPOUT` (`X=13.4–32.6, Y=94.4–100 mm`)** | `GTL`: `0` · `G1`: `0` · `G2`: `0` · `GBL`: `0` (draw/flash & pour vertices) | **PASS** |
| **1-Sided Top SMT PCBA (`cpl_jlc.csv`)** | `134` Top (`131` SMT + `3` DNP: `J2, J6, TP1`) · Bottom HANYA `3` DNP (`BT1, J5, U1`) | **PASS** |
| **Fast-Signal GND Stitching** | **`0`** via sinyal cepat berjarak `> 2.5 mm` dari via `GND` (turun dari `21` → `0`) | **PASS** |
| **Via-in-Pad SMT / Pasif** | **`0`** pada seluruh komponen SMT reflow / pasif | **PASS** |
| **Silkscreen-to-Pad (`< 0.15 mm`)** | **`0`** overlap (`C1` `+`/`-` bersih, duplikat `GBO` `- B_NEG` dihapus) | **PASS** |

---

## 2. Perbaikan Akhir Pasca Audit Sidecar (2026-12-26)

1. **Sinkronisasi 3 Kode LCSC (Skematik + PCB1 + `Import Changes`):**
   - `C15` (`100pF C0402`): `C106200` → **`C1546`** (`0402CG101J500NT`, **JLCPCB Basic**).
   - `C17` (`4.7uF C0603`): `C1705` → **`C19666`** (`CL10A475KO8NNNC`, **JLCPCB Basic**).
   - `U4` (`NEO-M9N-00B-00`): `C5119087` → **`C49652916`** (`MFR.Part # = NEO-M9N-00B-00`, Extended).
   - Total part Basic naik dari `16` → **`18` Basic** (`38` Extended), menghemat 2× fee Extended Part JLCPCB.
2. **Pemisahan `TP1` dari `U4.1` (`PCB_PAD_OVERLAP` → `0`):**
   - `TP1` digeser turun dari `(3681.10, 2263.78)` → **`(3681.10, 2232.00) mil`** (`93.50, 56.69 mm`), menghasilkan celah bersih `20.4 mil` (`0.52 mm`) dari `U4.1`, disambung ulang dengan 2 segmen `L1` `10 mil` (`GPS_SAFEBOOT_N`), rebuild `4/4` pours, **Native DRC `0/0`**, dan disimpan lewat `File → Save All`.

---

## 3. Daftar File Export & SHA-256 (`hardware/output/pcb1-phase4.2-20261226/`)

- **`Gerber_PCB1_2026-12-26.zip`** (`427,836 B`, 18 entries) — SHA-256: `971acbf36b3e8f9053796f53c900d5f09de50b4e7e29e59cfef14ce841e4085a`
- **`bom.csv`** (`7,533 B`, 137 refs) — SHA-256: `bae7aa0c1f48b1685a423ccc6710d712e4279e0e37a1706dada6c4c61c5a3df1`
- **`bom_jlc.csv`** (`2,704 B`, 62 baris full) — SHA-256: `3b269857e9bfda5d775bf644fd970ea73971100c9887e9f10e0a25cced1e81b9`
- **`bom_jlc_smt_only.csv`** (`2,501 B`, 56 baris / **131 SMT Top** — `18` Basic + `38` Extended, tanpa 6 DNP `BT1, J2, J5, J6, TP1, U1`) — SHA-256: `20929b169d61ef788258fe6d1d69ffd14050c4e8a002a3433ecfc508461848d9`
- **`cpl.csv`** (`4,437 B`, 137 refs, Layer `T`/`B`) — SHA-256: `7cd6b244c2687e966d64c9fd2eb0a8c07e38a77c3b98cca16738fcc4319e6ac1`
- **`cpl_jlc.csv`** (`4,581 B`, 137 refs, Layer `Top`/`Bottom`) — SHA-256: `085ddb31d00b012665252bebe3754550b4acf2a4f8defe0d2ce2f3816f384403`
- **`pnp.csv`** (`4,307 B`, 137 refs) — SHA-256: `3363f0ee935fd8fe8da113fea2b299a0b0e063fe9ca829e57f3151a97d0c2018`
- **`racebox_v3_native_netlist_phase4.2_20261226.asc`** (`8,004 B`) — SHA-256: `05807d0a48e553a8ddec67bfab2e2d98db0faf5d20ffb8daf2f0f914dcae949c`
- **`manifest.json`** (`1,810 B`, 8 file terverifikasi SHA-256)

### Catatan Transparan Sebelum Checkout JLCPCB
1. **Schematic PDF:** API `sch_ManufactureData.getPdfFile` tidak tersedia di runtime EasyEDA Pro `4.1.140`; export PDF skematik bisa dilakukan manual via GUI `File → Export → PDF` bila diperlukan untuk arsip.
2. **`GBO` Silkscreen:** `2` titik outline footprint `U1` di sisi Bottom berada di `Y = 100.89 mm` (`0.89 mm` di atas tepi notch antena `100.00 mm`, otomatis di-clip oleh JLCPCB saat fabrikasi).
3. **`J5` Mekanis:** tetap di `(51.50, 44.00) mm` (geser ke `50.00 mm` menabrak 4 pad TH `J6`).
4. **Teardrops:** generator GUI EasyEDA tidak menambahkan teardrop pada objek `Line` MCP (`0` teardrop, aman elektris & DRC `0/0`).

---

## 4. Status Siap Checkout JLCPCB (Menunggu ACC Owner)

- Upload **`Gerber_PCB1_2026-12-26.zip`** + **`bom_jlc_smt_only.csv`** + **`cpl_jlc.csv`** ke JLCPCB (`4-layer`, `JLC04161H-3313`, `100.00 × 100.00 mm`, **1-sided Top SMT**, opsi **Via-in-Pad / POFV** untuk thermal EP `U2`/`U6`).
- **Belum ada `git commit`, `git push` (untuk update re-export ini), maupun pemesanan order** sampai mendapat ACC eksplisit owner.
