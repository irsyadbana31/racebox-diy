#!/usr/bin/env python3
"""Analyze Wokwi logic analyzer capture, not bench/electrical proof."""
from pathlib import Path
from collections import Counter
import sys, gzip, json
def analyze(path):
    state={}; updates={}; time=0; last=0
    overlap_ns=0; overlap_segments=0; cs=Counter(); clock=Counter()
    pulses=Counter(); led_start=None; led_low=None; led_lows=Counter(); pps=[]
    def flush(t):
        nonlocal last, overlap_ns, overlap_segments, led_start, led_low
        if t<last: raise ValueError("VCD timestamps not monotonic")
        if state.get('!')==state.get('"')=='0' and t>last:
            overlap_segments+=1; overlap_ns+=t-last
        for pin,value in updates.items():
            old=state.get(pin); state[pin]=value
            if pin in ('!','"') and old=='1' and value=='0': cs[pin]+=1
            if pin=='$' and old=='0' and value=='1':
                clock['both' if state.get('!')==state.get('"')=='0' else 'imu' if state.get('!')=='0' else 'touch' if state.get('"')=='0' else 'unselected']+=1
            if pin=='%':
                if old=='0' and value=='1':
                    if led_low is not None: led_lows[t-led_low]+=1
                    led_start=t
                elif old=='1' and value=='0':
                    if led_start is not None: pulses[t-led_start]+=1
                    led_low=t
            if pin=="'" and old=='0' and value=='1': pps.append(t)
        updates.clear(); last=t
    op=gzip.open if str(path).endswith('.gz') else open
    with op(path,'rt') as f:
        for line in f:
            line=line.strip()
            if line.startswith('#'):
                t=int(line[1:])
                if t!=time:
                    flush(time); time=t
            elif len(line)==2 and line[0] in '01xXzZ': updates[line[1]]=line[0]
    flush(time)
    return dict(duration_ns=time, cs_falls={ 'IMU':cs['!'], 'touch':cs['"'] }, cs_overlap_ns=overlap_ns, cs_overlap_segments=overlap_segments,
                spi_clk_rising_edges=dict(clock), led_high_pulses_ns=dict(pulses), led_low_gaps_ns=dict(led_lows), pps_rises=len(pps),
                pps_intervals_ns=dict(Counter(b-a for a,b in zip(pps,pps[1:]))))
if __name__=='__main__': print(json.dumps(analyze(Path(sys.argv[1])),indent=2,sort_keys=True))
