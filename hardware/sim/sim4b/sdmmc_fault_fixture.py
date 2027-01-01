"""Bounded protocol/sector/fat image fixture, not native ESP32-S3 SDMMC controller emulation.
CRC7 command and CRC16 block with deterministic independent golden checks. Real FAT16 host image via pyfatfs.
"""
import json, pathlib, tempfile, hashlib, random, struct, binascii
from pyfatfs.PyFat import PyFat
from pyfatfs.PyFatFS import PyFatFS
P=pathlib.Path(__file__).resolve().parent
def crc7(data):
 r=0
 for b in data:
  for i in range(8):
   bit=((b>>(7-i))&1)^((r>>6)&1)
   r=((r<<1)&127)^(9 if bit else 0)
 return r
def packet(cmd,arg):
 data=bytes([0x40+cmd])+arg.to_bytes(4,'big');return data+bytes([(crc7(data)<<1)|1])
def crc16(data):return binascii.crc_hqx(data,0)
assert packet(0,0).hex()=='400000000095'
assert packet(8,0x1aa).hex()=='48000001aa87'
assert crc16(b'123456789')==0x31c3
class Card:
 def __init__(self):self.state='idle';self.present=True;self.app=False;self.sectors={};self.fault=None;self.calls=0
 def command(self,p):
  self.calls+=1
  if not self.present or self.fault=='timeout':raise TimeoutError('card absent/timeout')
  if len(p)!=6 or packet(p[0]&63,int.from_bytes(p[1:5],'big'))!=p:raise ValueError('command CRC7')
  cmd=p[0]&63;arg=int.from_bytes(p[1:5],'big')
  if cmd==0:self.state='idle';return 0
  if cmd==8 and self.state=='idle':return arg&0xfff
  if cmd==55:self.app=True;return 0
  if cmd==41 and self.app:self.app=False;self.state='ready';return 0xc0ff8000
  if cmd==2 and self.state=='ready':self.state='ident';return 0
  if cmd==3 and self.state=='ident':self.state='standby';return 1<<16
  if cmd==7 and self.state=='standby' and arg==1<<16:self.state='transfer';return 0
  if cmd in (17,24) and self.state=='transfer':return 0
  raise ValueError('illegal state/command')
 def write(self,sector,data,crc):
  self.command(packet(24,sector))
  if len(data)!=512 or crc16(data)!=crc or self.fault=='crc':raise ValueError('block CRC16')
  if self.fault=='removed':self.present=False;raise TimeoutError('removed during transfer')
  self.sectors[sector]=bytes(data)
  if self.fault=='response_lost':raise TimeoutError('write committed; response lost; ambiguous result')
  return True
 def read(self,sector):
  self.command(packet(17,sector));d=self.sectors.get(sector,b'\0'*512)
  if self.fault=='crc':return d,crc16(d)^1
  return d,crc16(d)
def init(c):
 for op,arg in [(0,0),(8,0x1aa),(55,0),(41,0x40000000),(2,0),(3,0),(7,1<<16)]:c.command(packet(op,arg))
 assert c.state=='transfer'
def checked_write(c,sector,data,attempts=3):
 # Never falsely declare success on rejected or ambiguous transaction; retry bounded only after readback.
 for i in range(attempts):
  try:
   c.write(sector,data,crc16(data))
   d,crc=c.read(sector)
   if crc16(d)==crc and d==data:return True,i+1
  except (TimeoutError,ValueError):pass
 return False,attempts
def checked_read(c,sector,attempts=3):
 for i in range(attempts):
  try:
   d,crc=c.read(sector)
   if crc16(d)==crc:return d,i+1
  except (TimeoutError,ValueError):pass
 return None,attempts
checks={}
def ok(name,b):assert b,name;checks[name]='PASS'
c=Card();init(c);ok('command CRC7 golden CMD0/CMD8 and CRC16 golden vector',True)
ok('SDHC modeled init CMD0/8/55/41/2/3/7',c.state=='transfer')
payload=random.Random(12345).randbytes(512)
ok('verified sector write and readback',checked_write(c,7,payload)==(True,1) and checked_read(c,7)==(payload,1))
c.fault='crc';ok('corrupt write CRC fails bounded retries',checked_write(c,7,b'x'*512)==(False,3) and c.sectors[7]==payload)
ok('corrupt read CRC cannot return data',checked_read(c,7)==(None,3))
c.fault='timeout';ok('timeout bounded',checked_read(c,7)==(None,3))
c.fault='removed';ok('removed midwrite no phantom success',checked_write(c,7,b'z'*512)==(False,3) and c.sectors[7]==payload)
c.present=True;c.fault=None;init(c);ok('after reinsert remount modeled, data intact',checked_read(c,7)==(payload,1))
c.fault='response_lost';ok('ambiguous response never reports write success',checked_write(c,7,b'q'*512)==(False,3) and c.sectors[7]==b'q'*512)
c.fault=None;ok('explicit readback reconciles ambiguous write',checked_read(c,7)==(b'q'*512,1))
c.present=False;ok('absent card no read success',checked_read(c,7)==(None,3))
# Real host FAT16 read/write and remount. Interrupt just before commit is distinct from arbitrary hardware power loss.
with tempfile.TemporaryDirectory() as tmp:
 img=str(pathlib.Path(tmp)/'card.img')
 with open(img,'wb') as f:f.truncate(32*1024*1024)
 f=PyFat();f.mkfs(img,PyFat.FAT_TYPE_FAT16,size=32*1024*1024,label='RACEBOX');f.close()
 data=random.Random(22).randbytes(128*1024);digest=hashlib.sha256(data).hexdigest()
 fs=PyFatFS(img);fs.writebytes('/OLD.BIN',data);fs.close()
 fs=PyFatFS(img);ok('real FAT16 write/reopen SHA256',hashlib.sha256(fs.readbytes('/OLD.BIN')).hexdigest()==digest)
 fs.writebytes('/TMP.BIN',data[:4096]);fs.close()
 fs=PyFatFS(img);ok('simulated partial staging file detected on remount',fs.getsize('/TMP.BIN')!=len(data));ok('previous file preserved before staging commit',hashlib.sha256(fs.readbytes('/OLD.BIN')).hexdigest()==digest)
 fs.remove('/TMP.BIN');fs.writebytes('/NEW.BIN',data);fs.close()
 fs=PyFatFS(img);ok('recovery write and remount verified',hashlib.sha256(fs.readbytes('/NEW.BIN')).hexdigest()==digest);fs.close()
result={'scope':'New host reference fixture, not actual ESP-IDF driver or real card wiring/capabilities; FAT16 uses pyfatfs, not IDF FatFS. No sudden power-loss atomicity guarantee. Native SDMMC/CRC/DMA controller still MARGIN. Golden CRC7/16; injection of named logical faults.', 'checks':checks,'count':len(checks)}
(P/'sdmmc_fault_results.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
