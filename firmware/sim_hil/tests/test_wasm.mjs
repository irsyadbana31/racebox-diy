// Execute the actual compiled custom-chip WASM against a small deterministic
// API shim. This is NOT an ESP32 simulator or a Wokwi service run.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const root=path.dirname(path.dirname(fileURLToPath(import.meta.url)));
class Chip {
 constructor(name, attrs={}) {
  this.name=name;this.memory=new WebAssembly.Memory({initial:32});this.pins=[];this.watches=new Map();this.timers=[];this.i2c=null;this.spi=null;this.uart=null;this.stream=[];this.attrs=[];this.txUntil=0;this.nanos=0;this.log='';
  const u=(a)=>new DataView(this.memory.buffer).getUint32(a,true), b=(a)=>new Uint8Array(this.memory.buffer)[a];
  const callback=(i,...args)=>this.instance.exports.__indirect_function_table.get(i)(...args);
  this.cb=callback;this.u=u;this.b=b;
  const str=(a)=>{let chars=[];while(b(a))chars.push(b(a++));return Buffer.from(chars).toString()};
  const env={memory:this.memory,pinInit:(a,mode)=>{let n=this.pins.length;this.pins.push({name:str(a),v:[2,17].includes(mode)?1:0});return n},attrInit:(p,def)=>{let id=this.attrs.length;this.attrs.push(attrs[str(p)]??def);return id},attrRead:(id)=>{assert(id>=0&&id<this.attrs.length);return this.attrs[id]},pinRead:(i)=>this.pins[i].v,pinWrite:(i,v)=>{this.pins[i].v=v},pinWatch:(i,a)=>{this.watches.set(i,{user:u(a),edge:u(a+4),cb:u(a+8)});return 1},
   i2cInit:(a)=>{this.i2c={user:u(a),addr:u(a+4),connect:u(a+16),read:u(a+20),write:u(a+24)};return 1},
   spiInit:(a)=>{this.spi={user:u(a),cb:u(a+20),active:false};return 1},spiStart:(i,p,n)=>{assert.equal(n,1);this.spi.p=p;this.spi.active=true},spiStop:()=>{this.spi.active=false},
   uartInit:(a)=>{this.uart={user:u(a),baud:u(a+12),rx:u(a+16)};return 1},uartWrite:(id,p,n)=>{if(this.nanos<this.txUntil)return 0;assert(this.uart.baud>0);this.txUntil=this.nanos+Math.ceil(n*10*1e9/this.uart.baud);this.stream.push(Buffer.from(new Uint8Array(this.memory.buffer,p,n)));return 1},
   timerInit:(a)=>{this.timers.push({user:u(a),cb:u(a+4)});return this.timers.length-1},timerStart:(i,us,repeat)=>{Object.assign(this.timers[i],{us,repeat:!!repeat,next:this.nanos+us*1000})},getSimNanos:()=>this.nanos};
  const wasi={fd_close:()=>0,fd_fdstat_get:(fd,p)=>{new Uint8Array(this.memory.buffer,p,24).fill(0);new Uint8Array(this.memory.buffer)[p]=2;return 0},fd_seek:()=>0,fd_write:(fd,iovs,count,out)=>{let n=0;for(let i=0;i<count;i++){let p=u(iovs+8*i),l=u(iovs+8*i+4);this.log+=Buffer.from(new Uint8Array(this.memory.buffer,p,l)).toString();n+=l}new DataView(this.memory.buffer).setUint32(out,n,true);return 0}};
  const mod=new WebAssembly.Module(fs.readFileSync(path.join(root,'chips',name+'.chip.wasm')));this.instance=new WebAssembly.Instance(mod,{env,wasi_snapshot_preview1:wasi});this.instance.exports.chipInit();
 }
 pin(name){const i=this.pins.findIndex(p=>p.name===name);assert(i>=0,name);return i}
 set(name,v){let i=this.pin(name),old=this.pins[i].v;this.pins[i].v=v;let w=this.watches.get(i);if(w&&old!==v&&(w.edge===3||w.edge===(v?1:2)))this.cb(w.cb,w.user,i,v)}
 get(name){return this.pins[this.pin(name)].v}
 advance(us){let end=this.nanos+us*1000;while(true){let t=this.timers.filter(t=>t.next<=end).sort((a,b)=>a.next-b.next)[0];if(!t)break;this.nanos=t.next;t.next=t.repeat?t.next+t.us*1000:Infinity;this.cb(t.cb,t.user)}this.nanos=end}
 write(reg,...data){const q=this.i2c;assert.equal(this.cb(q.connect,q.user,q.addr,0),1);assert.equal(this.cb(q.write,q.user,reg),1);for(let v of data)assert.equal(this.cb(q.write,q.user,v),1)}
 read(reg,n=1){this.write(reg);const q=this.i2c;assert.equal(this.cb(q.connect,q.user,q.addr,1),1);return Array.from({length:n},()=>this.cb(q.read,q.user))}
 xfer(arr){this.set('CS',0);let out=[];for(const v of arr){assert(this.spi.active);let p=this.spi.p;out.push(this.b(p));new Uint8Array(this.memory.buffer)[p]=v;this.cb(this.spi.cb,this.spi.user,p,1)}this.set('CS',1);assert(!this.spi.active);return out}
}
const bq=new Chip('bq25601');assert.equal(bq.i2c.addr,0x6b);assert.equal(bq.read(2)[0]&0x3f,0x22);assert.equal(bq.read(0)[0]&31,4);bq.write(0,0x13);bq.write(2,0x19);bq.write(5,0x10);bq.write(1,(bq.read(1)[0]&~0x10)|0x40);assert.equal(bq.read(1)[0]&0x50,0);bq.advance(39000000);assert.deepEqual(bq.read(0),[0x13]);bq.write(1,(bq.read(1)[0]&~0x10)|0x40);bq.advance(39000000);assert.deepEqual(bq.read(0),[0x13]);bq.advance(2000000);assert.deepEqual(bq.read(0),[0x13]);assert.equal(bq.read(2)[0]&0x3f,0x22);assert.equal(bq.read(1)[0]&0x10,0x10);assert.equal(bq.read(9)[0]&0x80,0x80);console.log('FAIL design register ceiling after POR/watchdog: 0x22 (2.04 A) > 0x19 (1.5 A); CHG_CONFIG re-enabled, IINDPM retained; physical current not established');bq.write(7,0x20);assert.equal(bq.read(7)[0]&0x20,0x20);console.log('PASS actual BQ WASM register masks, watchdog kick/expiry, BATFET bit');
const max=new Chip('max17048');assert.equal(max.i2c.addr,0x36);assert.deepEqual(max.read(2,2),[0xcd,0]);max.advance(20000000);assert.deepEqual(max.read(2,2),[0x93,0x80]);assert(max.read(4,2)[0]<100);console.log('PASS actual MAX WASM discharge, big-endian voltage/SOC');
const imu=new Chip('lsm6dsv32x');assert.equal(imu.xfer([0x8f,0])[1],0x70);imu.xfer([2,0xa3]);assert.equal(imu.xfer([0x82,0])[1],0xa3);imu.xfer([0x10,6]);imu.xfer([0x11,6]);imu.xfer([0x0d,3]);imu.advance(8333);assert.equal(imu.get('INT1'),1);let a=imu.xfer([0xa2,...Array(12).fill(0)]);imu.advance(8333);let b=imu.xfer([0xa2,...Array(12).fill(0)]);assert.notDeepEqual(a,b);assert.equal(a.length,13);console.log('PASS actual IMU WASM ID, OIS, IRQ and changing burst');
const touch=new Chip('xpt2046');touch.advance(500000);assert.equal(touch.get('IRQ'),0);
const a1=touch.xfer([0xd0,0,0]);imu.xfer([0x8f,0]);touch.xfer([0xc0,0,0]);touch.advance(500000);assert.equal(touch.get('IRQ'),1);touch.advance(500000);assert.equal(touch.get('IRQ'),0);
const a2=touch.xfer([0xd0,0,0]);assert.notDeepEqual(a1,a2);touch.xfer([0xc1,0,0]);touch.advance(1000000);assert.equal(touch.get('IRQ'),0);console.log('PASS actual touch WASM second press/rearm, interleaved IMU, PD0 negative control');
const gnss=new Chip('neo_m9n');assert.equal(gnss.uart.baud,38400);gnss.set('RST',0);gnss.advance(100000);assert.equal(gnss.stream.length,0);gnss.set('RST',1);gnss.advance(1000000);assert.equal(gnss.stream.length,25);let good=0,bad=0;for(let j=0;j<gnss.stream.length;j++){const f=gnss.stream[j];assert.equal(f.length,100);assert.equal(f.readUInt32LE(6),j*40);let a=0,b=0;for(let i=2;i<98;i++){a=(a+f[i])&255;b=(b+a)&255}if(a===f[98]&&b===f[99])good++;else bad++}assert.equal(good,24);assert.equal(bad,1);for (const baud of [115200,460800]){const fast=new Chip('neo_m9n',{baud});assert.equal(fast.uart.baud,baud);fast.advance(1000000);assert.equal(fast.stream.length,25);}
console.log('PASS actual GNSS WASM reset, 25Hz epochs, configured 38400/115200/460800, one corrupted frame');
console.log('All custom chip callbacks executed in deterministic host shim; timing is virtual and does not establish ESP32/Wokwi electrical or DMA behavior.');
