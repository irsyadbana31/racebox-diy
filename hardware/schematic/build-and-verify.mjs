import { mkdirSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { SchematicBlueprintSchema } from '/data/user/0/id.vern.antigravity.turbo/files/home/repos/easyeda-ee-mcp/packages/shared/dist/index.js';
import { layoutSchematic, renderSchematicSvg } from '/data/user/0/id.vern.antigravity.turbo/files/home/repos/easyeda-ee-mcp/packages/ee-layout/dist/index.js';
import { verifySchematic, formatVerificationReport } from '/data/user/0/id.vern.antigravity.turbo/files/home/repos/easyeda-ee-mcp/packages/ee-verifier/dist/index.js';
import { raceboxDiyBlueprint } from './racebox-diy-blueprint.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const outDir = resolve(here, '../output');
mkdirSync(outDir, { recursive: true });

// 1. Validate blueprint schema
const parsed = SchematicBlueprintSchema.parse(raceboxDiyBlueprint);

// 2. Run ERC & EE circuit assertions
const report = verifySchematic(parsed);
const formattedReport = formatVerificationReport(report);
writeFileSync(resolve(outDir, 'erc-verification-report.txt'), formattedReport, 'utf8');
console.log(formattedReport);

// 3. Save normalized JSON blueprint for EasyEDA Pro V4 push (ee_apply_schematic)
writeFileSync(
  resolve(outDir, 'racebox-diy-blueprint-v1.json'),
  JSON.stringify(parsed, null, 2),
  'utf8',
);

// 4. Compute deterministic 100-mil layout & render vector SVG
const layout = layoutSchematic(parsed);
const svg = renderSchematicSvg(layout);
const svgPath = resolve(outDir, 'racebox-diy-schematic-v1.svg');
writeFileSync(svgPath, svg, 'utf8');

console.log('\nGenerated SVG:', svgPath);
console.log('Layout metrics:', JSON.stringify(layout.metrics, null, 2));

if (!report.summary.passed) {
  process.exitCode = 1;
}
