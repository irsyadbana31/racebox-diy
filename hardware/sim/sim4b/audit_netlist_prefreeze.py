#!/usr/bin/env python3
"""Phase 5.5 schematic export audit, independent of firmware defines."""
from pathlib import Path
import hashlib,json,re
ROOT=Path(__file__).resolve().parents[3]
FILE=ROOT/'hardware/output/pcb1-phase5.5-prefreeze-20270101/schematic.asc'
OUT=Path(__file__).resolve().parent/'netlist_audit_prefreeze.json'
# Espressif in-repo C2913202_ESP32-S3-WROOM-1-N16R8.pdf v1.3 table 3, pages 11–12.
pad={4:4,5:5,6:6,7:7,15:8,16:9,17:10,18:11,8:12,19:13,20:14,3:15,46:16,9:17,10:18,11:19,12:20,13:21,14:22,21:23,47:24,48:25,45:26,0:27,35:28,36:29,37:30,38:31,39:32,40:33,41:34,42:35,44:36,43:37,2:38,1:39}
# Expected endpoint connectivity (not just matching names).
expected={
'LCD_CS':(10,'LCD_CS','J6.3 R16.1'),
'LCD_MOSI':(11,'LCD_MOSI','J6.6'),
'LCD_CLK':(12,'LCD_CLK_MCU','R2.1'),
'LCD_RST':(6,'LCD_RST','J6.4'),
'LCD_DC':(7,'LCD_DC','J6.5'),
'LCD_BL_PWM':(4,'LCD_BL_PWM','R32.1'),
'SPI3_CLK':(13,'SPI3_CLK','U5.13 J6.10'),
'SPI3_MOSI':(14,'SPI3_MOSI','U5.14 J6.12'),
'SPI3_MISO':(15,'SPI3_MISO','U5.1 J6.13'),
'IMU_CS':(38,'IMU_CS','U5.12 R15.1'),
'IMU_INT1':(39,'IMU_INT1','U5.4'),
'TOUCH_CS':(16,'TOUCH_CS','J6.11 R17.1'),
'TOUCH_IRQ':(21,'TOUCH_IRQ','J6.14 R18.1'),
'SD_CLK':(42,'SD_CLK','J3.5 D17.1'),
'SD_CMD':(47,'SD_CMD','J3.3 R20.1 D16.1'),
'SD_D0':(48,'SD_D0','J3.7 R21.1 D18.1'),
'GPS_TX':(18,'GPS_RXD_MCU','U12.2'),
'GPS_RX':(17,'GPS_TXD','U12.4'),
'GPS_PPS':(40,'GPS_PPS','U12.5'),
'GPS_RST_N':(41,'GPS_RST_N','U12.3 R47.1'),
'I2C_SDA':(8,'I2C_SDA','U2.6 U3.8 R9.1'),
'I2C_SCL':(9,'I2C_SCL','U2.5 U3.7 R10.1'),
'LED_RGB_DATA':(2,'LED_RGB_DATA','U10.2'),
'BUZZER_PWM':(1,'BUZZER_PWM','R33.1'),
'BTN_ACTION':(5,'BTN_ACTION','R22.1 SW1.1 SW1.2'),
'PWR_BTN_SENSE':(3,'PWR_BTN_SENSE','R39.1 D8.2'),
'BTN_BOOT':(0,'BTN_BOOT','R14.1 SW4.1 SW4.2'),
'USB_DM':(19,'USB_DM','J1.A7 J1.B7'),
'USB_DP':(20,'USB_DP','J1.A6 J1.B6'),
'EXT_IO1':(43,'EXT_IO1_MCU','R5.1'),
'EXT_IO2':(44,'EXT_IO2_MCU','R6.1')}
extra={
'LCD clock resistor':('LCD_CLK','J6.7 R2.2'),
'LCD backlight resistor':('LCD_LED','J6.8 R32.2 R19.2'),
'SD D1 pull':('SD_D1','J3.8 R36.1'),
'SD D2 pull':('SD_D2','J3.1 R37.1'),
'SD D3 pull':('SD_D3','J3.2 R38.1'),
'GNSS TX translator':('RX_RF_BUF','R4.1 U12.13'),
'GNSS TX endpoint':('GPS_RXD','U4.21 R4.2'),
'GNSS RX translator':('GNSS_TX_RF','U4.20 U12.11'),
'GNSS PPS translator':('GNSS_PPS_RF','U4.3 U12.10'),
'GNSS reset translator':('RESET_RF_N','U12.12 U13.2 R48.1'),
'GNSS open drain reset':('GNSS_RESET_OD','U4.8 U13.4'),
'QON separate sense':('QON_PWR_BTN','U2.12 D8.1 SW2.1 SW2.2'),
'SYS pulls/IMU I/O rail':('3V3_SYS','U5.5 R15.2 C44.2 R9.2 R10.2 R14.2 R16.2 R17.2 R18.2 R20.2 R21.2 R36.2 R37.2 R38.2 R39.2 R22.2'),
'IMU core rail':('3V3_RF','U5.8 C45.2 U12.14 U13.5 R48.2'),
'RF regulator input':('3V3_RF_IN','U7.1 U7.3'),
'EN reset independent':('CHIP_EN','U1.3 R13.1 SW3.1 SW3.2'),
'EXT IO1 series':('EXT_IO1','J4.3 R5.2'),
'EXT IO2 series':('EXT_IO2','J4.4 R6.2'),
'RGB level translator':('LED_5V_PRE','U10.4 R31.1'),
'RGB input':('LED_5V_DIN','LED1.1 R31.2'),
}
def parse(path):
    nets={}; key=None
    for line in path.read_text().splitlines():
        if line.startswith('*SIGNAL*'):
            key=line.split()[1];nets[key]=set()
        elif line.startswith('*'): key=None
        elif key: nets[key].update(line.split())
    return nets
n=parse(FILE); p=parse(FILE.with_name('pcb.asc'))
rows=[]
def check(label,net,pins,gpio=None):
    missing=sorted(set(pins)-n.get(net,set()))
    rows.append(dict(check=label,gpio=gpio,net=net,pins=list(pins),status='FAIL' if missing else 'PASS',missing=missing))
for label,(gpio,net,ep) in expected.items():check(label,net,[f'U1.{pad[gpio]}',*ep.split()],gpio)
for label,(net,ep) in extra.items():check(label,net,ep.split())
allpins=set().union(*n.values())
for gpio in [35,36,37,45,46]:
    pin=f'U1.{pad[gpio]}'; rows.append(dict(check=f'GPIO{gpio} unused',gpio=gpio,status='FAIL' if pin in allpins else 'PASS',pin=pin))
rows.append(dict(check='LCD SDO disconnected',status='FAIL' if 'J6.9' in allpins else 'PASS'))
rows.append(dict(check='No duplicate GPIO assignments',status='PASS' if len({t[0] for t in expected.values()})==len(expected) else 'FAIL'))
rows.append(dict(check='PCB/schematic netlist parity',status='PASS' if p==n else 'FAIL',schematic_nets=len(n),schematic_pins=sum(map(len,n.values())),pcb_nets=len(p),pcb_pins=sum(map(len,p.values()))))
result=dict(source=str(FILE.relative_to(ROOT)),sha256=hashlib.sha256(FILE.read_bytes()).hexdigest(),rows=rows)
OUT.write_text(json.dumps(result,indent=2)+'\n')
for row in rows: print(row['status'],row['check'],*( [row['missing']] if row.get('missing') else [] ))
print(f"{sum(r['status']=='PASS' for r in rows)}/{len(rows)} static checks pass")
raise SystemExit(any(r['status']=='FAIL' for r in rows))
