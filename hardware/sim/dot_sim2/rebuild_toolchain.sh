#!/usr/bin/env bash
# User-space, headless source build on Debian 13 x86_64. No sudo or repo writes.
set -euo pipefail
: "${SIM2_DEV_ROOT:?Set to a writable absolute directory}"
D=$SIM2_DEV_ROOT; mkdir -p "$D"/{downloads,debroot,prefix,tools,build,logs}
python3 -m venv "$D/venv"
"$D/venv/bin/pip" install --no-cache-dir cmake ninja numpy scipy scikit-rf gerbonara shapely matplotlib h5py Cython setuptools setuptools_scm wheel
S="$D/tools/openEMS-Project"; P="$D/prefix"; R="$D/debroot/usr"
if [[ ! -d "$S/.git" ]]; then
 git clone https://github.com/thliebig/openEMS-Project.git "$S"
 git -C "$S" checkout f8375530ec6d85354495374125715657cde32a17
 git -C "$S" submodule update --init --recursive
fi
if [[ ! -d "$D/tools/gerber2ems/.git" ]]; then
 git clone https://github.com/antmicro/gerber2ems.git "$D/tools/gerber2ems"
 git -C "$D/tools/gerber2ems" checkout 487f5478ff29cb54a08aacdbd948753000ba0773
fi
curl -fsSL --retry 2 https://deb.debian.org/debian/dists/trixie/main/binary-amd64/Packages.xz -o "$D/downloads/Packages.xz"
python3 - "$D" <<'PY'
import sys,pathlib,lzma,subprocess,hashlib,concurrent.futures
D=pathlib.Path(sys.argv[1]); idx={}
for p in lzma.open(D/'downloads/Packages.xz','rt').read().split('\n\n'):
 d=dict(x.split(': ',1) for x in p.splitlines() if ': ' in x and not x.startswith(' '))
 if 'Package' in d:idx[d['Package']]=d
names='libboost1.83-dev libboost-thread1.83-dev libboost-thread1.83.0 libboost-date-time1.83-dev libboost-date-time1.83.0 libboost-serialization1.83-dev libboost-serialization1.83.0 libboost-chrono1.83-dev libboost-chrono1.83.0t64 libboost-program-options1.83-dev libboost-program-options1.83.0 libboost-atomic1.83-dev libboost-atomic1.83.0 libboost-system1.83-dev libboost-system1.83.0 libtinyxml-dev libtinyxml2.6.2v5 libhdf5-dev libhdf5-310 libhdf5-hl-310 libhdf5-fortran-310 libhdf5-hl-fortran-310 libhdf5-cpp-310 libhdf5-hl-cpp-310 hdf5-helpers zlib1g-dev zlib1g libaec-dev libaec0 libsz2 libjpeg62-turbo-dev libjpeg62-turbo libssl-dev libssl3t64 libcurl4-openssl-dev libcurl4t64'.split()
def get(n):
 d=idx[n]; f=D/'downloads'/pathlib.Path(d['Filename']).name
 if not f.exists():subprocess.run(['curl','-fsSL','--retry','2','https://deb.debian.org/debian/'+d['Filename'],'-o',str(f)],check=True)
 assert hashlib.sha256(f.read_bytes()).hexdigest()==d['SHA256']; return n,f,d['Version']
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
 for n,f,v in ex.map(get,names):subprocess.run(['dpkg-deb','-x',str(f),str(D/'debroot')],check=True);print(n,v)
PY
export PATH="$D/venv/bin:$PATH" LD_LIBRARY_PATH="$P/lib:$R/lib/x86_64-linux-gnu:$R/lib/x86_64-linux-gnu/hdf5/serial" CPLUS_INCLUDE_PATH="$R/include:$R/include/hdf5/serial" C_INCLUDE_PATH="$R/include:$R/include/hdf5/serial" LIBRARY_PATH="$P/lib:$R/lib/x86_64-linux-gnu:$R/lib/x86_64-linux-gnu/hdf5/serial" CSXCAD_INSTALL_PATH="$P" OPENEMS_INSTALL_PATH="$P" CC=gcc CXX=g++
common=(-G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX="$P" -DCMAKE_POLICY_VERSION_MINIMUM=3.5 -DCMAKE_PREFIX_PATH="$P;$R;$R/lib/x86_64-linux-gnu" -DCMAKE_INCLUDE_PATH="$R/include;$R/include/hdf5/serial" -DCMAKE_LIBRARY_PATH="$R/lib/x86_64-linux-gnu;$R/lib/x86_64-linux-gnu/hdf5/serial" -DCMAKE_INSTALL_RPATH="$P/lib;$R/lib/x86_64-linux-gnu")
hdf=(-DHDF5_ROOT="$R" -DHDF5_C_INCLUDE_DIR="$R/include/hdf5/serial" -DHDF5_hdf5_LIBRARY_RELEASE="$R/lib/x86_64-linux-gnu/libhdf5_serial.so" -DHDF5_hdf5_hl_LIBRARY_RELEASE="$R/lib/x86_64-linux-gnu/libhdf5_serial_hl.so" -DTinyXML_INCLUDE_DIR="$R/include" -DTinyXML_LIBRARY="$R/lib/x86_64-linux-gnu/libtinyxml.so")
cmake -S "$S/fparser" -B "$D/build/fparser" "${common[@]}"; cmake --build "$D/build/fparser" -j 6; cmake --install "$D/build/fparser"
cmake -S "$S/CSXCAD" -B "$D/build/csxcad" "${common[@]}" "${hdf[@]}" -DFPARSER_ROOT_DIR="$P"; cmake --build "$D/build/csxcad" -j 6; cmake --install "$D/build/csxcad"
cmake -S "$S/openEMS" -B "$D/build/openems" "${common[@]}" "${hdf[@]}" -DFPARSER_ROOT_DIR="$P" -DCSXCAD_ROOT_DIR="$P" -DBOOST_ROOT="$R" -DBoost_DIR="$R/lib/x86_64-linux-gnu/cmake/Boost-1.83.0" -DENABLE_HIP=OFF -DENABLE_SYCL=OFF -DENABLE_METAL=OFF; cmake --build "$D/build/openems" -j 6; cmake --install "$D/build/openems"
"$D/venv/bin/pip" install --no-build-isolation --no-deps "$S/CSXCAD/python" "$S/openEMS/python" "$D/tools/gerber2ems"
"$D/venv/bin/pip" install coloredlogs nanomesh 'pyserde[yaml]' typer vtk
"$D/venv/bin/python" -c 'import CSXCAD,openEMS,skrf,gerbonara; print(CSXCAD.__version__,openEMS.__version__,skrf.__version__,gerbonara.__version__)'
