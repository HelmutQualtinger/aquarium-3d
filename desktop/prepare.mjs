// Copies the web app into desktop/app/ for the Electron build:
// - three.js is vendored locally (works offline), importmap rewritten to app://
// - visitor counter script removed
import { mkdirSync, readFileSync, writeFileSync, copyFileSync, readdirSync, existsSync, rmSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
const here = dirname(fileURLToPath(import.meta.url)), root = join(here, '..'), out = join(here, 'app');
const THREE = 'https://unpkg.com/three@0.170.0/';
const VENDOR = ['build/three.module.js', 'examples/jsm/controls/OrbitControls.js', 'examples/jsm/loaders/GLTFLoader.js',
  'examples/jsm/utils/SkeletonUtils.js', 'examples/jsm/environments/RoomEnvironment.js', 'examples/jsm/utils/BufferGeometryUtils.js'];
rmSync(out, { recursive: true, force: true });
mkdirSync(join(out, 'assets'), { recursive: true }); mkdirSync(join(out, 'icons'), { recursive: true });
let html = readFileSync(join(root, 'index.html'), 'utf8');
html = html.split(THREE).join('app://aquarium/vendor/three/');
html = html.replace(/<script[^>]*data-goatcounter[\s\S]*?<\/script>\s*/g, '');
if (html.includes('unpkg.com') || html.includes('goatcounter')) throw new Error('external reference left in index.html');
writeFileSync(join(out, 'index.html'), html);
for (const f of readdirSync(join(root, 'assets'))) if (f.endsWith('.glb')) copyFileSync(join(root, 'assets', f), join(out, 'assets', f));
for (const f of readdirSync(join(root, 'icons'))) copyFileSync(join(root, 'icons', f), join(out, 'icons', f));
for (const f of VENDOR) {
  const dst = join(out, 'vendor/three', f);
  mkdirSync(dirname(dst), { recursive: true });
  const r = await fetch(THREE + f);
  if (!r.ok) throw new Error('download failed: ' + f);
  writeFileSync(dst, Buffer.from(await r.arrayBuffer()));
}
console.log('app/ prepared:', readdirSync(join(out, 'assets')).length, 'models,', VENDOR.length, 'three.js files');
