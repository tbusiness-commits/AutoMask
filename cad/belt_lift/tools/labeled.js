// Panels with a GLB and labels on it, for the pictures that tools/shot.mjs saves (springs.html, pulleys.html, joints.html, glueup.html).
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
export const g = (x, y, z) => new THREE.Vector3(x, z, -y);        // model (x to the room's left, y to the seats, z up) to glTF
const page = document.getElementById('page'), load = new GLTFLoader();

export function panel(x, y, w, title) {
  const h = document.createElement('h2'); h.textContent = title; h.style.left = x + 'px'; h.style.top = y + 'px'; page.append(h);
  const v = document.createElement('div'); v.className = 'v'; v.style.cssText = `left:${x}px;top:${y + 34}px;width:${w}px`; page.append(v);
  return v;
}
// labels: [anchor in model mm or null, [left, top] in px, text, style]; tint: colors by part name
export async function view(box, file, cam, labels, tint) {
  const w = box.clientWidth, h = box.clientHeight;
  const r = new THREE.WebGLRenderer({antialias: true, preserveDrawingBuffer: true});
  r.setPixelRatio(devicePixelRatio); r.setSize(w, h, false); box.append(r.domElement);
  const s = new THREE.Scene(); s.background = new THREE.Color(0xf4f5f6);
  const c = cam(w / h), sun = new THREE.DirectionalLight(0xffffff, 1.9);
  sun.position.copy(c.position).add(new THREE.Vector3(-200, 500, 0)); s.add(new THREE.HemisphereLight(0xffffff, 0x777777, 2.0), sun);
  const m = (await load.loadAsync(file)).scene;
  m.traverse(o => {
    if (!o.isMesh) return;
    let n = o; while (n.parent && !(n.name in tint)) n = n.parent;
    o.material = Object.assign(o.material.clone(), {side: THREE.DoubleSide, metalness: 0, roughness: 0.8});
    if (n.name in tint) o.material.color.setHex(tint[n.name]);
  });
  s.add(m); r.render(s, c);
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); box.append(svg);
  let lines = '';
  for (const [at, to, text, cls] of labels) {
    const t = document.createElement('div'); t.className = 't ' + (cls || ''); t.textContent = text; box.append(t);
    if (to[0] < 0) t.style.right = -to[0] + 'px'; else t.style.left = to[0] + 'px';
    if (to[1] < 0) t.style.bottom = -to[1] + 'px'; else t.style.top = to[1] + 'px';
    if (!at) continue;
    const q = g(...at).project(c), x = (q.x + 1) / 2 * w, y = (1 - q.y) / 2 * h, k = {k: '#0a6b30', w: '#a84300'}[cls] || '#2b3138';
    const l = t.offsetLeft, u = t.offsetTop, tw = t.offsetWidth, th = t.offsetHeight;      // line from the nearest edge of the label
    const x2 = Math.min(Math.max(x, l + 12), l + tw - 12), y2 = y < u ? u : y > u + th ? u + th : u + th / 2, side = y >= u && y <= u + th;
    lines += `<line x1="${x}" y1="${y}" x2="${side ? (x < l ? l : l + tw) : x2}" y2="${y2}" stroke="${k}" stroke-width="2"/><circle cx="${x}" cy="${y}" r="4" fill="${k}" stroke="#fff"/>`;
  }
  svg.innerHTML = lines;
}
const place = (c, at, dir, dist) => { c.position.copy(at).add(dir.normalize().multiplyScalar(dist)); c.lookAt(at); c.updateMatrixWorld(); c.updateProjectionMatrix(); return c; };
export const persp = (at, dir, dist) => a => place(new THREE.PerspectiveCamera(24, a, 5, 5000), at, dir, dist);

