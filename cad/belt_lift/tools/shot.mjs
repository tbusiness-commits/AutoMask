// node tools/shot.mjs  (run from cad/belt_lift; needs: npm i three playwright)
// glTF from CadQuery is Y-up: model (x, y, z) shows as (x, z, -y).
// Renders out/preview/*.glb to out/*.png in headless Chromium, and the labeled pictures (tools/springs.html, tools/pulleys.html, tools/joints.html, tools/glueup.html).
import { chromium } from 'playwright';
import http from 'http'; import fs from 'fs'; import path from 'path';
const root = process.cwd();
const three = process.env.THREE_DIR || path.join(root, 'node_modules', 'three');
const srv = http.createServer((q, s) => {
  let u = decodeURIComponent(q.url.split('?')[0]);
  let f = u.startsWith('/three/') ? path.join(three, u.slice(7)) : path.join(root, u);
  if (!fs.existsSync(f)) { s.writeHead(404); return s.end(); }
  const t = f.endsWith('.js') ? 'text/javascript' : f.endsWith('.html') ? 'text/html' : f.endsWith('.css') ? 'text/css' : 'application/octet-stream';
  s.writeHead(200, { 'content-type': t }); fs.createReadStream(f).pipe(s);
}).listen(8765);
const shots = [
  ['corner_park.png', 'out/preview/corner_park.glb', '-0.9,0.5,-1.4', 'y', 1.15],
  ['corner_scope.png', 'out/preview/corner_scope.glb', '-0.9,0.5,-1.4', 'y', 1.15],
  ['corner_back.png', 'out/preview/corner_park.glb', '-1.0,0.4,0.9', 'y', 1.15],
  ['corner_box.png', 'out/preview/corner_box.glb', '-0.6,0.45,-1.4', 'y', 1.05],
  ['shell_back.png', 'out/preview/shell.glb', '0.35,0.25,1.0', 'y', 1.0],
  ['full_covered.png', 'out/preview/full_covered.glb', '0.35,0.3,-1.0', 'y', 1.05],
  ['full_system.png', 'out/preview/full.glb', '0.35,0.3,-1.0', 'y', 1.05],
];
const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'] });
const pg = await b.newPage({ viewport: { width: 1400, height: 1000 } });
for (const [png, f, dir, up, k] of shots) {
  await pg.goto(`http://localhost:8765/tools/view.html?f=/${f}&dir=${dir}&up=${up}&k=${k}`);
  await pg.waitForFunction(() => document.title === 'done', null, { timeout: 120000 });
  await pg.screenshot({ path: path.join('out', png) });
  console.log('wrote', png);
}
const sp = await b.newPage({ viewport: { width: 1400, height: 900 }, deviceScaleFactor: 2 });
for (const n of ['springs', 'pulleys', 'joints', 'glueup']) {
  await sp.goto(`http://localhost:8765/tools/${n}.html`);
  await sp.waitForFunction(() => document.title === 'done', null, { timeout: 120000 });
  await sp.locator('#page').screenshot({ path: path.join('out', `${n}.png`) });
  console.log(`wrote ${n}.png`);
}
await b.close(); srv.close();
