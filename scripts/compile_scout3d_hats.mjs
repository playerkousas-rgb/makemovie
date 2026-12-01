// 由 SCOUT 3D v1.0 直接抽帽幾何 → assets/scout3d/hat_parity.json
//
// 用法（先 clone SCOUT3D）：
//   node scripts/compile_scout3d_hats.mjs D:\SCOUT3D
// 預設輸出 assets/scout3d/hat_parity.json（commit 入 repo，之後本機唔使 clone 都驗得到）
//
// 為咩要呢個檔：
//   用戶要求「全跟 SCOUT 3D，否則對唔上模板」。與其靠人手抄數字，
//   不如由 1.0 嘅 `hatShape.js` 直接產生頂點，再由 `src/scout3d_hats.py`
//   逐點對答案（scripts/check_scout3d_hat_parity.py）。
import fs from 'node:fs';
import path from 'node:path';
import { execSync } from 'node:child_process';

const s3dDir = path.resolve(process.argv[2] || process.env.SCOUT3D_DIR || '');
const outFile = path.resolve(process.argv[3] || 'assets/scout3d/hat_parity.json');
if (!s3dDir || !fs.existsSync(s3dDir)) {
  console.error('用法：node scripts/compile_scout3d_hats.mjs <SCOUT3D 資料夾> [輸出檔]');
  process.exit(1);
}

const hatShapePath = path.join(s3dDir, 'src/three/hatShape.js');
if (!fs.existsSync(hatShapePath)) {
  console.error(`✗ 搵唔到 ${hatShapePath}`);
  process.exit(1);
}

const { crownGeometry, brimGeometry, crownTopAt, crownFrontAt } = await import(
  'file://' + hatShapePath.replace(/\\/g, '/')
);
const sculptPath = path.join(s3dDir, 'src/three/sculpt.js');
const { skullAt } = await import('file://' + sculptPath.replace(/\\/g, '/'));

let source = '';
try {
  source = execSync('git rev-parse --short HEAD', { cwd: s3dDir }).toString().trim();
} catch {
  source = 'unknown';
}

const round = (v) => Math.round(v * 1e6) / 1e6;
/* 頂點集合（排序後唯一）—— 唔理 build() 嘅三角形次序，只比對曲面本身。
   Python 側用最近點比對（容差 0.001 cm），所以唔怕 4dp/6dp 取整差異。 */
const dump = (geo) => {
  const P = geo.attributes.position;
  const seen = new Map();
  for (let i = 0; i < P.count; i++) {
    const p = [round(P.getX(i)), round(P.getY(i)), round(P.getZ(i))];
    seen.set(p.map((v) => v.toFixed(6)).join(','), p);
  }
  return [...seen.values()].sort((a, b) => a[0] - b[0] || a[1] - b[1] || a[2] - b[2]);
};

// 真實帽冠尺寸（由本 repo 嘅 rig head 尺寸 + 1.0 嘅帽公式計出）
const rig = JSON.parse(fs.readFileSync('assets/scout3d/scout3d_rig_data.json', 'utf8'));
const headOf = (sec) => rig.sections[sec].genders.boy.layout.B.head;

/** 1.0 `Blocky.jsx` 每個支部帽嘅尺寸（cm），全部直接搬算式。 */
export function hatSpecs() {
  const specs = [];
  const cub = headOf('cub');
  specs.push({ name: 'cubBoy', kind: 'cap', size: [cub.w + 3.6, 7.5, cub.d + 3.6], squish: 0 });
  specs.push({ name: 'cubGirl', kind: 'bucket', size: [cub.w + 4.4, 8.5, cub.d + 4.4], squish: 0 });
  const scout = headOf('scout');
  specs.push({ name: 'scoutBeret', kind: 'beret', size: [scout.w + 4.2, 9.5, scout.d + 3.4], squish: 0.55 });
  const bandLo = skullAt(scout.w, scout.d, 0.55);
  const bandHi = skullAt(scout.w, scout.d, 0.74);
  specs.push({
    name: 'scoutBeretBand',
    kind: 'beret',
    size: [((bandLo.a + bandHi.a) / 2) * 2.0 * 1.02, 2.2, ((bandLo.b + bandHi.b) / 2) * 2.0 * 1.02],
    squish: 0,
  });
  const gh = headOf('grasshopper');
  specs.push({ name: 'grasshopperCap', kind: 'cap', size: [gh.w + 1.2, 8, gh.d + 1.2], squish: 0 });
  const sea = headOf('sea_scout');
  specs.push({ name: 'seaBand', kind: 'sea', size: [sea.w + 0.8, 3.6, sea.d + 0.8], squish: 0 });
  const leader = headOf('leader');
  specs.push({ name: 'hardHat', kind: 'hard', size: [leader.w + 1.2, 9.5, leader.d + 1.2], squish: 0 });
  return specs;
}

const cases = hatSpecs().map((s) => {
  // 對答案用中等解析度（曲面平滑，公式錯一定睇得出）；渲染用 40×28 唔受影響
  const segs = 24;
  const rings = 16;
  const geo = crownGeometry(s.size, s.kind, { segs, rings, squish: s.squish });
  const pts = dump(geo);
  return {
    name: s.name,
    kind: s.kind,
    size: s.size.map(round),
    squish: s.squish,
    segs,
    rings,
    bbox: [
      Math.min(...pts.map((p) => p[0])),
      Math.min(...pts.map((p) => p[1])),
      Math.min(...pts.map((p) => p[2])),
      Math.max(...pts.map((p) => p[0])),
      Math.max(...pts.map((p) => p[1])),
      Math.max(...pts.map((p) => p[2])),
    ],
    pts,
    top: (() => {
      const t = crownTopAt(geo, 0, 0, 2.2);
      return t ? [round(t.maxY), round(t.x), round(t.z)] : null;
    })(),
    front: (() => {
      const z = crownFrontAt(geo, 2.5, 1.0, 4.0, 1.6);
      return z === null ? null : round(z);
    })(),
  };
});

const brimCases = [
  { name: 'cubBoyBrim', size: [headOf('cub').w - 2, 0.7, 8] },
  { name: 'cubGirlBrim', size: [headOf('cub').w + 7, 0.7, headOf('cub').d + 7] },
  { name: 'capBrim', size: [headOf('grasshopper').w - 2, 0.7, 9] },
].map((b) => {
  const pts = dump(brimGeometry(b.size, { segs: 24 }));
  return { name: b.name, size: b.size.map(round), segs: 24, pts };
});

const skullCases = [];
for (const sec of Object.keys(rig.sections)) {
  const h = headOf(sec);
  for (const t of [0.0, 0.3, 0.55, 0.74, 1.0]) {
    const r = skullAt(h.w, h.d, t);
    skullCases.push([round(h.w), round(h.d), t, round(r.a), round(r.b)]);
  }
}

/* 1.0 `Blocky.jsx` 嘅帽擺位算式（原句）——Python 側會由呢啲字串抽數字比對，
   確保上游一改數就即刻知。 */
const blocky = fs.readFileSync(path.join(s3dDir, 'src/three/Blocky.jsx'), 'utf8');
const ANCHORS = {
  cubCrown: /const crown = girl \? \[h\.w \+ ([\d.]+), ([\d.]+), h\.d \+ ([\d.]+)\] : \[h\.w \+ ([\d.]+), ([\d.]+), h\.d \+ ([\d.]+)\]/,
  cubBrim: /const brim = girl \? \[h\.w \+ ([\d.]+), ([\d.]+), h\.d \+ ([\d.]+)\] : \[h\.w - ([\d.]+), ([\d.]+), ([\d.]+)\]/,
  beretCrown: /const crown = \[h\.w \+ ([\d.]+), ([\d.]+), h\.d \+ ([\d.]+)\]/,
  beretBand: /const band = \[\(\(lo\.a \+ hi\.a\) \/ 2\) \* ([\d.]+) \* ([\d.]+), ([\d.]+), \(\(lo\.b \+ hi\.b\) \/ 2\) \* ([\d.]+) \* ([\d.]+)\]/,
  seaBand: /const bandH = ([\d.]+);\n  const bandY = browY \+ ([\d.]+) \+ bandH \/ 2;/,
  seaWall: /const wall = \[h\.w \+ ([\d.]+), ([\d.]+), h\.d \+ ([\d.]+)\]/,
  seaTop: /const top = \[h\.w \+ ([\d.]+), ([\d.]+), h\.d \+ ([\d.]+)\]/,
  hardHat: /const size = useMemo\(\(\) => \[h\.w \+ ([\d.]+), ([\d.]+), h\.d \+ ([\d.]+)\], \[h\]\)/,
  headBrow: /const browY = headTop - ([\d.]+);/,
  hatBase: /const base = headTop - ([\d.]+); \/\/ 帽口喺額頭上面/,
  badgeCenter: /const BADGE_CENTER_AT_CROWN = ([\d.]+);/,
  badgeHeight: /const CAP_BADGE_H = ([\d.]+);/,
};
const constants = {};
for (const [k, re] of Object.entries(ANCHORS)) {
  const m = blocky.match(re);
  constants[k] = m ? m.slice(1).map(Number) : null;
}

const out = {
  meta: {
    source: `SCOUT3D@${source}`,
    generated_by: 'scripts/compile_scout3d_hats.mjs',
    unit: 'cm',
    note: '1.0 hatShape.js 頂點 + Blocky.jsx 擺位算式；Python 要逐點對得上（0.001 cm）',
  },
  constants,
  crownCases: cases,
  brimCases,
  skullCases,
};
fs.mkdirSync(path.dirname(outFile), { recursive: true });
fs.writeFileSync(outFile, JSON.stringify(out, null, 1));
console.log(`[compile-hats] ${out.meta.source} → ${path.relative(process.cwd(), outFile)}`);
console.log(
  `[compile-hats] 帽冠 ${cases.length} 個、帽簷 ${brimCases.length} 個、頭骨 ${skullCases.length} 點、` +
    `擺位常數 ${Object.values(constants).filter(Boolean).length}/${Object.keys(constants).length}`,
);
for (const c of cases) console.log(`  · ${c.name.padEnd(18)} ${c.kind.padEnd(7)} bbox=${c.bbox.map((v) => v.toFixed(2)).join(',')}`);
