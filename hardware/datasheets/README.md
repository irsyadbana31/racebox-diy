# Datasheets Komponen — RaceBox DIY Compact (BOM v2)

Indeks datasheet untuk **57 baris unik BOM v2** (`115` komponen SMD) yang diambil langsung dari **JLCPCB File API** (`https://jlcpcb.com/api/file/downloadByFileSystemAccessId/<id>`, dengan fallback tautan resmi pabrikan dari field `dataManualUrl` / `dataManualOfficialLink` JLCPCB).

- **Cakupan:** **54 / 57** baris BOM v2 terunduh & terverifikasi header `%PDF-` (**36** file PDF unik, total **48.09 MB**).
- **Deduplikasi:** Resistor `UNI-ROYAL 0402WGF` (15 baris) berbagi [`UNI-ROYAL_0402WGF-Series_Shared.pdf`](pdf/UNI-ROYAL_0402WGF-Series_Shared.pdf) dan MLCC `SAMSUNG CL-Series` (5 baris) berbagi [`SAMSUNG_CL-Series_MLCC_Shared.pdf`](pdf/SAMSUNG_CL-Series_MLCC_Shared.pdf).
- **Sinkronisasi ulang:** jalankan `node hardware/datasheets/fetch-datasheets.mjs`.
- **Galeri *Typical Application Circuits* & Desain Antena GPS (17 gambar crop rapi + PDF booklet):** [`typical-circuits/README.md`](typical-circuits/README.md) · [`typical-circuits-reference.pdf`](typical-circuits/typical-circuits-reference.pdf) · u-blox Integration Manual [`pdf/UBLOX_NEO-M9N_IntegrationManual_UBX-19014286.pdf`](pdf/UBLOX_NEO-M9N_IntegrationManual_UBX-19014286.pdf).

## Tabel Lengkap Datasheet (57 Baris BOM v2)

| Designator | Komponen | Brand | JLCPCB | File PDF | Ukuran | Sumber |
| :--- | :--- | :--- | :--- | :--- | ---: | :--- |
| `U4` | **NEO-M9N-00B** | U-BLOX | [C5119087](https://jlcpcb.com/partdetail/UBLOX-NEO_M9N00B/C5119087) | [C5119087_NEO-M9N-00B.pdf](pdf/C5119087_NEO-M9N-00B.pdf) | 639 KB | JLC File API |
| `U1` | **ESP32-S3-WROOM-1-N16R8** | Espressif Systems | [C2913202](https://jlcpcb.com/partdetail/3198300-ESP32_S3_WROOM_1N16R8/C2913202) | [C2913202_ESP32-S3-WROOM-1-N16R8.pdf](pdf/C2913202_ESP32-S3-WROOM-1-N16R8.pdf) | 1.52 MB | JLC File API |
| `U5` | **ICM-42688-P** | TDK InvenSense | [C1850418](https://jlcpcb.com/partdetail/TDKInvenSense-ICM_42688P/C1850418) | [C1850418_ICM-42688-P.pdf](pdf/C1850418_ICM-42688-P.pdf) | 1.32 MB | JLC File API |
| `U2` | **BQ25601RTWR** | Texas Instruments | [C468236](https://jlcpcb.com/partdetail/TexasInstruments-BQ25601RTWR/C468236) | [C468236_BQ25601RTWR.pdf](pdf/C468236_BQ25601RTWR.pdf) | 2.57 MB | JLC Manual |
| `U3` | **MAX17048G+T10** | Analog Devices Inc./Maxim Integrated | [C2682616](https://jlcpcb.com/partdetail/2777647-MAX17048GT10/C2682616) | [C2682616_MAX17048G_T10.pdf](pdf/C2682616_MAX17048G_T10.pdf) | 1.06 MB | JLC File API |
| `U6` | **TPS63020DSJR** | Texas Instruments | [C15483](https://jlcpcb.com/partdetail/TexasInstruments-TPS63020DSJR/C15483) | [C15483_TPS63020DSJR.pdf](pdf/C15483_TPS63020DSJR.pdf) | 1.69 MB | JLC File API |
| `U7` | **LP5907MFX-3.3/NOPB** | Texas Instruments | [C80670](https://jlcpcb.com/partdetail/TexasInstruments-LP5907MFX_3_3NOPB/C80670) | [C80670_LP5907MFX-3.3_NOPB.pdf](pdf/C80670_LP5907MFX-3.3_NOPB.pdf) | 1.47 MB | JLC File API |
| `U8` | **TPS61023DRLR** | Texas Instruments | [C919459](https://jlcpcb.com/partdetail/TexasInstruments-TPS61023DRLR/C919459) | [C919459_TPS61023DRLR.pdf](pdf/C919459_TPS61023DRLR.pdf) | 2.28 MB | Official Mfg |
| `U9` | **DW01A** | PUOLOP | [C351410](https://jlcpcb.com/partdetail/PUOLOP-DW01A/C351410) | [C351410_DW01A.pdf](pdf/C351410_DW01A.pdf) | 932 KB | JLC File API |
| `U10` | **SN74AHCT1G125DBVR** | Texas Instruments | [C7484](https://jlcpcb.com/partdetail/TexasInstruments-SN74AHCT1G125DBVR/C7484) | [C7484_SN74AHCT1G125DBVR.pdf](pdf/C7484_SN74AHCT1G125DBVR.pdf) | 936 KB | JLC File API |
| `Q1` | **FS8205A** | FUXINSEMI | [C908265](https://jlcpcb.com/partdetail/FUXINSEMI-FS8205A/C908265) | [C908265_FS8205A.pdf](pdf/C908265_FS8205A.pdf) | 4.26 MB | JLC File API |
| `Q2` | **AO4407A** | Alpha & Omega Semicon | [C16072](https://jlcpcb.com/partdetail/Alpha_OmegaSemicon-AO4407A/C16072) | [C16072_AO4407A.pdf](pdf/C16072_AO4407A.pdf) | 131 KB | JLC File API |
| `Q4` | **AO3400A** | Alpha & Omega Semicon | [C20917](https://jlcpcb.com/partdetail/Alpha_OmegaSemicon-AO3400A/C20917) | [C20917_AO3400A.pdf](pdf/C20917_AO3400A.pdf) | 480 KB | JLC File API |
| `F1` | **SMD1206P250TF** | RUILON(Shenzhen Ruilongyuan Elec) | [C20803](https://jlcpcb.com/partdetail/21515-SMD1206P250TF/C20803) | [C20803_SMD1206P250TF.pdf](pdf/C20803_SMD1206P250TF.pdf) | 390 KB | JLC File API |
| `D2` | **SS34** | MDD(Microdiode Semiconductor) | [C8678](https://jlcpcb.com/partdetail/MDD_Microdiode_Semiconductor-SS34/C8678) | [C8678_SS34.pdf](pdf/C8678_SS34.pdf) | 1.24 MB | JLC File API |
| `D3` | **BAT54CLT1G** | onsemi | [C14308](https://jlcpcb.com/partdetail/onsemi-BAT54CLT1G/C14308) | [C14308_BAT54CLT1G.pdf](pdf/C14308_BAT54CLT1G.pdf) | 130 KB | JLC File API |
| `D1` | **USBLC6-2SC6** | STMicroelectronics | [C7519](https://jlcpcb.com/partdetail/STMicroelectronics-USBLC62SC6/C7519) | [C7519_USBLC6-2SC6.pdf](pdf/C7519_USBLC6-2SC6.pdf) | 219 KB | JLC File API |
| `D4,D5` | **PESD3V3S1BA** | TECH PUBLIC | [C7472904](https://jlcpcb.com/partdetail/TECHPUBLIC-PESD3V3S1BA/C7472904) | [C7472904_PESD3V3S1BA.pdf](pdf/C7472904_PESD3V3S1BA.pdf) | 1.19 MB | JLC File API |
| `D6` | **1N4148WS** | Jiangsu Changjing Electronics Technology Co., Ltd. | [C2128](https://jlcpcb.com/partdetail/2485-1N4148WS/C2128) | [C2128_1N4148WS.pdf](pdf/C2128_1N4148WS.pdf) | 756 KB | JLC File API |
| `D7` | **PESD5V0U1BL** | WEIDA | [C2922533](https://jlcpcb.com/partdetail/WEIDA-PESD5V0U1BL/C2922533) | [C2922533_PESD5V0U1BL.pdf](pdf/C2922533_PESD5V0U1BL.pdf) | 1.88 MB | JLC File API |
| `J1` | **TYPE-C 16PIN 2MD(073)** | SHOU HAN | [C2765186](https://jlcpcb.com/partdetail/SHOUHAN-TYPE_C_16PIN_2MD_073/C2765186) | [C2765186_TYPE-C_16PIN_2MD_073.pdf](pdf/C2765186_TYPE-C_16PIN_2MD_073.pdf) | 1.51 MB | JLC File API |
| `J2` | **IPEX-1** | HanElectricity | [C47986640](https://jlcpcb.com/partdetail/HanElectricity-IPEX1/C47986640) | *Belum ada raw PDF* ([LCSC viewer](https://www.lcsc.com/datasheet/lcsc_datasheet_2505071655_HanElectricity-IPEX-1_C47986640.pdf)) | - | Missing |
| `J3` | **TF-01A** | Korean Hroparts Elec | [C91145](https://jlcpcb.com/partdetail/Korean_HropartsElec-TF01A/C91145) | [C91145_TF-01A.pdf](pdf/C91145_TF-01A.pdf) | 91 KB | JLC File API |
| `J4` | **SM04B-SRSS-TB(LF)(SN)** | JST | [C160404](https://jlcpcb.com/partdetail/JST-SM04B_SRSS_TB_LF_SN/C160404) | [C160404_SM04B-SRSS-TB_LF_SN.pdf](pdf/C160404_SM04B-SRSS-TB_LF_SN.pdf) | 87 KB | JLC File API |
| `LED1,LED2,LED3,LED4,LED5` | **SK6812SIDE-A** | OPSCO Optoelectronics | [C5378721](https://jlcpcb.com/partdetail/OPSCOOptoelectronics-SK6812SIDEA/C5378721) | [C5378721_SK6812SIDE-A.pdf](pdf/C5378721_SK6812SIDE-A.pdf) | 830 KB | JLC File API |
| `BZ1` | **MLT-5020** | Jiangsu Huaneng Elec | [C94598](https://jlcpcb.com/partdetail/Jiangsu_HuanengElec-MLT5020/C94598) | [C94598_MLT-5020.pdf](pdf/C94598_MLT-5020.pdf) | 481 KB | JLC File API |
| `SW1` | **K2-1102SP-A4SC-04** | Korean Hroparts Elec | [C83916](https://jlcpcb.com/partdetail/Korean_HropartsElec-K2_1102SP_A4SC04/C83916) | [C83916_K2-1102SP-A4SC-04.pdf](pdf/C83916_K2-1102SP-A4SC-04.pdf) | 646 KB | JLC File API |
| `SW2,SW3,SW4` | **TS-1187A-S16** | JXTCONN | [C42420254](https://jlcpcb.com/partdetail/JXTCONN-TS_1187AS16/C42420254) | *Belum ada raw PDF* (Tidak tersedia di JLC API) | - | Missing |
| `BT1` | **CR1220-A1** | HanElectricity | [C48601334](https://jlcpcb.com/partdetail/HanElectricity-CR1220A1/C48601334) | *Belum ada raw PDF* ([LCSC viewer](https://www.lcsc.com/datasheet/lcsc_datasheet_2504281715_HanElectricity-CR1220-A1_C48601334.pdf)) | - | Missing |
| `L4` | **LQG15HS27NJ02D** | Murata Electronics | [C12669](https://jlcpcb.com/partdetail/MurataElectronics-LQG15HS27NJ02D/C12669) | [C12669_LQG15HS27NJ02D.pdf](pdf/C12669_LQG15HS27NJ02D.pdf) | 243 KB | JLC File API |
| `L1,L3` | **SMNR4020-2.2UH** | SXN(Shun Xiang Nuo Elec) | [C135262](https://jlcpcb.com/partdetail/146573-SMNR4020_22UH/C135262) | [C135262_SMNR4020-2.2UH.pdf](pdf/C135262_SMNR4020-2.2UH.pdf) | 915 KB | JLC File API |
| `L2` | **CKCS4018-1.5uH/N** | CENKER | [C354573](https://jlcpcb.com/partdetail/CENKER-CKCS4018_1_5uHN/C354573) | [C354573_CKCS4018-1.5uH_N.pdf](pdf/C354573_CKCS4018-1.5uH_N.pdf) | 718 KB | JLC File API |
| `FB1` | **GZ1608D601TF** | Sunlord | [C1002](https://jlcpcb.com/partdetail/Sunlord-GZ1608D601TF/C1002) | [C1002_GZ1608D601TF.pdf](pdf/C1002_GZ1608D601TF.pdf) | 6.40 MB | JLC File API |
| `RT1` | **KNTC0603/10KF3950** | KUU | [C2892547](https://jlcpcb.com/partdetail/KUU-KNTC060310KF3950/C2892547) | [C2892547_KNTC0603_10KF3950.pdf](pdf/C2892547_KNTC0603_10KF3950.pdf) | 913 KB | JLC File API |
| `C1,C2` | **CA45-B-10V-100uF-K** | CEC(Shenzhen Zhenhua XinYun Elec) | [C129567](https://jlcpcb.com/partdetail/140853-CA45_B_10V_100uFK/C129567) | [C129567_CA45-B-10V-100uF-K.pdf](pdf/C129567_CA45-B-10V-100uF-K.pdf) | 895 KB | JLC File API |
| `C15` | **CC0402JRNPO9BN101** | YAGEO | [C106200](https://jlcpcb.com/partdetail/YAGEO-CC0402JRNPO9BN101/C106200) | [C106200_CC0402JRNPO9BN101.pdf](pdf/C106200_CC0402JRNPO9BN101.pdf) | 824 KB | JLC File API |
| `C30` | **GRM155R71E473KA88D** | Murata Electronics | [C77017](https://jlcpcb.com/partdetail/MurataElectronics-GRM155R71E473KA88D/C77017) | [C77017_GRM155R71E473KA88D.pdf](pdf/C77017_GRM155R71E473KA88D.pdf) | 778 KB | JLC File API |
| `C17` | **CL10A475KP8NNNC** | Samsung Electro-Mechanics | [C1705](https://jlcpcb.com/partdetail/2057-CL10A475KP8NNNC/C1705) | [SAMSUNG_CL-Series_MLCC_Shared.pdf](pdf/SAMSUNG_CL-Series_MLCC_Shared.pdf) | 7.49 MB | JLC File API (shared) |
| `C3,C4,C5,C10,C16,C31` | **CL21A106KAYNNNE** | Samsung Electro-Mechanics | [C15850](https://jlcpcb.com/partdetail/16532-CL21A106KAYNNNE/C15850) | [SAMSUNG_CL-Series_MLCC_Shared.pdf](pdf/SAMSUNG_CL-Series_MLCC_Shared.pdf) | 7.49 MB | JLC File API |
| `C6,C7,C8,C9` | **CL10A226MQ8NRNC** | Samsung Electro-Mechanics | [C59461](https://jlcpcb.com/partdetail/60514-CL10A226MQ8NRNC/C59461) | [SAMSUNG_CL-Series_MLCC_Shared.pdf](pdf/SAMSUNG_CL-Series_MLCC_Shared.pdf) | 7.49 MB | JLC File API (shared) |
| `C11,C12,C13,C14,C32` | **CL05A105KA5NQNC** | Samsung Electro-Mechanics | [C52923](https://jlcpcb.com/partdetail/53938-CL05A105KA5NQNC/C52923) | [SAMSUNG_CL-Series_MLCC_Shared.pdf](pdf/SAMSUNG_CL-Series_MLCC_Shared.pdf) | 7.49 MB | JLC File API (shared) |
| `C18,C19,C20,C21,C22,C23,C24,C25,C26,C27,C33,C34,C35,C36,C37,C38,C39` | **CL05B104KO5NNNC** | Samsung Electro-Mechanics | [C1525](https://jlcpcb.com/partdetail/1877-CL05B104KO5NNNC/C1525) | [SAMSUNG_CL-Series_MLCC_Shared.pdf](pdf/SAMSUNG_CL-Series_MLCC_Shared.pdf) | 7.49 MB | JLC File API (shared) |
| `R1` | **0402WGF100JTCE** | UNI-ROYAL(Uniroyal Elec) | [C25077](https://jlcpcb.com/partdetail/25820-0402WGF100JTCE/C25077) | [UNI-ROYAL_0402WGF-Series_Shared.pdf](pdf/UNI-ROYAL_0402WGF-Series_Shared.pdf) | 457 KB | JLC File API (shared) |
| `R2` | **0402WGF220JTCE** | UNI-ROYAL(Uniroyal Elec) | [C25092](https://jlcpcb.com/partdetail/25835-0402WGF220JTCE/C25092) | [UNI-ROYAL_0402WGF-Series_Shared.pdf](pdf/UNI-ROYAL_0402WGF-Series_Shared.pdf) | 457 KB | JLC File API |
| `R3,R4` | **0402WGF1000TCE** | UNI-ROYAL(Uniroyal Elec) | [C25076](https://jlcpcb.com/partdetail/25819-0402WGF1000TCE/C25076) | [UNI-ROYAL_0402WGF-Series_Shared.pdf](pdf/UNI-ROYAL_0402WGF-Series_Shared.pdf) | 457 KB | JLC File API (shared) |
| `R5,R6` | **0402WGF2200TCE** | UNI-ROYAL(Uniroyal Elec) | [C25091](https://jlcpcb.com/partdetail/25834-0402WGF2200TCE/C25091) | [UNI-ROYAL_0402WGF-Series_Shared.pdf](pdf/UNI-ROYAL_0402WGF-Series_Shared.pdf) | 457 KB | JLC File API (shared) |
| `R31,R32` | **0402WGF3300TCE** | UNI-ROYAL(Uniroyal Elec) | [C25104](https://jlcpcb.com/partdetail/25847-0402WGF3300TCE/C25104) | [UNI-ROYAL_0402WGF-Series_Shared.pdf](pdf/UNI-ROYAL_0402WGF-Series_Shared.pdf) | 457 KB | JLC File API (shared) |
| `R7` | **0402WGF0000TCE** | UNI-ROYAL(Uniroyal Elec) | [C17168](https://jlcpcb.com/partdetail/17853-0402WGF0000TCE/C17168) | [UNI-ROYAL_0402WGF-Series_Shared.pdf](pdf/UNI-ROYAL_0402WGF-Series_Shared.pdf) | 457 KB | JLC File API (shared) |
| `R8,R33` | **0402WGF1001TCE** | UNI-ROYAL(Uniroyal Elec) | [C11702](https://jlcpcb.com/partdetail/12256-0402WGF1001TCE/C11702) | [UNI-ROYAL_0402WGF-Series_Shared.pdf](pdf/UNI-ROYAL_0402WGF-Series_Shared.pdf) | 457 KB | JLC File API (shared) |
| `R9,R10` | **0402WGF4701TCE** | UNI-ROYAL(Uniroyal Elec) | [C25900](https://jlcpcb.com/partdetail/26643-0402WGF4701TCE/C25900) | [UNI-ROYAL_0402WGF-Series_Shared.pdf](pdf/UNI-ROYAL_0402WGF-Series_Shared.pdf) | 457 KB | JLC File API (shared) |
| `R11,R12` | **0402WGF5101TCE** | UNI-ROYAL(Uniroyal Elec) | [C25905](https://jlcpcb.com/partdetail/26648-0402WGF5101TCE/C25905) | [UNI-ROYAL_0402WGF-Series_Shared.pdf](pdf/UNI-ROYAL_0402WGF-Series_Shared.pdf) | 457 KB | JLC File API (shared) |
| `R34` | **0402WGF5231TCE** | UNI-ROYAL(Uniroyal Elec) | [C25907](https://jlcpcb.com/partdetail/26650-0402WGF5231TCE/C25907) | [UNI-ROYAL_0402WGF-Series_Shared.pdf](pdf/UNI-ROYAL_0402WGF-Series_Shared.pdf) | 457 KB | JLC File API (shared) |
| `R35` | **0402WGF3012TCE** | UNI-ROYAL(Uniroyal Elec) | [C29402](https://jlcpcb.com/partdetail/30156-0402WGF3012TCE/C29402) | [UNI-ROYAL_0402WGF-Series_Shared.pdf](pdf/UNI-ROYAL_0402WGF-Series_Shared.pdf) | 457 KB | JLC File API (shared) |
| `R13,R14,R15,R16,R17,R18,R19,R20,R21,R22,R23,R36,R37,R38` | **0402WGF1002TCE** | UNI-ROYAL(Uniroyal Elec) | [C25744](https://jlcpcb.com/partdetail/26487-0402WGF1002TCE/C25744) | [UNI-ROYAL_0402WGF-Series_Shared.pdf](pdf/UNI-ROYAL_0402WGF-Series_Shared.pdf) | 457 KB | JLC File API (shared) |
| `R26,R27,R28` | **0402WGF1003TCE** | UNI-ROYAL(Uniroyal Elec) | [C25741](https://jlcpcb.com/partdetail/26484-0402WGF1003TCE/C25741) | [UNI-ROYAL_0402WGF-Series_Shared.pdf](pdf/UNI-ROYAL_0402WGF-Series_Shared.pdf) | 457 KB | JLC File API (shared) |
| `R29` | **0402WGF5763TCE** | UNI-ROYAL(Uniroyal Elec) | [C27012](https://jlcpcb.com/partdetail/27761-0402WGF5763TCE/C27012) | [UNI-ROYAL_0402WGF-Series_Shared.pdf](pdf/UNI-ROYAL_0402WGF-Series_Shared.pdf) | 457 KB | JLC File API (shared) |
| `R30` | **0402WGF7323TCE** | UNI-ROYAL(Uniroyal Elec) | [C27016](https://jlcpcb.com/partdetail/27765-0402WGF7323TCE/C27016) | [UNI-ROYAL_0402WGF-Series_Shared.pdf](pdf/UNI-ROYAL_0402WGF-Series_Shared.pdf) | 457 KB | JLC File API (shared) |

## Catatan 3 Part Mekanis Tanpa Raw PDF di JLCPCB

1. **`C47986640` (`IPEX-1`, HanElectricity):** JLCPCB belum menyimpan mirror `dataManualFileAccessId`; tautan hanya mengarah ke halaman viewer LCSC.
2. **`C48601334` (`CR1220-A1`, HanElectricity):** JLCPCB belum menyimpan mirror `dataManualFileAccessId`; tautan hanya mengarah ke halaman viewer LCSC.
3. **`C42420254` (`TS-1187A-S16`, JXTCONN):** Tidak ada URL datasheet pada respons API JLCPCB (hanya halaman produk).

## Part Manual / Non-PCBA (Tidak di BOM SMD)

- **`J_BAT`:** Klip baterai `21700` *unprotected flat-top* (terpasang pada casing 3D, kabel silikon `20 AWG`).
- **`J_LCD`:** Modul layar `MSP3520` 3.5" SPI (`ILI9488` + `XPT2046`, jumper `J1` dibiarkan **OPEN** saat disuplai `5V_LCD`):
  - Skematik resmi: [`pdf/MSP3520_Schematic.pdf`](pdf/MSP3520_Schematic.pdf) (`36 KB`) · gambar [`typical-circuits/18_MSP3520_Module_Schematic.png`](typical-circuits/18_MSP3520_Module_Schematic.png)
  - Dimensi & lubang baut M3: [`pdf/MSP3520_Size.pdf`](pdf/MSP3520_Size.pdf) (`285 KB`) · gambar [`typical-circuits/19_MSP3520_Outline_Dimensions.png`](typical-circuits/19_MSP3520_Outline_Dimensions.png)
  - User manual (EN): [`pdf/MSP3520_User_Manual_EN.pdf`](pdf/MSP3520_User_Manual_EN.pdf) (`967 KB`)
  - Driver IC `ILI9488` datasheet (`10.8 MB`, tautan eksternal agar repo ringan): [LCDWiki `ILI9488 Data Sheet.pdf`](https://www.lcdwiki.com/res/MSP3520/ILI9488%20Data%20Sheet.pdf)
