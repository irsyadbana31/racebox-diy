import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { SchematicBlueprintSchema } from '/data/user/0/id.vern.antigravity.turbo/files/home/repos/easyeda-ee-mcp/packages/shared/dist/index.js';
import { verifySchematic } from '/data/user/0/id.vern.antigravity.turbo/files/home/repos/easyeda-ee-mcp/packages/ee-verifier/dist/index.js';
import { raceboxDiyBlueprintV3 } from './racebox-diy-schematic-v3.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const outDir = resolve(here, '../output');

// Load BOM v2 footprints + LCSC codes
const bomCsv = readFileSync(resolve(here, '../bom/racebox-diy-bom-v2.csv'), 'utf8');
const bomMeta = new Map();
for (const line of bomCsv.trim().split('\n').slice(1)) {
  const m = line.match(/^([^,]+),(?:"([^"]+)"|([^,]+)),([^,]+),([^,]+)$/);
  if (!m) continue;
  for (const r of (m[2] || m[3]).split(',').map((s) => s.trim())) {
    bomMeta.set(r, { comment: m[1], footprint: m[4], lcsc: m[5] });
  }
}

function getPins(c) {
  if (c.kind === 'box') {
    return c.pins.map((p) => {
      let x = c.x, y = c.y;
      if (p.side === 'left') y = c.y + p.dy;
      else if (p.side === 'right') { x = c.x + c.w; y = c.y + p.dy; }
      else if (p.side === 'top') x = c.x + p.dx;
      else { x = c.x + p.dx; y = c.y + c.h; }
      return { ...p, number: String(p.num).split(',')[0].trim(), x, y };
    });
  }
  const h = c.kind.endsWith('_h');
  if (h) return [
    { number: '1', name: '1', side: 'left', x: c.x - 20, y: c.y },
    { number: '2', name: '2', side: 'right', x: c.x + 20, y: c.y },
  ];
  return [
    { number: '1', name: '1', side: 'top', x: c.x, y: c.y - 20 },
    { number: '2', name: '2', side: 'bottom', x: c.x, y: c.y + 20 },
  ];
}

function pointOnSeg(px, py, x1, y1, x2, y2) {
  if (x1 === x2 && px === x1 && py >= Math.min(y1, y2) && py <= Math.max(y1, y2)) return true;
  if (y1 === y2 && py === y1 && px >= Math.min(x1, x2) && px <= Math.max(x1, x2)) return true;
  return false;
}

function mapKind(c) {
  if (c.kind === 'res_h' || c.kind === 'res_v') return 'resistor';
  if (c.kind === 'cap_h' || c.kind === 'cap_v') return 'capacitor';
  if (c.kind === 'cap_pol_v') return 'cap_polarized';
  if (c.kind === 'ind_h' || c.kind === 'ind_v') return 'inductor';
  if (c.kind === 'diode_v_up') return 'diode';
  if (c.kind === 'tvs_v') return 'tvs';
  if (c.kind === 'fuse_h') return 'resistor'; // PTC fuse (2-pin passive)
  if (c.kind === 'btn_h') return 'connector'; // 2-pin tactile switch
  if (/^(J\d|J_|SW|BT1|BZ1)/.test(c.ref)) return 'connector';
  if (/^Q\d/.test(c.ref)) return 'mosfet';
  if (/^(D1|D3)/.test(c.ref)) return 'diode';
  return 'ic';
}

function guessElectricalType(c, p, netName) {
  if (p.nc) return 'nc';
  if (netName === 'GND' || p.name.includes('GND') || p.name.includes('VSS')) return 'gnd';
  if (c.kind === 'box') {
    if (/^(VCC_RF)$/.test(p.name)) return 'power_out';
    if (/^(VCC|VDD|VINA|VIN|3V3|5V)/.test(p.name)) return 'power_in';
    if (/^(VOUT|OUT|SYS|VSYS|VBUS|CELL\+|BAT\+)/.test(p.name)) return p.side === 'right' || c.ref === 'J1' || c.ref === 'J_BAT' ? 'power_out' : 'power_in';
    if (c.ref === 'Q2' && p.name === 'DRN') return 'power_out';
    if (c.ref === 'U9' && p.name === 'VCC') return 'passive';
    if (/^(SDA|SCL|IO\d|D\+|D-|IO1|IO2)/.test(p.name)) return 'bidirectional';
    if (/^(TXD|DOUT|Y |INT|SDO|T_DO|OD|OC|CLK|SCK)/.test(p.name)) return 'output';
    if (/^(RXD|DIN|A |EN|CE#|PSEL|QON#|RST|CS|MOSI|T_CLK|T_CS|T_DIN|LED|OE#|TS|FB|GATE)/.test(p.name)) return 'input';
  }
  return 'passive';
}

const SHEET_ROLES = ['input', 'power', 'processing', 'interface', 'output', 'output'];
const netMap = new Map();
const blocks = [];

raceboxDiyBlueprintV3.sheets.forEach((s, idx) => {
  const segs = [];
  for (const w of s.wires) {
    for (let i = 0; i < w.pts.length - 1; i++) {
      segs.push({ net: w.net, x1: w.pts[i][0], y1: w.pts[i][1], x2: w.pts[i + 1][0], y2: w.pts[i + 1][1] });
    }
  }
  const components = s.components.map((c) => {
    const meta = bomMeta.get(c.ref);
    const pins = getPins(c).map((p) => {
      const hitSeg = p.nc ? null : segs.find((sg) => pointOnSeg(p.x, p.y, sg.x1, sg.y1, sg.x2, sg.y2));
      const netName = hitSeg ? hitSeg.net : null;
      if (netName) {
        if (!netMap.has(netName)) netMap.set(netName, []);
        netMap.get(netName).push({ ref: c.ref, pin: p.number });
      }
      return {
        number: p.number,
        name: p.name,
        side: p.side,
        electricalType: guessElectricalType(c, p, netName),
      };
    });
    return {
      ref: c.ref,
      kind: mapKind(c),
      value: c.value,
      footprint: meta?.footprint || (c.ref === 'J_BAT' ? 'PAD-2P-BAT' : 'HDR-14P-2.54'),
      ...(meta?.lcsc ? { lcsc: meta.lcsc } : {}),
      ...(c.note ? { partName: c.note } : {}),
      pins,
    };
  });

  blocks.push({
    id: s.id,
    title: s.title,
    role: SHEET_ROLES[idx] || 'output',
    column: idx % 3,
    components,
  });
});

// Deduplicate connections per net & classify power/gnd/signal
const nets = [...netMap.entries()].map(([name, conns]) => {
  const seen = new Set();
  const connections = conns.filter((c) => {
    const k = `${c.ref}:${c.pin}`;
    if (seen.has(k)) return false;
    seen.add(k);
    return true;
  });
  let kind = 'signal';
  if (name === 'GND') kind = 'gnd';
  else if (/^(VBUS|VBAT_PROT|BAT_RAW|BAT_FUSED|VSYS|3V3_SYS|3V3_RF|3V3_RF_IN|5V_LCD|V_BCKP|CHG_REGN|VCC_RF|DW01_VCC)$/.test(name)) {
    kind = 'power';
  }
  return { name, kind, connections };
});

// Explicit schema validation + ERC check
const rawBp = {
  title: raceboxDiyBlueprintV3.title,
  revision: raceboxDiyBlueprintV3.revision,
  author: raceboxDiyBlueprintV3.author,
  paper: 'A3',
  blocks,
  nets,
};

const parsed = SchematicBlueprintSchema.parse(rawBp);
const report = verifySchematic(parsed);

const elecErrors = report.diagnostics.filter((d) => d.category !== 'layout' && d.severity === 'error');
const elecWarnings = report.diagnostics.filter((d) => d.category !== 'layout' && d.severity === 'warning');

const outJson = resolve(outDir, 'racebox-diy-blueprint-v2.json');
writeFileSync(outJson, JSON.stringify(parsed, null, 2), 'utf8');

const lines = [
  `RaceBox DIY Compact — Schematic v3 / Blueprint v2 ERC Verification Report`,
  `Generated: 2026-12-22 | Source: racebox-diy-schematic-v3.mjs (Single Source of Truth)`,
  `Total blocks (sheets): ${blocks.length} | Total symbols: ${blocks.reduce((a, b) => a + b.components.length, 0)} | Total nets: ${nets.length}`,
  `Electrical Errors: ${elecErrors.length} | Electrical Warnings: ${elecWarnings.length}`,
  ...elecErrors.map((d) => `  [ERROR] ${d.code}: ${d.message}`),
  ...elecWarnings.map((d) => `  [WARN] ${d.code}: ${d.message}`),
];
const reportText = lines.join('\n') + '\n';
writeFileSync(resolve(outDir, 'v3/erc-verification-report-v3.txt'), reportText, 'utf8');
console.log(reportText);
console.log('Saved blueprint:', outJson);
