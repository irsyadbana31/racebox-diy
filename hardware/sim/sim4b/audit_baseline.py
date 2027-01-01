#!/usr/bin/env python3
"""Audit one explicit exported revision. No hardware changes."""
import argparse, hashlib, json, pathlib, re, subprocess
p=argparse.ArgumentParser()
p.add_argument('export',type=pathlib.Path); p.add_argument('--previous',type=pathlib.Path)
args=p.parse_args()
def nets(f):
 text=f.read_text(errors='replace')
 return {m.group(1):set(m.group(2).split()) for m in re.finditer(r'^\*SIGNAL\*\s+(\S+)\s*\n([^*]+)',text,re.M)}
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
d=args.export
m=json.loads((d/'manifest.json').read_text())['files']
bad=[x for x,v in m.items() if not (d/x).is_file() or sha(d/x)!=v]
a,b=nets(d/'schematic.asc'),nets(d/'pcb.asc')
check={k:next((net for net,pins in a.items() if k in pins),None) for k in ['U2.9','U2.2','U2.5','U2.6','U2.11','U2.12','U2.22','R44.1','R44.2','RT1.1','RT1.2','R34.1','R34.2','R35.1','R35.2','R9.1','R9.2','R10.1','R10.2']}
res={'source_head':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'export':str(d),'manifest_files':len(m),'manifest_mismatches':bad,'schematic_sha256':sha(d/'schematic.asc'),'pcb_sha256':sha(d/'pcb.asc'),'gerber_sha256':sha(d/'Gerber_PCB1.zip'),'nets':len(a),'pins':sum(map(len,a.values())),'pcb_parity':a==b,'charger_and_i2c_nets':check}
if args.previous:
 q=nets(args.previous/'schematic.asc');res['changed_nets']={n:{'added':sorted(a.get(n,set())-q.get(n,set())),'removed':sorted(q.get(n,set())-a.get(n,set()))} for n in sorted(set(a)|set(q)) if a.get(n,set())!=q.get(n,set())}
print(json.dumps(res,indent=2))
assert not bad and a==b
