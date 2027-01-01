#!/usr/bin/env python3
from pathlib import Path
import json,re
P=Path(__file__).resolve().parents[1]
rows=json.loads((P/'evidence/netlist_audit.json').read_text())['rows']
text=(P/'main/pinout.h').read_text()
pins={k:int(v) for k,v in re.findall(r'([A-Z][A-Z0-9_]+)\s*=\s*(-?\d+)',text)}
errors=[]
for row in rows:
    if row.get('gpio') is not None and row['check'] in pins and pins[row['check']]!=row['gpio']:errors.append(row['check'])
assigned={r['check']:r['gpio'] for r in rows if r.get('gpio') is not None and r['check'] in pins}
assert len(assigned)==31 and len(set(assigned.values()))==31
assert pins['LCD_MISO']==-1
assert not ({35,36,37,45,46}&set(assigned.values()))
d=json.loads((P/'diagram.json').read_text())
edges={frozenset(e[:2]) for e in d['connections']}
required={'LCD_CS':'lcd:CS','LCD_MOSI':'lcd:MOSI','LCD_CLK':'lcd:SCK','LCD_RST':'lcd:RST','LCD_DC':'lcd:D/C','LCD_BL_PWM':'lcd:LED',
'IMU_CS':'lsm6dsv32x:CS','IMU_INT1':'lsm6dsv32x:INT1','TOUCH_CS':'xpt2046:CS','TOUCH_IRQ':'xpt2046:IRQ','GPS_TX':'neo_m9n:RX','GPS_RX':'neo_m9n:TX','GPS_RST_N':'neo_m9n:RST','GPS_PPS':'neo_m9n:PPS','LED_RGB_DATA':'led1:DIN','BUZZER_PWM':'buzz:2','BTN_ACTION':'btn5:1.l','PWR_BTN_SENSE':'btn3:1.l','BTN_BOOT':'btn0:1.l'}
for name,other in required.items():
    if frozenset((f'esp:{pins[name]}',other)) not in edges:errors.append('diagram '+name)
for n in ['lsm6dsv32x','xpt2046']:
    for name,pin in [('SPI3_CLK','SCK'),('SPI3_MOSI','MOSI'),('SPI3_MISO','MISO')]:
        if frozenset((f'esp:{pins[name]}',f'{n}:{pin}')) not in edges:errors.append('diagram '+n+name)
for n in ['bq25601','max17048']:
    for name,pin in [('I2C_SDA','SDA'),('I2C_SCL','SCL')]:
        if frozenset((f'esp:{pins[name]}',f'{n}:{pin}')) not in edges:errors.append('diagram '+n+name)
assert not any('lcd:MISO' in e for e in edges)
assert not any(any(f'esp:{i}' in e for i in [35,36,37,45,46]) for e in edges)
print(f"{'FAIL' if errors else 'PASS'} 31 firmware GPIO constants vs netlist, virtual bus edges and reserved pins")
print('MARGIN Native SDMMC, USB and debug serial physical interfaces not exercised by diagram.')
if errors: print(errors);raise SystemExit(1)
