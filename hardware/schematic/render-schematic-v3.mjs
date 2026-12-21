import { mkdirSync, writeFileSync, readFileSync, copyFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { execFileSync } from 'node:child_process';
import { raceboxDiyBlueprintV3 } from './racebox-diy-schematic-v3.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const outDir = resolve(here, '../output/v3');
mkdirSync(outDir, { recursive: true });

const esc = (s) =>
  String(s)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');

const FONT_STACK = `'DejaVu Sans', 'Liberation Sans', 'Helvetica Neue', Arial, sans-serif`;
const MONO_STACK = `'DejaVu Sans Mono', 'Liberation Mono', monospace`;

// ---------------------------------------------------------------------------
// Component pin coordinates (matches geometry checker exactly)
// ---------------------------------------------------------------------------
function getPins(c) {
  if (c.kind === 'box') {
    return c.pins.map((p) => {
      if (p.side === 'left') return { ...p, x: c.x, y: c.y + p.dy };
      if (p.side === 'right') return { ...p, x: c.x + c.w, y: c.y + p.dy };
      if (p.side === 'top') return { ...p, x: c.x + p.dx, y: c.y };
      return { ...p, x: c.x + p.dx, y: c.y + c.h };
    });
  }
  const h = c.kind.endsWith('_h');
  if (h) return [{ name: '1', x: c.x - 20, y: c.y }, { name: '2', x: c.x + 20, y: c.y }];
  return [{ name: '1', x: c.x, y: c.y - 20 }, { name: '2', x: c.x, y: c.y + 20 }];
}

function pointOnSeg(px, py, x1, y1, x2, y2) {
  if (x1 === x2 && px === x1 && py >= Math.min(y1, y2) && py <= Math.max(y1, y2)) return true;
  if (y1 === y2 && py === y1 && px >= Math.min(x1, x2) && px <= Math.max(x1, x2)) return true;
  return false;
}

// ---------------------------------------------------------------------------
// Automated Geometry + Electrical Integrity Audit
// ---------------------------------------------------------------------------
function auditSheet(s) {
  const issues = [];
  const segs = [];
  for (const w of s.wires) {
    for (let i = 0; i < w.pts.length - 1; i++) {
      const [x1, y1] = w.pts[i];
      const [x2, y2] = w.pts[i + 1];
      if (x1 !== x2 && y1 !== y2) issues.push(`DIAGONAL wire ${w.net}: (${x1},${y1})->(${x2},${y2})`);
      segs.push({ net: w.net, x1, y1, x2, y2 });
    }
  }
  for (const c of s.components) {
    for (const p of getPins(c)) {
      if (p.nc) continue;
      if (!segs.some((sg) => pointOnSeg(p.x, p.y, sg.x1, sg.y1, sg.x2, sg.y2))) {
        issues.push(`UNCONNECTED pin ${c.ref}.${p.num || p.name} @ (${p.x},${p.y})`);
      }
    }
  }
  for (const f of s.flags) {
    if (!segs.some((sg) => pointOnSeg(f.x, f.y, sg.x1, sg.y1, sg.x2, sg.y2))) {
      issues.push(`UNCONNECTED flag ${f.type} ${f.net || ''} @ (${f.x},${f.y})`);
    }
  }
  for (const c of s.components) {
    if (c.kind !== 'box') continue;
    for (const sg of segs) {
      const minX = Math.min(sg.x1, sg.x2), maxX = Math.max(sg.x1, sg.x2);
      const minY = Math.min(sg.y1, sg.y2), maxY = Math.max(sg.y1, sg.y2);
      if (sg.y1 === sg.y2 && sg.y1 > c.y && sg.y1 < c.y + c.h && maxX > c.x && minX < c.x + c.w) {
        issues.push(`WIRE THRU BOX ${c.ref}: ${sg.net} (${sg.x1},${sg.y1})-(${sg.x2},${sg.y2})`);
      }
      if (sg.x1 === sg.x2 && sg.x1 > c.x && sg.x1 < c.x + c.w && maxY > c.y && minY < c.y + c.h) {
        issues.push(`WIRE THRU BOX ${c.ref}: ${sg.net} (${sg.x1},${sg.y1})-(${sg.x2},${sg.y2})`);
      }
    }
  }
  for (let i = 0; i < segs.length; i++) {
    for (let j = i + 1; j < segs.length; j++) {
      const a = segs[i], b = segs[j];
      if (a.net === b.net) continue;
      if (a.y1 === a.y2 && b.y1 === b.y2 && a.y1 === b.y1) {
        const lo = Math.max(Math.min(a.x1, a.x2), Math.min(b.x1, b.x2));
        const hi = Math.min(Math.max(a.x1, a.x2), Math.max(b.x1, b.x2));
        if (lo <= hi) issues.push(`COLLINEAR SHORT: ${a.net} vs ${b.net} @ y=${a.y1}`);
      }
      if (a.x1 === a.x2 && b.x1 === b.x2 && a.x1 === b.x1) {
        const lo = Math.max(Math.min(a.y1, a.y2), Math.min(b.y1, b.y2));
        const hi = Math.min(Math.max(a.y1, a.y2), Math.max(b.y1, b.y2));
        if (lo <= hi) issues.push(`COLLINEAR SHORT: ${a.net} vs ${b.net} @ x=${a.x1}`);
      }
      if (
        pointOnSeg(a.x1, a.y1, b.x1, b.y1, b.x2, b.y2) ||
        pointOnSeg(a.x2, a.y2, b.x1, b.y1, b.x2, b.y2) ||
        pointOnSeg(b.x1, b.y1, a.x1, a.y1, a.x2, a.y2) ||
        pointOnSeg(b.x2, b.y2, a.x1, a.y1, a.x2, a.y2)
      ) {
        issues.push(`NET TOUCH SHORT: ${a.net} vs ${b.net}`);
      }
    }
  }
  return issues;
}

// ---------------------------------------------------------------------------
// Crisp EE Symbol Renderers
// ---------------------------------------------------------------------------
function drawRedX(x, y, r = 4) {
  return `<g stroke="#dc2626" stroke-width="1.6" stroke-linecap="round"><line x1="${x - r}" y1="${y - r}" x2="${x + r}" y2="${y + r}"/><line x1="${x + r}" y1="${y - r}" x2="${x - r}" y2="${y + r}"/></g>`;
}

function renderComponent(c) {
  const out = [`<g class="comp" data-ref="${esc(c.ref)}">`];
  const { x, y } = c;

  if (c.kind === 'box') {
    const { w, h } = c;
    // Slight soft shadow + crisp cream IC body
    out.push(`<rect x="${x + 2}" y="${y + 2}" width="${w}" height="${h}" rx="3" fill="#e2e8f0" opacity="0.65"/>`);
    out.push(`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="3" fill="#fffdf7" stroke="#1e293b" stroke-width="1.6"/>`);
    // Header label above box — cleanly split around active top pins so wires NEVER cross text!
    const topActive = c.pins.filter((p) => p.side === 'top' && !p.nc);
    const botPins = c.pins.filter((p) => p.side === 'bottom');
    const hdrY = y - 10;
    if (topActive.length === 0) {
      const hasTopNc = c.pins.some((p) => p.side === 'top' && p.nc);
      const hy = hasTopNc ? y - 34 : y - 22;
      out.push(`<text x="${x}" y="${hy}" font-size="11" font-weight="bold" fill="#0f172a" font-family="${FONT_STACK}">${esc(c.ref)}</text>`);
      out.push(`<text x="${x + c.ref.length * 7.2 + 8}" y="${hy}" font-size="10.2" font-weight="600" fill="#1d4ed8" font-family="${FONT_STACK}">${esc(c.value)}</text>`);
      if (c.lcsc && c.lcsc !== 'MANUAL') {
        out.push(`<text x="${x}" y="${hy + 12}" font-size="8" fill="#64748b" font-family="${MONO_STACK}">${esc(c.lcsc)}</text>`);
      } else if (c.lcsc === 'MANUAL') {
        out.push(`<text x="${x}" y="${hy + 12}" font-size="7.8" font-weight="bold" fill="#b45309" font-family="${MONO_STACK}">MANUAL / NON-PCBA</text>`);
      }
    } else if (topActive.length === 1) {
      const px = x + topActive[0].dx;
      // Put ref + lcsc LEFT of the top wire, value RIGHT of the top wire
      out.push(`<text x="${px - 10}" y="${hdrY - 11}" font-size="11" font-weight="bold" fill="#0f172a" text-anchor="end" font-family="${FONT_STACK}">${esc(c.ref)}</text>`);
      if (c.lcsc && c.lcsc !== 'MANUAL') {
        out.push(`<text x="${px - 10}" y="${hdrY}" font-size="7.8" fill="#64748b" text-anchor="end" font-family="${MONO_STACK}">${esc(c.lcsc)}</text>`);
      } else if (c.lcsc === 'MANUAL') {
        out.push(`<text x="${px - 10}" y="${hdrY}" font-size="7.2" font-weight="bold" fill="#b45309" text-anchor="end" font-family="${MONO_STACK}">MANUAL</text>`);
      }
      out.push(`<text x="${px + 10}" y="${hdrY - 6}" font-size="9.8" font-weight="600" fill="#1d4ed8" text-anchor="start" font-family="${FONT_STACK}">${esc(c.value)}</text>`);
    } else {
      // 2+ active top pins (U3, U4, U5, U6): place ref/value/lcsc cleanly LEFT of leftmost top wire
      const minPx = Math.min(...topActive.map((p) => x + p.dx));
      out.push(`<text x="${minPx - 12}" y="${hdrY - 15}" font-size="10.8" font-weight="bold" fill="#0f172a" text-anchor="end" font-family="${FONT_STACK}">${esc(c.ref)}</text>`);
      out.push(`<text x="${minPx - 12}" y="${hdrY - 3}" font-size="9.2" font-weight="600" fill="#1d4ed8" text-anchor="end" font-family="${FONT_STACK}">${esc(c.value)}</text>`);
      if (c.lcsc && c.lcsc !== 'MANUAL') {
        out.push(`<text x="${minPx - 12}" y="${hdrY + 7}" font-size="7.5" fill="#64748b" text-anchor="end" font-family="${MONO_STACK}">${esc(c.lcsc)}</text>`);
      }
    }
    if (c.note) {
      if (botPins.length === 0) {
        out.push(`<text x="${x + w / 2}" y="${y + h + 13}" font-size="8.1" font-style="italic" fill="#475569" text-anchor="middle" font-family="${FONT_STACK}">${esc(c.note)}</text>`);
      } else {
        // Place note cleanly LEFT of leftmost bottom pin so GND wires never cross text
        const minBx = Math.min(...botPins.map((p) => x + p.dx));
        const anchor = minBx - x > 48 ? 'end' : 'start';
        const nx = minBx - x > 48 ? minBx - 12 : Math.max(...botPins.map((p) => x + p.dx)) + 14;
        out.push(`<text x="${nx}" y="${y + h + 13}" font-size="7.8" font-style="italic" fill="#475569" text-anchor="${anchor}" font-family="${FONT_STACK}">${esc(c.note)}</text>`);
      }
    }
    // Pins
    for (const p of c.pins) {
      if (p.side === 'left') {
        const py = y + p.dy;
        out.push(`<line x1="${x}" y1="${py}" x2="${x - 6}" y2="${py}" stroke="${p.nc ? '#94a3b8' : '#15803d'}" stroke-width="1.3"/>`);
        out.push(`<text x="${x + 6}" y="${py + 3.5}" font-size="9.5" fill="${p.nc ? '#64748b' : '#0f172a'}" font-family="${FONT_STACK}">${esc(p.name)}</text>`);
        out.push(`<text x="${x - 8}" y="${py - 3.5}" font-size="7.6" fill="#475569" text-anchor="end" font-family="${MONO_STACK}">${esc(p.num)}</text>`);
        if (p.nc) out.push(drawRedX(x - 10, py));
      } else if (p.side === 'right') {
        const py = y + p.dy;
        out.push(`<line x1="${x + w}" y1="${py}" x2="${x + w + 6}" y2="${py}" stroke="${p.nc ? '#94a3b8' : '#15803d'}" stroke-width="1.3"/>`);
        out.push(`<text x="${x + w - 6}" y="${py + 3.5}" font-size="9.5" fill="${p.nc ? '#64748b' : '#0f172a'}" text-anchor="end" font-family="${FONT_STACK}">${esc(p.name)}</text>`);
        out.push(`<text x="${x + w + 8}" y="${py - 3.5}" font-size="7.6" fill="#475569" text-anchor="start" font-family="${MONO_STACK}">${esc(p.num)}</text>`);
        if (p.nc) out.push(drawRedX(x + w + 10, py));
      } else if (p.side === 'top') {
        const px = x + p.dx;
        out.push(`<line x1="${px}" y1="${y}" x2="${px}" y2="${y - 6}" stroke="${p.nc ? '#94a3b8' : '#15803d'}" stroke-width="1.3"/>`);
        out.push(`<text x="${px}" y="${y + 12}" font-size="8.7" fill="${p.nc ? '#64748b' : '#0f172a'}" text-anchor="middle" font-family="${FONT_STACK}">${esc(p.name)}</text>`);
        out.push(`<text x="${px + 4}" y="${y - 7}" font-size="7.2" fill="#475569" text-anchor="start" font-family="${MONO_STACK}">${esc(p.num)}</text>`);
        if (p.nc) out.push(drawRedX(px, y - 10));
      } else {
        const px = x + p.dx;
        out.push(`<line x1="${px}" y1="${y + h}" x2="${px}" y2="${y + h + 6}" stroke="${p.nc ? '#94a3b8' : '#15803d'}" stroke-width="1.3"/>`);
        out.push(`<text x="${px}" y="${y + h - 5}" font-size="8.7" fill="${p.nc ? '#64748b' : '#0f172a'}" text-anchor="middle" font-family="${FONT_STACK}">${esc(p.name)}</text>`);
        out.push(`<text x="${px + 5}" y="${y + h + 10}" font-size="7.2" fill="#475569" text-anchor="start" font-family="${MONO_STACK}">${esc(p.num)}</text>`);
        if (p.nc) out.push(drawRedX(px, y + h + 10));
      }
    }
  } else if (c.kind === 'res_h') {
    out.push(`<path d="M ${x - 20} ${y} L ${x - 13} ${y} L ${x - 10} ${y - 5} L ${x - 5} ${y + 5} L ${x} ${y - 5} L ${x + 5} ${y + 5} L ${x + 10} ${y - 5} L ${x + 13} ${y} L ${x + 20} ${y}" fill="none" stroke="#1e293b" stroke-width="1.5" stroke-linejoin="round"/>`);
    out.push(`<text x="${x}" y="${y - 10}" font-size="9.5" font-weight="bold" fill="#0f172a" text-anchor="middle" font-family="${FONT_STACK}">${esc(c.ref)}</text>`);
    out.push(`<text x="${x}" y="${y + 15}" font-size="8.6" fill="#1d4ed8" text-anchor="middle" font-family="${FONT_STACK}">${esc(c.value)}</text>`);
    if (c.note) out.push(`<text x="${x}" y="${y + 25}" font-size="7.2" font-style="italic" fill="#64748b" text-anchor="middle" font-family="${FONT_STACK}">${esc(c.note)}</text>`);
  } else if (c.kind === 'res_v') {
    out.push(`<path d="M ${x} ${y - 20} L ${x} ${y - 13} L ${x + 5} ${y - 10} L ${x - 5} ${y - 5} L ${x + 5} ${y} L ${x - 5} ${y + 5} L ${x + 5} ${y + 10} L ${x} ${y + 13} L ${x} ${y + 20}" fill="none" stroke="#1e293b" stroke-width="1.5" stroke-linejoin="round"/>`);
    out.push(`<text x="${x + 9}" y="${y - 4}" font-size="9.2" font-weight="bold" fill="#0f172a" font-family="${FONT_STACK}">${esc(c.ref)}</text>`);
    out.push(`<text x="${x + 9}" y="${y + 6}" font-size="8.4" fill="#1d4ed8" font-family="${FONT_STACK}">${esc(c.value)}</text>`);
    if (c.note) out.push(`<text x="${x + 9}" y="${y + 16}" font-size="7.2" font-style="italic" fill="#64748b" font-family="${FONT_STACK}">${esc(c.note)}</text>`);
  } else if (c.kind === 'cap_v' || c.kind === 'cap_pol_v') {
    out.push(`<line x1="${x}" y1="${y - 20}" x2="${x}" y2="${y - 4}" stroke="#1e293b" stroke-width="1.5"/>`);
    out.push(`<line x1="${x - 10}" y1="${y - 4}" x2="${x + 10}" y2="${y - 4}" stroke="#1e293b" stroke-width="2.1"/>`);
    if (c.kind === 'cap_pol_v') {
      out.push(`<path d="M ${x - 10} ${y + 6} Q ${x} ${y + 1} ${x + 10} ${y + 6}" fill="none" stroke="#1e293b" stroke-width="2.1"/>`);
      out.push(`<text x="${x - 14}" y="${y - 7}" font-size="9" font-weight="bold" fill="#b91c1c" font-family="${FONT_STACK}">+</text>`);
    } else {
      out.push(`<line x1="${x - 10}" y1="${y + 4}" x2="${x + 10}" y2="${y + 4}" stroke="#1e293b" stroke-width="2.1"/>`);
    }
    out.push(`<line x1="${x}" y1="${y + 4}" x2="${x}" y2="${y + 20}" stroke="#1e293b" stroke-width="1.5"/>`);
    out.push(`<text x="${x + 13}" y="${y - 3}" font-size="9.2" font-weight="bold" fill="#0f172a" font-family="${FONT_STACK}">${esc(c.ref)}</text>`);
    out.push(`<text x="${x + 13}" y="${y + 7}" font-size="8.2" fill="#1d4ed8" font-family="${FONT_STACK}">${esc(c.value)}</text>`);
    if (c.note) out.push(`<text x="${x + 13}" y="${y + 17}" font-size="7.2" font-style="italic" fill="#64748b" font-family="${FONT_STACK}">${esc(c.note)}</text>`);
  } else if (c.kind === 'cap_h') {
    out.push(`<line x1="${x - 20}" y1="${y}" x2="${x - 4}" y2="${y}" stroke="#1e293b" stroke-width="1.5"/>`);
    out.push(`<line x1="${x - 4}" y1="${y - 10}" x2="${x - 4}" y2="${y + 10}" stroke="#1e293b" stroke-width="2.1"/>`);
    out.push(`<line x1="${x + 4}" y1="${y - 10}" x2="${x + 4}" y2="${y + 10}" stroke="#1e293b" stroke-width="2.1"/>`);
    out.push(`<line x1="${x + 4}" y1="${y}" x2="${x + 20}" y2="${y}" stroke="#1e293b" stroke-width="1.5"/>`);
    out.push(`<text x="${x}" y="${y - 14}" font-size="9.2" font-weight="bold" fill="#0f172a" text-anchor="middle" font-family="${FONT_STACK}">${esc(c.ref)}</text>`);
    out.push(`<text x="${x}" y="${y + 20}" font-size="8.2" fill="#1d4ed8" text-anchor="middle" font-family="${FONT_STACK}">${esc(c.value)}</text>`);
    if (c.note) out.push(`<text x="${x}" y="${y + 30}" font-size="7.2" font-style="italic" fill="#64748b" text-anchor="middle" font-family="${FONT_STACK}">${esc(c.note)}</text>`);
  } else if (c.kind === 'ind_h') {
    out.push(`<path d="M ${x - 20} ${y} L ${x - 16} ${y} A 4 5 0 0 1 ${x - 8} ${y} A 4 5 0 0 1 ${x} ${y} A 4 5 0 0 1 ${x + 8} ${y} A 4 5 0 0 1 ${x + 16} ${y} L ${x + 20} ${y}" fill="none" stroke="#1e293b" stroke-width="1.6"/>`);
    out.push(`<text x="${x}" y="${y - 10}" font-size="9.5" font-weight="bold" fill="#0f172a" text-anchor="middle" font-family="${FONT_STACK}">${esc(c.ref)}</text>`);
    out.push(`<text x="${x}" y="${y + 15}" font-size="8.4" fill="#1d4ed8" text-anchor="middle" font-family="${FONT_STACK}">${esc(c.value)}</text>`);
    if (c.note) out.push(`<text x="${x}" y="${y + 25}" font-size="7.2" font-style="italic" fill="#64748b" text-anchor="middle" font-family="${FONT_STACK}">${esc(c.note)}</text>`);
  } else if (c.kind === 'ind_v') {
    out.push(`<path d="M ${x} ${y - 20} L ${x} ${y - 16} A 5 4 0 0 1 ${x} ${y - 8} A 5 4 0 0 1 ${x} ${y} A 5 4 0 0 1 ${x} ${y + 8} A 5 4 0 0 1 ${x} ${y + 16} L ${x} ${y + 20}" fill="none" stroke="#1e293b" stroke-width="1.6"/>`);
    out.push(`<text x="${x + 10}" y="${y - 4}" font-size="9.2" font-weight="bold" fill="#0f172a" font-family="${FONT_STACK}">${esc(c.ref)}</text>`);
    out.push(`<text x="${x + 10}" y="${y + 6}" font-size="8.2" fill="#1d4ed8" font-family="${FONT_STACK}">${esc(c.value)}</text>`);
    if (c.note) out.push(`<text x="${x + 10}" y="${y + 16}" font-size="7.2" font-style="italic" fill="#64748b" font-family="${FONT_STACK}">${esc(c.note)}</text>`);
  } else if (c.kind === 'diode_v_up') {
    // Anode at bottom (y+20), Cathode bar at top (y-8)
    out.push(`<line x1="${x}" y1="${y - 20}" x2="${x}" y2="${y - 8}" stroke="#1e293b" stroke-width="1.5"/>`);
    out.push(`<line x1="${x - 9}" y1="${y - 8}" x2="${x + 9}" y2="${y - 8}" stroke="#1e293b" stroke-width="2.1"/>`);
    out.push(`<polygon points="${x},${y - 8} ${x - 8},${y + 7} ${x + 8},${y + 7}" fill="#e2e8f0" stroke="#1e293b" stroke-width="1.5"/>`);
    out.push(`<line x1="${x}" y1="${y + 7}" x2="${x}" y2="${y + 20}" stroke="#1e293b" stroke-width="1.5"/>`);
    if (c.value.includes('SS34')) {
      // Schottky wings
      out.push(`<path d="M ${x - 9} ${y - 8} L ${x - 9} ${y - 5} L ${x - 12} ${y - 5} M ${x + 9} ${y - 8} L ${x + 9} ${y - 11} L ${x + 12} ${y - 11}" fill="none" stroke="#1e293b" stroke-width="1.4"/>`);
    }
    out.push(`<text x="${x + 14}" y="${y - 4}" font-size="9.2" font-weight="bold" fill="#0f172a" font-family="${FONT_STACK}">${esc(c.ref)}</text>`);
    out.push(`<text x="${x + 14}" y="${y + 6}" font-size="8.2" fill="#1d4ed8" font-family="${FONT_STACK}">${esc(c.value)}</text>`);
    if (c.note) out.push(`<text x="${x + 14}" y="${y + 16}" font-size="7.2" font-style="italic" fill="#64748b" font-family="${FONT_STACK}">${esc(c.note)}</text>`);
  } else if (c.kind === 'tvs_v') {
    out.push(`<line x1="${x}" y1="${y - 20}" x2="${x}" y2="${y - 10}" stroke="#1e293b" stroke-width="1.5"/>`);
    out.push(`<polygon points="${x - 7},${y - 10} ${x + 7},${y - 10} ${x},${y}" fill="#e2e8f0" stroke="#1e293b" stroke-width="1.4"/>`);
    out.push(`<polygon points="${x - 7},${y + 10} ${x + 7},${y + 10} ${x},${y}" fill="#e2e8f0" stroke="#1e293b" stroke-width="1.4"/>`);
    out.push(`<path d="M ${x - 9} ${y - 3} L ${x - 6} ${y} L ${x + 6} ${y} L ${x + 9} ${y + 3}" fill="none" stroke="#1e293b" stroke-width="1.6"/>`);
    out.push(`<line x1="${x}" y1="${y + 10}" x2="${x}" y2="${y + 20}" stroke="#1e293b" stroke-width="1.5"/>`);
    out.push(`<text x="${x + 12}" y="${y - 3}" font-size="9" font-weight="bold" fill="#0f172a" font-family="${FONT_STACK}">${esc(c.ref)}</text>`);
    out.push(`<text x="${x + 12}" y="${y + 7}" font-size="7.8" fill="#1d4ed8" font-family="${FONT_STACK}">${esc(c.value)}</text>`);
    if (c.note) out.push(`<text x="${x + 12}" y="${y + 17}" font-size="7" font-style="italic" fill="#64748b" font-family="${FONT_STACK}">${esc(c.note)}</text>`);
  } else if (c.kind === 'fuse_h') {
    out.push(`<rect x="${x - 16}" y="${y - 7}" width="32" height="14" rx="2" fill="#fffdf7" stroke="#1e293b" stroke-width="1.5"/>`);
    out.push(`<path d="M ${x - 20} ${y} L ${x - 16} ${y} C ${x - 8} ${y - 9}, ${x} ${y + 9}, ${x + 16} ${y} L ${x + 20} ${y}" fill="none" stroke="#1e293b" stroke-width="1.5"/>`);
    out.push(`<text x="${x}" y="${y - 12}" font-size="9.5" font-weight="bold" fill="#0f172a" text-anchor="middle" font-family="${FONT_STACK}">${esc(c.ref)}</text>`);
    out.push(`<text x="${x}" y="${y + 19}" font-size="8.2" fill="#1d4ed8" text-anchor="middle" font-family="${FONT_STACK}">${esc(c.value)}</text>`);
    if (c.note) out.push(`<text x="${x}" y="${y + 29}" font-size="7.2" font-style="italic" fill="#64748b" text-anchor="middle" font-family="${FONT_STACK}">${esc(c.note)}</text>`);
  } else if (c.kind === 'btn_h') {
    out.push(`<line x1="${x - 20}" y1="${y}" x2="${x - 11}" y2="${y}" stroke="#1e293b" stroke-width="1.5"/>`);
    out.push(`<line x1="${x + 11}" y1="${y}" x2="${x + 20}" y2="${y}" stroke="#1e293b" stroke-width="1.5"/>`);
    out.push(`<circle cx="${x - 9}" cy="${y}" r="2.6" fill="#fff" stroke="#1e293b" stroke-width="1.5"/>`);
    out.push(`<circle cx="${x + 9}" cy="${y}" r="2.6" fill="#fff" stroke="#1e293b" stroke-width="1.5"/>`);
    out.push(`<line x1="${x - 11}" y1="${y - 7}" x2="${x + 11}" y2="${y - 7}" stroke="#1e293b" stroke-width="1.8"/>`);
    out.push(`<line x1="${x}" y1="${y - 7}" x2="${x}" y2="${y - 13}" stroke="#1e293b" stroke-width="1.5"/>`);
    out.push(`<line x1="${x - 6}" y1="${y - 13}" x2="${x + 6}" y2="${y - 13}" stroke="#1e293b" stroke-width="1.8"/>`);
    out.push(`<text x="${x}" y="${y - 18}" font-size="9.2" font-weight="bold" fill="#0f172a" text-anchor="middle" font-family="${FONT_STACK}">${esc(c.ref)} · ${esc(c.value)}</text>`);
    if (c.note) out.push(`<text x="${x}" y="${y + 15}" font-size="7.2" font-style="italic" fill="#64748b" text-anchor="middle" font-family="${FONT_STACK}">${esc(c.note)}</text>`);
  }

  out.push(`</g>`);
  return out.join('\n');
}

function renderFlag(f) {
  const { x, y, type, net } = f;
  if (type === 'pwr') {
    return [
      `<g class="flag-pwr">`,
      `<line x1="${x}" y1="${y}" x2="${x}" y2="${y - 10}" stroke="#b91c1c" stroke-width="1.5"/>`,
      `<line x1="${x - 9}" y1="${y - 10}" x2="${x + 9}" y2="${y - 10}" stroke="#b91c1c" stroke-width="2.1"/>`,
      `<text x="${x}" y="${y - 14}" font-size="8.6" font-weight="bold" fill="#b91c1c" text-anchor="middle" font-family="${MONO_STACK}">${esc(net)}</text>`,
      `</g>`,
    ].join('\n');
  }
  if (type === 'gnd') {
    return [
      `<g class="flag-gnd">`,
      `<line x1="${x}" y1="${y}" x2="${x}" y2="${y + 7}" stroke="#15803d" stroke-width="1.4"/>`,
      `<line x1="${x - 9}" y1="${y + 7}" x2="${x + 9}" y2="${y + 7}" stroke="#15803d" stroke-width="1.9"/>`,
      `<line x1="${x - 5.5}" y1="${y + 11}" x2="${x + 5.5}" y2="${y + 11}" stroke="#15803d" stroke-width="1.6"/>`,
      `<line x1="${x - 2}" y1="${y + 15}" x2="${x + 2}" y2="${y + 15}" stroke="#15803d" stroke-width="1.3"/>`,
      `<text x="${x}" y="${y + 23}" font-size="6.8" fill="#15803d" text-anchor="middle" font-family="${MONO_STACK}">GND</text>`,
      `</g>`,
    ].join('\n');
  }
  // Net-port pointed banner flags
  const txt = net || '';
  const w = Math.max(46, Math.round(txt.length * 5.6) + 16);
  const h = 15;
  if (type === 'port_l') {
    return [
      `<g class="flag-port">`,
      `<polygon points="${x},${y} ${x - 7},${y - h / 2} ${x - w},${y - h / 2} ${x - w},${y + h / 2} ${x - 7},${y + h / 2}" fill="#ecfdf5" stroke="#16a34a" stroke-width="1.2"/>`,
      `<text x="${x - 10}" y="${y + 3}" font-size="8.2" font-weight="bold" fill="#166534" text-anchor="end" font-family="${MONO_STACK}">${esc(txt)}</text>`,
      `</g>`,
    ].join('\n');
  }
  if (type === 'port_r') {
    return [
      `<g class="flag-port">`,
      `<polygon points="${x},${y} ${x + 7},${y - h / 2} ${x + w},${y - h / 2} ${x + w},${y + h / 2} ${x + 7},${y + h / 2}" fill="#ecfdf5" stroke="#16a34a" stroke-width="1.2"/>`,
      `<text x="${x + 10}" y="${y + 3}" font-size="8.2" font-weight="bold" fill="#166534" text-anchor="start" font-family="${MONO_STACK}">${esc(txt)}</text>`,
      `</g>`,
    ].join('\n');
  }
  // port_d (downward flag)
  return [
    `<g class="flag-port">`,
    `<line x1="${x}" y1="${y}" x2="${x}" y2="${y + 6}" stroke="#16a34a" stroke-width="1.2"/>`,
    `<rect x="${x - w / 2}" y="${y + 6}" width="${w}" height="${h}" rx="2" fill="#ecfdf5" stroke="#16a34a" stroke-width="1.2"/>`,
    `<text x="${x}" y="${y + 16.5}" font-size="7.6" font-weight="bold" fill="#166534" text-anchor="middle" font-family="${MONO_STACK}">${esc(txt)}</text>`,
    `</g>`,
  ].join('\n');
}

function renderSheetSvg(s, totalPages) {
  const W = s.width;
  const H = s.height;
  const mOuter = 10;
  const mInner = 26;
  const out = [];
  out.push(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" style="background:#ffffff;">`);

  // Sheet border + zone grid
  out.push(`<rect x="0" y="0" width="${W}" height="${H}" fill="#ffffff"/>`);
  out.push(`<rect x="${mOuter}" y="${mOuter}" width="${W - mOuter * 2}" height="${H - mOuter * 2}" fill="none" stroke="#991b1b" stroke-width="1.6"/>`);
  out.push(`<rect x="${mInner}" y="${mInner}" width="${W - mInner * 2}" height="${H - mInner * 2}" fill="none" stroke="#991b1b" stroke-width="1.1"/>`);

  const cols = 6;
  const rows = 4;
  for (let i = 0; i < cols; i++) {
    const x1 = mInner + ((W - mInner * 2) * i) / cols;
    const x2 = mInner + ((W - mInner * 2) * (i + 1)) / cols;
    if (i > 0) {
      out.push(`<line x1="${x1}" y1="${mOuter}" x2="${x1}" y2="${mInner}" stroke="#991b1b" stroke-width="0.9"/>`);
      out.push(`<line x1="${x1}" y1="${H - mInner}" x2="${x1}" y2="${H - mOuter}" stroke="#991b1b" stroke-width="0.9"/>`);
    }
    const cx = (x1 + x2) / 2;
    out.push(`<text x="${cx}" y="${mOuter + 12}" font-size="9.5" font-weight="bold" fill="#991b1b" text-anchor="middle" font-family="${FONT_STACK}">${i + 1}</text>`);
    out.push(`<text x="${cx}" y="${H - mOuter - 4}" font-size="9.5" font-weight="bold" fill="#991b1b" text-anchor="middle" font-family="${FONT_STACK}">${i + 1}</text>`);
  }
  const letters = ['A', 'B', 'C', 'D'];
  for (let j = 0; j < rows; j++) {
    const y1 = mInner + ((H - mInner * 2) * j) / rows;
    const y2 = mInner + ((H - mInner * 2) * (j + 1)) / rows;
    if (j > 0) {
      out.push(`<line x1="${mOuter}" y1="${y1}" x2="${mInner}" y2="${y1}" stroke="#991b1b" stroke-width="0.9"/>`);
      out.push(`<line x1="${W - mInner}" y1="${y1}" x2="${W - mOuter}" y2="${y1}" stroke="#991b1b" stroke-width="0.9"/>`);
    }
    const cy = (y1 + y2) / 2 + 3.5;
    out.push(`<text x="${mOuter + 8}" y="${cy}" font-size="9.5" font-weight="bold" fill="#991b1b" text-anchor="middle" font-family="${FONT_STACK}">${letters[j]}</text>`);
    out.push(`<text x="${W - mOuter - 8}" y="${cy}" font-size="9.5" font-weight="bold" fill="#991b1b" text-anchor="middle" font-family="${FONT_STACK}">${letters[j]}</text>`);
  }

  // Top sheet banner title
  out.push(`<text x="50" y="48" font-size="15.5" font-weight="bold" fill="#0f172a" font-family="${FONT_STACK}">SHEET ${s.page}/${totalPages}: ${esc(s.title)}</text>`);
  out.push(`<text x="50" y="60" font-size="9.2" fill="#475569" font-family="${FONT_STACK}">${esc(s.subtitle)}</text>`);

  // Subtle dashed functional block frames
  for (const f of s.frames) {
    out.push(`<rect x="${f.x}" y="${f.y}" width="${f.w}" height="${f.h}" rx="5" fill="#f8fafc" fill-opacity="0.45" stroke="#475569" stroke-width="1.2" stroke-dasharray="7 4"/>`);
    out.push(`<rect x="${f.x + 12}" y="${f.y + 8}" width="${Math.min(f.w - 24, f.title.length * 7.6 + 24)}" height="20" rx="3" fill="#eff6ff" stroke="#bfdbfe" stroke-width="0.8"/>`);
    out.push(`<text x="${f.x + 22}" y="${f.y + 22}" font-size="11" font-weight="bold" fill="#1e40af" font-family="${FONT_STACK}">${esc(f.title)}</text>`);
  }

  // Optional Callout / Reference Tables
  for (const co of s.callouts || []) {
    out.push(`<rect x="${co.x}" y="${co.y}" width="${co.w}" height="${co.h}" rx="4" fill="#fffbeb" stroke="#d97706" stroke-width="1.2"/>`);
    out.push(`<rect x="${co.x}" y="${co.y}" width="${co.w}" height="20" rx="3" fill="#fef3c7" stroke="#d97706" stroke-width="0.8"/>`);
    out.push(`<text x="${co.x + 10}" y="${co.y + 14}" font-size="9.5" font-weight="bold" fill="#92400e" font-family="${FONT_STACK}">${esc(co.title)}</text>`);
    co.lines.forEach((ln, idx) => {
      const fsize = co.w < 320 ? '8.2' : '8.7';
      const step = co.w < 320 ? 17.5 : 19;
      out.push(`<text x="${co.x + 10}" y="${co.y + 36 + idx * step}" font-size="${fsize}" fill="#1e293b" font-family="${MONO_STACK}">${esc(ln)}</text>`);
    });
  }

  // Wires (drawn before symbols so symbols sit cleanly on top)
  for (const w of s.wires) {
    const d = w.pts.map(([px, py], i) => `${i === 0 ? 'M' : 'L'} ${px} ${py}`).join(' ');
    const isPwr = /^(VBUS|VBAT|VSYS|3V3|5V_|V_BCKP|BAT_RAW|BAT_FUSED)/.test(w.net);
    const isGnd = w.net === 'GND' || w.net === 'B_NEG';
    const stroke = isGnd ? '#15803d' : isPwr ? '#dc2626' : '#16a34a';
    const sw = isPwr ? '2.0' : '1.5';
    out.push(`<path d="${d}" fill="none" stroke="${stroke}" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round"/>`);
  }

  // Components
  for (const c of s.components) out.push(renderComponent(c));

  // Junction dots
  for (const [jx, jy] of s.junctions || []) {
    out.push(`<circle cx="${jx}" cy="${jy}" r="3.2" fill="#166534"/>`);
  }

  // Flags (power, ground, net ports)
  for (const f of s.flags || []) out.push(renderFlag(f));

  // Bottom-left Engineering Notes box
  const nx = 50, ny = 955, nw = 955, nh = 170;
  out.push(`<g class="eng-notes">`);
  out.push(`<rect x="${nx}" y="${ny}" width="${nw}" height="${nh}" rx="4" fill="#f8fafc" stroke="#334155" stroke-width="1.2"/>`);
  out.push(`<rect x="${nx}" y="${ny}" width="${nw}" height="22" rx="3" fill="#e2e8f0" stroke="#334155" stroke-width="0.9"/>`);
  out.push(`<text x="${nx + 12}" y="${ny + 15}" font-size="10" font-weight="bold" fill="#0f172a" font-family="${FONT_STACK}">ENGINEERING DESIGN &amp; REVIEW NOTES</text>`);
  s.notes.forEach((ln, idx) => {
    out.push(`<text x="${nx + 12}" y="${ny + 40 + idx * 18.5}" font-size="8.9" fill="#1e293b" font-family="${FONT_STACK}">${esc(ln)}</text>`);
  });
  out.push(`</g>`);

  // Bottom-right Title Block
  const tx = 1030, ty = 1000, tw = 570, th = 125;
  out.push(`<g class="title-block">`);
  out.push(`<rect x="${tx}" y="${ty}" width="${tw}" height="${th}" fill="#ffffff" stroke="#991b1b" stroke-width="1.5"/>`);
  out.push(`<line x1="${tx}" y1="${ty + 30}" x2="${tx + tw}" y2="${ty + 30}" stroke="#991b1b" stroke-width="0.9"/>`);
  out.push(`<line x1="${tx}" y1="${ty + 60}" x2="${tx + tw}" y2="${ty + 60}" stroke="#991b1b" stroke-width="0.9"/>`);
  out.push(`<line x1="${tx}" y1="${ty + 90}" x2="${tx + tw}" y2="${ty + 90}" stroke="#991b1b" stroke-width="0.9"/>`);
  out.push(`<line x1="${tx + 355}" y1="${ty + 30}" x2="${tx + 355}" y2="${ty + th}" stroke="#991b1b" stroke-width="0.9"/>`);
  out.push(`<text x="${tx + 10}" y="${ty + 20}" font-size="11.2" font-weight="bold" fill="#0f172a" font-family="${FONT_STACK}">${esc(s.title)}</text>`);
  out.push(`<text x="${tx + 10}" y="${ty + 49}" font-size="9.5" fill="#991b1b" font-family="${FONT_STACK}">Project:</text>`);
  out.push(`<text x="${tx + 62}" y="${ty + 49}" font-size="9.8" font-weight="600" fill="#0f172a" font-family="${FONT_STACK}">RaceBox DIY Compact (4L JLC04161H-3313 · 21700)</text>`);
  out.push(`<text x="${tx + 10}" y="${ty + 79}" font-size="9.5" fill="#991b1b" font-family="${FONT_STACK}">Author:</text>`);
  out.push(`<text x="${tx + 62}" y="${ty + 79}" font-size="9.5" fill="#0f172a" font-family="${FONT_STACK}">${esc(raceboxDiyBlueprintV3.author)}</text>`);
  out.push(`<text x="${tx + 10}" y="${ty + 111}" font-size="9.5" font-weight="bold" fill="#1d4ed8" font-family="${FONT_STACK}">DATASHEET-VERIFIED · BOM v2 1-TO-1</text>`);
  out.push(`<text x="${tx + 365}" y="${ty + 49}" font-size="9.5" fill="#991b1b" font-family="${FONT_STACK}">REV:</text>`);
  out.push(`<text x="${tx + 402}" y="${ty + 49}" font-size="10.2" font-weight="bold" fill="#0f172a" font-family="${FONT_STACK}">${esc(raceboxDiyBlueprintV3.revision)}</text>`);
  out.push(`<text x="${tx + 448}" y="${ty + 49}" font-size="9.5" fill="#991b1b" font-family="${FONT_STACK}">SIZE:</text>`);
  out.push(`<text x="${tx + 485}" y="${ty + 49}" font-size="10" font-weight="bold" fill="#0f172a" font-family="${FONT_STACK}">A3 LAND.</text>`);
  out.push(`<text x="${tx + 365}" y="${ty + 79}" font-size="9.5" fill="#991b1b" font-family="${FONT_STACK}">PAGE:</text>`);
  out.push(`<text x="${tx + 408}" y="${ty + 79}" font-size="10.5" font-weight="bold" fill="#0f172a" font-family="${FONT_STACK}">${s.page} OF ${totalPages}</text>`);
  out.push(`<text x="${tx + 365}" y="${ty + 111}" font-size="8.6" fill="#475569" font-family="${MONO_STACK}">2026-12-22 · v3 FINAL</text>`);
  out.push(`</g>`);

  out.push(`</svg>`);
  return out.join('\n');
}

// ---------------------------------------------------------------------------
// Execute audit + render + Typst 6-page A3 Landscape PDF
// ---------------------------------------------------------------------------
const sheets = raceboxDiyBlueprintV3.sheets;
let totalIssues = 0;
const rendered = [];

for (const s of sheets) {
  const issues = auditSheet(s);
  totalIssues += issues.length;
  console.log(`Sheet ${s.page} (${s.id}): ${s.components.length} comps | ${s.wires.length} wires | ${issues.length} geom/net issues`);
  for (const iss of issues) console.log('  [ISSUE]', iss);
  const svg = renderSheetSvg(s, sheets.length);
  const svgName = `racebox-diy-v3-p${s.page}.svg`;
  writeFileSync(resolve(outDir, svgName), svg, 'utf8');
  rendered.push({ page: s.page, width: s.width, height: s.height, svgName, svg });
}

if (totalIssues > 0) {
  console.error(`ABORT: ${totalIssues} geometry/connectivity issues found!`);
  process.exit(1);
}

// Master stacked SVG
const gapY = 36;
const masterW = Math.max(...rendered.map((r) => r.width));
const masterH = rendered.reduce((acc, r) => acc + r.height, 0) + gapY * (rendered.length - 1);
let cy = 0;
const master = [
  `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${masterW} ${masterH}" width="${masterW}" height="${masterH}" style="background:#cbd5e1;">`,
];
for (const r of rendered) {
  const inner = r.svg.replace(/^<svg[^>]*>/, '').replace(/<\/svg>\s*$/, '');
  master.push(`  <g transform="translate(0, ${cy})">${inner}</g>`);
  cy += r.height + gapY;
}
master.push(`</svg>`);
const masterPath = resolve(outDir, 'racebox-diy-schematic-v3.svg');
writeFileSync(masterPath, master.join('\n'), 'utf8');

// Typst 6-page A3 Landscape PDF
const typLines = [
  `#set page(paper: "a3", flipped: true, margin: 4mm)`,
  ...rendered.map((r, i) => `${i > 0 ? '#pagebreak()\n' : ''}#align(center + horizon)[#image("${r.svgName}", width: 100%, height: 100%, fit: "contain")]`),
];
const typPath = resolve(outDir, 'racebox-diy-schematic-v3.typ');
const pdfPath = resolve(outDir, 'racebox-diy-schematic-v3.pdf');
writeFileSync(typPath, typLines.join('\n'), 'utf8');
execFileSync('typst', ['compile', typPath, pdfPath], { stdio: 'inherit' });

console.log(`SUCCESS: Rendered 6 pages -> ${pdfPath}`);
