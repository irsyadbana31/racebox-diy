"""Reference policy for bounded I2C recovery, not ESP-IDF native peripheral or wired fault emulation."""
import json,pathlib
P=pathlib.Path(__file__).resolve().parent
class Bus:
 def __init__(self,release_at=None,scl_stuck=False,nack=False):
  self.release_at=release_at;self.scl_stuck=scl_stuck;self.nack=nack;self.pulses=0;self.stop=False
 def sda_released(self):return self.release_at is not None and self.pulses>=self.release_at
 def recover(self):
  # No infinite wait or driven-high contention; logical released SCL is sampled.
  if self.scl_stuck:return False
  while not self.sda_released() and self.pulses<9:self.pulses+=1
  self.stop=self.sda_released()
  return self.stop
 def probe(self):return self.stop and not self.nack
checks={}
for at in [0,1,5,9,None]:
 b=Bus(at);ok=b.recover();assert ok==(at is not None) and b.pulses==(9 if at is None else at);checks[f'SDA_release_after_{at}']=dict(recovered=ok,pulses=b.pulses,stop=b.stop)
b=Bus(0,scl_stuck=True);assert not b.recover() and b.pulses==0;checks['SCL_stuck_low']='bounded failure'
b=Bus(1,nack=True);assert b.recover() and not b.probe();checks['NACK_after_recovery']='failure, never report success'
(P/'i2c_recovery_fixture.json').write_text(json.dumps(dict(scope='Reference state fixture only; actual driver recovery and analog low-level timing not exercised.',checks=checks),indent=2));print(json.dumps(checks,indent=2))
