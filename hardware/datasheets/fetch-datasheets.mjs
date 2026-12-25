import { readFileSync, writeFileSync, mkdirSync, rmSync, existsSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const repoRoot = resolve(here, '../..');
const bomPath = resolve(repoRoot, 'hardware/output/pcb1-phase4-20261225/bom_jlc_basic_opt_20261225.csv');
const pdfDir = resolve(here, 'pdf');

// Parse Phase 4 BOM + key DNP parts (U1, J2, J5)
const bomLines = readFileSync(bomPath, 'utf8').trim().split(/\r?\n/).slice(1);
const parts = bomLines.map((line) => {
  const m = line.match(/^([^,]+),(?:"([^"]+)"|([^,]+)),([^,]+),([^,]+)$/);
  if (!m) throw new Error(`Cannot parse BOM line: ${line}`);
  return {
    comment: m[1].trim(),
    designator: (m[2] || m[3]).trim(),
    footprint: m[4].trim(),
    lcsc: m[5].trim(),
  };
});

// Append key DNP parts for complete hardware documentation
const dnpParts = [
  { comment: 'ESP32-S3-WROOM-1-N16R8 (DNP)', designator: 'U1', footprint: 'WIRELM-SMD_ESP32-S3-WROOM-1', lcsc: 'C2913202' },
  { comment: 'KH-SMA-KE8-G (DNP)', designator: 'J2', footprint: 'CONN-SMD_KH-SMA-KE8-G', lcsc: 'C530661' },
  { comment: 'BH-21700-B1BJ001 (DNP)', designator: 'J5', footprint: 'BAT-SMD_L82.5.5-W25-BH-21700-B1BJ001', lcsc: 'C20606791' },
];
for (const dp of dnpParts) {
  if (!parts.some((p) => p.lcsc === dp.lcsc)) parts.push(dp);
}

mkdirSync(pdfDir, { recursive: true });

function safeSlug(s) {
  return String(s)
    .replace(/[^A-Za-z0-9._-]+/g, '_')
    .replace(/_+/g, '_')
    .replace(/^_|_$/g, '')
    .slice(0, 60);
}

function isPdfBuffer(buf) {
  if (!buf || buf.length < 1024) return false;
  // Standard PDF header anywhere in first 16 bytes
  const head = buf.subarray(0, 16).toString('latin1');
  return head.includes('%PDF-');
}

async function tryDownloadPdf(url) {
  if (!url || !/^https?:\/\//i.test(url)) return { ok: false, reason: 'empty/invalid url' };
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), 30000);
  try {
    const res = await fetch(url, {
      redirect: 'follow',
      signal: ctrl.signal,
      headers: {
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36',
        Accept: 'application/pdf,*/*;q=0.8',
      },
    });
    if (!res.ok) return { ok: false, reason: `HTTP ${res.status}` };
    const arr = new Uint8Array(await res.arrayBuffer());
    const buf = Buffer.from(arr);
    if (!isPdfBuffer(buf)) {
      const ct = res.headers.get('content-type') || 'unknown';
      return { ok: false, reason: `not PDF (${ct}, ${buf.length} B)` };
    }
    if (buf.length > 45 * 1024 * 1024) {
      return { ok: false, reason: `too large (${(buf.length / 1048576).toFixed(1)} MB)` };
    }
    return { ok: true, buf, finalUrl: res.url };
  } catch (err) {
    return { ok: false, reason: err?.name === 'AbortError' ? 'timeout' : String(err?.message || err) };
  } finally {
    clearTimeout(timer);
  }
}

async function fetchPartDetail(lcsc) {
  const url = `https://cart.jlcpcb.com/shoppingCart/smtGood/getComponentDetail?componentCode=${encodeURIComponent(lcsc)}`;
  const res = await fetch(url, { headers: { 'User-Agent': 'Mozilla/5.0' } });
  if (!res.ok) throw new Error(`JLC API HTTP ${res.status} for ${lcsc}`);
  const j = await res.json();
  return j?.data || {};
}

// Worker pool
const results = new Array(parts.length);
const shaToFile = new Map();
const shaCount = new Map();

let nextIdx = 0;
async function worker() {
  while (true) {
    const i = nextIdx++;
    if (i >= parts.length) break;
    const p = parts[i];
    try {
      const d = await fetchPartDetail(p.lcsc);
      const jlcUrl = d.urlSuffix ? `https://jlcpcb.com/partdetail/${d.urlSuffix}` : `https://jlcpcb.com/partdetail/${p.lcsc}`;
      const jlcFileApiUrl = d.dataManualFileAccessId
        ? `https://jlcpcb.com/api/file/downloadByFileSystemAccessId/${d.dataManualFileAccessId}`
        : null;
      const candidates = [
        jlcFileApiUrl && { label: 'jlc_file_api', url: jlcFileApiUrl },
        d.dataManualFileAccessIdUrl && { label: 'jlc_mirror', url: d.dataManualFileAccessIdUrl },
        d.dataManualUrl && { label: 'jlc_manual', url: d.dataManualUrl },
        d.dataManualOfficialLink && { label: 'official', url: d.dataManualOfficialLink },
      ].filter(Boolean);

      // Dedupe candidate URLs
      const seenUrl = new Set();
      const uniq = candidates.filter((c) => {
        if (seenUrl.has(c.url)) return false;
        seenUrl.add(c.url);
        return true;
      });

      let chosen = null;
      const errors = [];
      for (const c of uniq) {
        const dl = await tryDownloadPdf(c.url);
        if (dl.ok) {
          const sha = createHash('sha256').update(dl.buf).digest('hex');
          let fname = shaToFile.get(sha);
          let deduped = false;
          if (!fname) {
            fname = `${p.lcsc}_${safeSlug(d.componentModelEn || p.comment)}.pdf`;
            writeFileSync(resolve(pdfDir, fname), dl.buf);
            shaToFile.set(sha, fname);
            shaCount.set(sha, 1);
          } else {
            deduped = true;
            shaCount.set(sha, (shaCount.get(sha) || 1) + 1);
          }
          chosen = {
            status: 'ok',
            source: c.label,
            sourceUrl: c.url,
            finalUrl: dl.finalUrl,
            file: `pdf/${fname}`,
            bytes: dl.buf.length,
            sha256: sha,
            deduped,
          };
          break;
        } else {
          errors.push(`${c.label}: ${dl.reason}`);
        }
      }

      results[i] = {
        ...p,
        brand: d.componentBrandEn || '',
        model: d.componentModelEn || p.comment,
        jlcUrl,
        lcscUrl: d.lcscGoodsUrl || '',
        officialUrl: d.dataManualOfficialLink || d.dataManualUrl || '',
        ...(chosen || { status: 'missing', errors }),
      };
      console.log(
        chosen
          ? `[OK${chosen.deduped ? ' dedup' : ''}] ${p.lcsc} ${p.comment} -> ${chosen.file} (${(chosen.bytes / 1024).toFixed(0)} KB, ${chosen.source})`
          : `[MISS] ${p.lcsc} ${p.comment} -> ${errors.join('; ') || 'no datasheet URL in JLC API'}`,
      );
    } catch (err) {
      results[i] = { ...p, status: 'error', error: String(err?.message || err) };
      console.log(`[ERR] ${p.lcsc} ${p.comment} -> ${err?.message || err}`);
    }
  }
}

await Promise.all([worker(), worker(), worker(), worker()]);

const okCount = results.filter((r) => r.status === 'ok').length;
const missList = results.filter((r) => r.status !== 'ok');
const uniqueFiles = shaToFile.size;
const totalBytes = [...new Map(results.filter((r) => r.status === 'ok').map((r) => [r.file, r.bytes])).values()].reduce((a, b) => a + b, 0);

console.log(`\nSUMMARY: ${okCount}/${parts.length} BOM lines fetched | ${uniqueFiles} unique PDFs | ${(totalBytes / 1048576).toFixed(2)} MB total`);
if (missList.length) {
  console.log('MISSING:', missList.map((m) => `${m.lcsc} (${m.comment}): ${(m.errors || [m.error]).join(', ')}`).join('\n  '));
}

writeFileSync(resolve(here, 'manifest.json'), JSON.stringify({ generatedAt: new Date().toISOString(), okCount, totalParts: parts.length, uniqueFiles, totalBytes, parts: results }, null, 2) + '\n', 'utf8');
