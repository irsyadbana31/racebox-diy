from pathlib import Path
from hashlib import sha256
import json
files={p.name:{'bytes':p.stat().st_size,'sha256':sha256(p.read_bytes()).hexdigest()} for p in sorted(Path('.').iterdir()) if p.is_file() and p.name!='manifest.json'}
Path('manifest.json').write_text(json.dumps(dict(phase='5.6',files=files),indent=2)+'\n')
print(len(files))
