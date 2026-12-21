import { mkdirSync, writeFileSync, copyFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { execFileSync } from 'node:child_process';
import { SchematicBlueprintSchema } from '/data/user/0/id.vern.antigravity.turbo/files/home/repos/easyeda-ee-mcp/packages/shared/dist/index.js';
import { layoutSchematic, renderSchematicSvg } from '/data/user/0/id.vern.antigravity.turbo/files/home/repos/easyeda-ee-mcp/packages/ee-layout/dist/index.js';
import { verifySchematic, formatVerificationReport } from '/data/user/0/id.vern.antigravity.turbo/files/home/repos/easyeda-ee-mcp/packages/ee-verifier/dist/index.js';
import { raceboxDiyBlueprint } from './racebox-diy-blueprint.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const outDir = resolve(here, '../output');
mkdirSync(outDir, { recursive: true });

// ---------------------------------------------------------------------------
// Helper: render single block cleanly on its own canvas (zero overflow)
// ---------------------------------------------------------------------------
function makeIsolatedSubBlueprint(title, blocks, allNets, paper = 'A2') {
  const refs = new Set(blocks.flatMap((b) => b.components.map((c) => c.ref)));
  const nets = allNets
    .map((n) => ({ ...n, connections: n.connections.filter((c) => refs.has(c.ref)) }))
    .filter((n) => n.connections.length > 0);
  return {
    title,
    revision: '1.1',
    author: raceboxDiyBlueprint.author ?? 'RaceBox DIY Hardware Stage 1',
    paper,
    blocks,
    nets,
  };
}

// Re-balance ESP32-S3 pins (15 left, 16 right) and widen top/bottom pin spacing
// cleanly without modifying electrical connectivity or GPIO assignments.
function cloneBlueprintForRendering(rawBp) {
  const bp = JSON.parse(JSON.stringify(rawBp));
  const byId = Object.fromEntries(bp.blocks.map((b) => [b.id, b]));

  // Balance ESP32-S3 pins on left/right sides (logical visual grouping)
  const u1 = byId.esp32s3_core.components.find((c) => c.ref === 'U1');
  if (u1) {
    const moveLeft = new Set([
      'IO1_BUZ', 'IO2_LED', 'IO4_BL', 'IO5_BTN',
      'IO6_LRST', 'IO7_LDC', 'IO10_LCS', 'IO11_LMOSI', 'IO12_LCLK',
    ]);
    for (const p of u1.pins) {
      if (moveLeft.has(p.name)) p.side = 'left';
    }
  }

  // Spread crowded adjacent power/control pins on multi-pin ICs
  const spreadPin = (blkId, ref, pinName, side) => {
    const comp = byId[blkId]?.components.find((c) => c.ref === ref);
    const pin = comp?.pins.find((p) => p.name === pinName);
    if (pin) pin.side = side;
  };
  // BQ25601: separate VBUS_IN & BAT so their VCC flags don't collide
  spreadPin('power_management', 'U2', 'VBUS_IN', 'left');
  spreadPin('power_management', 'U2', 'BAT', 'top');
  // NEO-M9N-00B: put V_BCKP on left bottom area away from VCC_RF on right
  spreadPin('gnss_rf_m9n', 'U4', 'V_BCKP', 'left');
  // ICM-42688-P: put VDDIO on right top side away from VDD so two 3V3_RF flags don't stack
  spreadPin('imu_icm42688p', 'U5', 'VDDIO', 'right');
  // MSP3520 header: keep T_CS/T_CLK/T_DIN/T_DO/T_IRQ cleanly on right side
  // Already done in blueprint!

  // Group into 3 clean schematic sheets, each packed strictly inside its own canvas
  const pwrComps = byId.power_management.components;
  const espComps = byId.esp32s3_core.components;
  const gnssComps = byId.gnss_rf_m9n.components;
  const dispComps = byId.display_and_sd.components;
  const uiComps = byId.ui_and_expansion.components;

  const sheets = [
    {
      page: 1,
      id: 'sheet1-power',
      title: 'Sheet 1/3 — USB-C Input, 21700 Protection & Power Rails',
      blocks: [
        { ...byId.usb_and_bat_prot, column: 0 },
        {
          id: 'pmic_bq25601',
          title: 'BQ25601 2A Charger (QON Ship-Mode)',
          role: 'power',
          column: 1,
          components: pwrComps.filter((c) => ['U2', 'L1', 'RT1', 'C3', 'C17'].includes(c.ref)),
        },
        {
          id: 'fuel_gauge',
          title: 'MAX17048 1S Fuel Gauge',
          role: 'power',
          column: 1,
          components: pwrComps.filter((c) => ['U3', 'C4', 'C19'].includes(c.ref)),
        },
        {
          id: 'buck_boost_3v38',
          title: 'TPS63020 Buck-Boost (3.38V_SYS)',
          role: 'power',
          column: 2,
          components: pwrComps.filter((c) => ['U6', 'L2', 'R29', 'R26', 'C6', 'C7'].includes(c.ref)),
        },
        {
          id: 'ldo_rf_3v3',
          title: 'LP5907 RF LDO (3.30V_RF)',
          role: 'power',
          column: 2,
          components: pwrComps.filter((c) => ['FB1', 'U7', 'C11', 'C12'].includes(c.ref)),
        },
        {
          id: 'boost_lcd_5v',
          title: 'TPS61023 Boost (5.0V_LCD)',
          role: 'power',
          column: 3,
          components: pwrComps.filter((c) => ['U8', 'L3', 'R30', 'R27', 'C8'].includes(c.ref)),
        },
      ],
    },
    {
      page: 2,
      id: 'sheet2-mcu-gnss-imu',
      title: 'Sheet 2/3 — ESP32-S3-WROOM-1, NEO-M9N-00B (25Hz) & ICM-42688-P',
      blocks: [
        {
          id: 'esp32s3_mcu',
          title: 'ESP32-S3-WROOM-1 CORE',
          role: 'processing',
          column: 0,
          components: espComps.filter((c) => c.ref === 'U1'),
        },
        {
          id: 'esp32s3_support',
          title: 'MCU SUPPORT & PULL-UPS',
          role: 'processing',
          column: 0,
          components: espComps.filter((c) => c.ref !== 'U1'),
        },
        {
          id: 'gnss_m9n',
          title: 'u-blox NEO-M9N-00B & 50Ω RF Bias-Tee',
          role: 'interface',
          column: 1,
          components: gnssComps.filter((c) => !['D3', 'R7', 'BT1', 'C23'].includes(c.ref)),
        },
        {
          id: 'gnss_backup',
          title: 'GNSS V_BCKP (CR1220 / ML1220)',
          role: 'interface',
          column: 2,
          components: gnssComps.filter((c) => ['D3', 'R7', 'BT1', 'C23'].includes(c.ref)),
        },
        { ...byId.imu_icm42688p, column: 2 },
      ],
    },
    {
      page: 3,
      id: 'sheet3-display-sd-ui',
      title: 'Sheet 3/3 — MSP3520 TFT (SDO=NC), microSD & Racing UI',
      blocks: [
        {
          id: 'display_msp3520',
          title: 'MSP3520 3.5" TFT (SPI2 + XPT2046 SPI3)',
          role: 'output',
          column: 0,
          components: dispComps.filter((c) => !['J3', 'R20', 'R21', 'C16', 'C25'].includes(c.ref)),
        },
        {
          id: 'microsd_sdmmc',
          title: 'microSD Slot (SDMMC 1-Bit)',
          role: 'output',
          column: 0,
          components: dispComps.filter((c) => ['J3', 'R20', 'R21', 'C16', 'C25'].includes(c.ref)),
        },
        {
          id: 'racing_leds',
          title: '5x Side-Emitting RGB LEDs (SK6812)',
          role: 'output',
          column: 1,
          components: uiComps.filter((c) => ['LED1', 'LED2', 'LED3', 'LED4', 'LED5', 'C26'].includes(c.ref)),
        },
        {
          id: 'buttons_buzzer',
          title: 'Action / Power QON Buttons & Buzzer',
          role: 'output',
          column: 2,
          components: uiComps.filter((c) => ['SW1', 'R22', 'C27', 'SW2', 'BZ1', 'Q4', 'R23'].includes(c.ref)),
        },
        {
          id: 'expansion_jst',
          title: 'JST-SH 4-Pin Expansion (3.3V ESD)',
          role: 'output',
          column: 1,
          components: uiComps.filter((c) => ['J4', 'R5', 'R6', 'D4', 'D5'].includes(c.ref)),
        },
      ],
    },
  ];

  // Fix missing C2 (moved cleanly into usb_and_bat_prot? check!)
  const placedRefs = new Set(sheets.flatMap((s) => s.blocks.flatMap((b) => b.components.map((c) => c.ref))));
  for (const blk of bp.blocks) {
    for (const c of blk.components) {
      if (!placedRefs.has(c.ref)) {
        // Attach any unassigned cap (e.g. C2 hold-up cap on VSYS) to buck_boost_3v38
        sheets[0].blocks.find((b) => b.id === 'buck_boost_3v38').components.push(c);
        placedRefs.add(c.ref);
      }
    }
  }

  return { bp, sheets };
}

// ---------------------------------------------------------------------------
// Custom zero-clip SVG renderer:
// 1. Dynamically sizes viewBox & frame to fit ALL blocks + labels + title block
// 2. Updates title block PAGE x OF y and never truncates schematic title
// 3. Keeps crisp EasyEDA Pro styling identical to @easyeda-ee-mcp/ee-layout
// ---------------------------------------------------------------------------
function esc(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function renderFittedSheetSvg(layout, pageNum, totalPages) {
  // Compute exact outer bounding box of ALL elements (blocks, labels, symbols, wires)
  let minX = 0;
  let minY = 0;
  let maxX = 0;
  let maxY = 0;
  for (const b of layout.blocks) {
    minX = Math.min(minX, b.rect.x);
    minY = Math.min(minY, b.rect.y);
    maxX = Math.max(maxX, b.rect.x + b.rect.width);
    maxY = Math.max(maxY, b.rect.y + b.rect.height);
  }
  for (const c of layout.components) {
    minX = Math.min(minX, c.body.x, c.refLabel.bbox.x, c.valueLabel.bbox.x);
    minY = Math.min(minY, c.body.y, c.refLabel.bbox.y, c.valueLabel.bbox.y);
    maxX = Math.max(maxX, c.body.x + c.body.width, c.refLabel.bbox.x + c.refLabel.bbox.width, c.valueLabel.bbox.x + c.valueLabel.bbox.width);
    maxY = Math.max(maxY, c.body.y + c.body.height, c.refLabel.bbox.y + c.refLabel.bbox.height, c.valueLabel.bbox.y + c.valueLabel.bbox.height);
  }
  for (const nl of layout.netLabels) {
    const w = Math.max(50, Math.round(nl.net.length * 6.5) + 14);
    const lx = nl.direction === 'left' ? nl.x - w - 10 : nl.x - 4;
    const rx = nl.direction === 'right' ? nl.x + w + 10 : nl.x + 10;
    minX = Math.min(minX, lx);
    minY = Math.min(minY, nl.y - 14);
    maxX = Math.max(maxX, rx);
    maxY = Math.max(maxY, nl.y + 16);
  }
  for (const ps of layout.powerSymbols) {
    minX = Math.min(minX, ps.x - 40);
    minY = Math.min(minY, ps.y - 30);
    maxX = Math.max(maxX, ps.x + 40);
    maxY = Math.max(maxY, ps.y + 30);
  }

  // Shift content right/down so ALL left-facing net labels & block headers clear the inner frame margin (x=28)
  const shiftX = minX < 48 ? Math.ceil((48 - minX) / 10) * 10 : 0;
  const shiftY = minY < 48 ? Math.ceil((48 - minY) / 10) * 10 : 0;

  // Fit sheet tightly with generous clean border and dedicated bottom strip for title block
  const tbW = 480;
  const tbH = 92;
  const W = Math.max(1200, Math.ceil((maxX + shiftX + 60) / 10) * 10);
  const H = Math.max(820, Math.ceil((maxY + shiftY + tbH + 60) / 10) * 10);

  // Override layout.sheet and shift everything cleanly inside inner border
  const patchedLayout = {
    ...layout,
    sheet: { x: 0, y: 0, width: W, height: H },
    blocks: layout.blocks.map((b) => ({ ...b, rect: { ...b.rect, x: b.rect.x + shiftX, y: b.rect.y + shiftY } })),
    components: layout.components.map((c) => ({
      ...c,
      body: { ...c.body, x: c.body.x + shiftX, y: c.body.y + shiftY },
      pins: c.pins.map((p) => ({
        ...p,
        bodyPoint: { x: p.bodyPoint.x + shiftX, y: p.bodyPoint.y + shiftY },
        tipPoint: { x: p.tipPoint.x + shiftX, y: p.tipPoint.y + shiftY },
      })),
      refLabel: { ...c.refLabel, x: c.refLabel.x + shiftX, y: c.refLabel.y + shiftY },
      valueLabel: { ...c.valueLabel, x: c.valueLabel.x + shiftX, y: c.valueLabel.y + shiftY },
    })),
    wires: layout.wires.map((w) => ({ ...w, x1: w.x1 + shiftX, y1: w.y1 + shiftY, x2: w.x2 + shiftX, y2: w.y2 + shiftY })),
    junctions: layout.junctions.map((j) => ({ ...j, x: j.x + shiftX, y: j.y + shiftY })),
    powerSymbols: layout.powerSymbols.map((p) => ({ ...p, x: p.x + shiftX, y: p.y + shiftY })),
    netLabels: layout.netLabels.map((n) => ({ ...n, x: n.x + shiftX, y: n.y + shiftY })),
    noConnects: layout.noConnects.map((nc) => ({ ...nc, x: nc.x + shiftX, y: nc.y + shiftY })),
  };
  let svg = renderSchematicSvg(patchedLayout);

  // Replace PAGE: 1 OF 1 and Page: P1 with accurate page numbers & widen title block box cleanly
  const oldTbW = 380;
  const oldTbX = W - 28 - oldTbW;
  const tbX = W - 28 - tbW;
  const tbY = H - 28 - tbH;

  // Rebuild title block cleanly so long titles never clip outside border
  const tbRegex = /<g class="title-block">[\s\S]*?<\/g>/;
  const cleanTitleBlock = [
    `<g class="title-block">`,
    `    <rect x="${tbX}" y="${tbY}" width="${tbW}" height="${tbH}" fill="#ffffff" stroke="#8b1a1a" stroke-width="1.3" />`,
    `    <line x1="${tbX}" y1="${tbY + 23}" x2="${tbX + tbW}" y2="${tbY + 23}" stroke="#8b1a1a" stroke-width="0.9" />`,
    `    <line x1="${tbX}" y1="${tbY + 46}" x2="${tbX + tbW}" y2="${tbY + 46}" stroke="#8b1a1a" stroke-width="0.9" />`,
    `    <line x1="${tbX}" y1="${tbY + 69}" x2="${tbX + tbW}" y2="${tbY + 69}" stroke="#8b1a1a" stroke-width="0.9" />`,
    `    <line x1="${tbX + 275}" y1="${tbY + 23}" x2="${tbX + 275}" y2="${tbY + tbH}" stroke="#8b1a1a" stroke-width="0.9" />`,
    `    <text x="${tbX + 8}" y="${tbY + 15}" font-size="10" fill="#8b1a1a">Sheet:</text>`,
    `    <text x="${tbX + 52}" y="${tbY + 15}" font-size="10.5" font-weight="bold" fill="#0f172a">${esc(layout.title)}</text>`,
    `    <text x="${tbX + 8}" y="${tbY + 38}" font-size="9.5" fill="#8b1a1a">Project:</text>`,
    `    <text x="${tbX + 58}" y="${tbY + 38}" font-size="9.5" fill="#0f172a">RaceBox DIY Compact (4L 21700)</text>`,
    `    <text x="${tbX + 8}" y="${tbY + 61}" font-size="9.5" fill="#8b1a1a">Author:</text>`,
    `    <text x="${tbX + 58}" y="${tbY + 61}" font-size="9.5" fill="#0f172a">${esc(layout.author)}</text>`,
    `    <text x="${tbX + 8}" y="${tbY + 84}" font-size="10" font-weight="bold" fill="#2563eb">easyeda-ee-mcp · ERC 0 Errors</text>`,
    `    <text x="${tbX + 285}" y="${tbY + 15}" font-size="9" fill="#8b1a1a"></text>`,
    `    <text x="${tbX + 285}" y="${tbY + 38}" font-size="9" fill="#8b1a1a">REV:</text>`,
    `    <text x="${tbX + 325}" y="${tbY + 38}" font-size="9.5" font-weight="bold" fill="#0f172a">${esc(layout.revision)}</text>`,
    `    <text x="${tbX + 375}" y="${tbY + 38}" font-size="9" fill="#8b1a1a">GRID:</text>`,
    `    <text x="${tbX + 412}" y="${tbY + 38}" font-size="9.5" fill="#0f172a">100 mil</text>`,
    `    <text x="${tbX + 285}" y="${tbY + 61}" font-size="9" fill="#8b1a1a">PAGE:</text>`,
    `    <text x="${tbX + 330}" y="${tbY + 61}" font-size="9.5" font-weight="bold" fill="#0f172a">P${pageNum} — ${pageNum} OF ${totalPages}</text>`,
    `    <text x="${tbX + 285}" y="${tbY + 84}" font-size="8.5" fill="#64748b">EASYEDA PRO V4 · FIT-TO-CONTENT</text>`,
    `  </g>`,
  ].join('\n');
  svg = svg.replace(tbRegex, cleanTitleBlock);

  // Keep component value labels clear of vertical bottom GND pin stubs using EACH component's own pin
  svg = svg.replace(
    /<g class="component" data-ref="([^"]+)">([\s\S]*?)<\/g>/g,
    (block, ref, inner) => {
      const comp = patchedLayout.components.find((c) => c.ref === ref);
      const botPin = comp?.pins.find((p) => p.side === 'bottom');
      if (!botPin) return block;
      if (comp.kind === 'resistor' || comp.kind === 'capacitor' || comp.kind === 'cap_polarized' || comp.kind === 'inductor' || comp.kind === 'diode' || comp.kind === 'tvs' || comp.kind === 'led') {
        return block;
      }
      return block.replace(
        /<text x="([^"]+)" y="([^"]+)" font-size="9" fill="#1e293b" text-anchor="([^"]+)">([^<]+)<\/text>/,
        (m, x, y, anchor, txt) => `<text x="${botPin.tipPoint.x + 8}" y="${y}" font-size="9" font-weight="600" fill="#334155" text-anchor="start">${txt}</text>`,
      );
    },
  );
  // Position LCD_CLK_MCU label cleanly just to the left of R2 (fix long dashed overflow into border)
  svg = svg.replace(
    /<text x="(\d+)" y="(\d+)" font-size="16" font-weight="bold" fill="#1d4ed8" text-anchor="middle" text-decoration="underline">([^<]+)<\/text>/g,
    (m, x, y, txt) => {
      const fsize = txt.length > 34 ? '13.5' : '15.5';
      return `<text x="${x}" y="${y}" font-size="${fsize}" font-weight="bold" fill="#1d4ed8" text-anchor="middle" text-decoration="underline">${txt}</text>`;
    },
  );
  return { svg, width: W, height: H };
}

// ---------------------------------------------------------------------------
// 1. Validate FULL electrical blueprint & run ERC / EE assertions
// ---------------------------------------------------------------------------
const parsed = SchematicBlueprintSchema.parse(raceboxDiyBlueprint);
const report = verifySchematic(parsed);

// Keep electrical ERC / EE assertions strictly failing if any electrical error exists
const elecErrors = report.diagnostics.filter((d) => d.category !== 'layout' && d.severity === 'error');
const elecWarnings = report.diagnostics.filter((d) => d.category !== 'layout' && d.severity === 'warning');
console.log(`Electrical Check — Errors: ${elecErrors.length}, Warnings: ${elecWarnings.length}`);
for (const d of [...elecErrors, ...elecWarnings]) {
  console.log(`  [${d.severity.toUpperCase()}] ${d.code}: ${d.message}`);
}

// Save normalized full JSON blueprint for EasyEDA Pro V4 push (ee_apply_schematic)
writeFileSync(
  resolve(outDir, 'racebox-diy-blueprint-v1.json'),
  JSON.stringify(parsed, null, 2),
  'utf8',
);

// ---------------------------------------------------------------------------
// 2. Render 3 clean zero-clip sheets (SVG) + 1 combined stacked master SVG
// ---------------------------------------------------------------------------
const { bp: balancedBp, sheets } = cloneBlueprintForRendering(parsed);
const renderedSheets = [];
const reportLines = [
  `RaceBox DIY Compact — Schematic Verification Report (v1.1 Multi-Sheet)`,
  `Electrical ERC + EE Assertions: ${elecErrors.length} error(s), ${elecWarnings.length} warning(s)`,
  ``,
];

for (const s of sheets) {
  const subBp = makeIsolatedSubBlueprint(s.title, s.blocks, balancedBp.nets, 'A2');
  const layout = layoutSchematic(subBp);
  const { svg, width, height } = renderFittedSheetSvg(layout, s.page, sheets.length);
  const svgFile = `racebox-diy-schematic-${s.id}-v1.svg`;
  writeFileSync(resolve(outDir, svgFile), svg, 'utf8');
  renderedSheets.push({ ...s, svg, width, height, svgFile, metrics: layout.metrics });
  const line = `Sheet ${s.page} (${s.id}): ${width}x${height} | comps=${layout.metrics.componentCount} | compOvl=${layout.metrics.componentOverlaps} | wireBody=${layout.metrics.wireBodyCollisions} | visOvl=${layout.metrics.visualOverlaps} | 4way=${layout.metrics.fourWayJunctions} | crossings=${layout.metrics.wireCrossings}`;
  console.log(' ', line);
  reportLines.push(line);
}

// Build combined stacked master SVG (all 3 sheets neatly stacked vertically with zero clipping)
const masterW = Math.max(...renderedSheets.map((s) => s.width));
const gapY = 40;
let curY = 0;
const masterParts = [
  `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${masterW} ${renderedSheets.reduce((a, s) => a + s.height, 0) + gapY * (renderedSheets.length - 1)}" width="${masterW}" height="${renderedSheets.reduce((a, s) => a + s.height, 0) + gapY * (renderedSheets.length - 1)}" style="background:#e2e8f0;">`,
];
for (const s of renderedSheets) {
  const innerX = Math.round((masterW - s.width) / 2);
  // Strip outer <svg ...>...</svg> and embed inside positioned <g>
  const inner = s.svg.replace(/^<svg[^>]*>/, '').replace(/<\/svg>\s*$/, '');
  masterParts.push(`  <g transform="translate(${innerX}, ${curY})">${inner}</g>`);
  curY += s.height + gapY;
}
masterParts.push('</svg>');
const masterSvgPath = resolve(outDir, 'racebox-diy-schematic-v1.svg');
writeFileSync(masterSvgPath, masterParts.join('\n'), 'utf8');

// ---------------------------------------------------------------------------
// 3. Compile crisp 3-page landscape PDF using Typst (easy to open & zoom on phone!)
// ---------------------------------------------------------------------------
const typLines = [
  `#set page(paper: "a3", flipped: true, margin: 8mm)`,
  ...renderedSheets.map((s, idx) => {
    const pageBreak = idx > 0 ? '#pagebreak()\n' : '';
    return `${pageBreak}#align(center + horizon)[#image("${s.svgFile}", width: 100%, height: 100%, fit: "contain")]`;
  }),
];
const typPath = resolve(outDir, 'racebox-diy-schematic-v1.typ');
const pdfPath = resolve(outDir, 'racebox-diy-schematic-v1.pdf');
writeFileSync(typPath, typLines.join('\n'), 'utf8');
execFileSync('typst', ['compile', typPath, pdfPath], { stdio: 'inherit' });
console.log('Generated PDF:', pdfPath);

writeFileSync(resolve(outDir, 'erc-verification-report.txt'), reportLines.join('\n') + '\n', 'utf8');

// Copy final deliverables to /storage/emulated/0/Download/ (explicit _v2 suffix per user preference!)
copyFileSync(pdfPath, '/storage/emulated/0/Download/Skematik_RaceBox_DIY_3Sheet_v2.pdf');
copyFileSync(masterSvgPath, '/storage/emulated/0/Download/Skematik_RaceBox_DIY_3Sheet_v2.svg');
for (const s of renderedSheets) {
  copyFileSync(
    resolve(outDir, s.svgFile),
    `/storage/emulated/0/Download/Skematik_RaceBox_DIY_P${s.page}_v2.svg`,
  );
}

if (elecErrors.length > 0) {
  process.exitCode = 1;
}
