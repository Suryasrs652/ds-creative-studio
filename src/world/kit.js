// Shared materials, studio lighting and small helpers for the 3D world.
import * as THREE from "three";

export const C = { ivory: 0xf6f2e8, black: 0x080808, gray: 0xb4b0a8, verm: 0xff4936 };
export const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export const lerp = (a, b, t) => a + (b - a) * t;
export const span = (v, a, b) => clamp((v - a) / (b - a));           // progress of v between a and b
export const ease = t => t * t * (3 - 2 * t);
export const damp = (a, b, k, dt) => lerp(a, b, 1 - Math.exp(-k * dt));

/* Reflections come from a real softbox layout: two strips, an overhead bank and a vermilion kicker. */
export function studioEnv(renderer) {
  const s = new THREE.Scene();
  s.add(new THREE.Mesh(new THREE.BoxGeometry(30, 20, 30), new THREE.MeshBasicMaterial({ color: 0x0b0a0a, side: THREE.BackSide })));
  const box = (w, h, x, y, z, color, power) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(power), side: THREE.DoubleSide }));
    m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m);
  };
  box(2.2, 11, -9, 2, 6, 0xfff4e6, 9);
  box(1.2, 9, 10, 1, 4, 0xfff4e6, 7);
  box(9, 4, 0, 9, 1, 0xffffff, 5);
  box(7, 3, 3, -4, 11, 0xffeadb, .8);
  box(2, 7, 9, 0, -8, C.verm, 3.2);
  box(2, 5, -10, -1, -7, C.verm, 1.4);
  const pm = new THREE.PMREMGenerator(renderer), t = pm.fromScene(s, .025).texture;
  pm.dispose(); return t;
}

const std = o => new THREE.MeshStandardMaterial(o);
export const M = {
  lacquer: new THREE.MeshPhysicalMaterial({ color: 0x0c0c0d, roughness: .38, metalness: .35, clearcoat: 1, clearcoatRoughness: .16 }),
  rubber: std({ color: 0x141414, roughness: .82, metalness: 0 }),
  steel: std({ color: 0xb4b0a8, roughness: .24, metalness: 1 }),
  dark: std({ color: 0x26241f, roughness: .34, metalness: .9 }),
  ivory: std({ color: C.ivory, roughness: .5, metalness: 0 }),
  verm: new THREE.MeshPhysicalMaterial({ color: C.verm, roughness: .32, metalness: 0, clearcoat: .8, clearcoatRoughness: .2 }),
  gold: std({ color: 0xe2b56c, roughness: .17, metalness: 1 }),
  glow: new THREE.MeshBasicMaterial({ color: C.verm, toneMapped: false }),
};

export const mesh = (geo, mat, x = 0, y = 0, z = 0) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); return m; };
export const cyl = (r, h, seg = 48, r2 = r) => new THREE.CylinderGeometry(r, r2, h, seg);
export const lathe = (pts, seg = 64) => new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(...p)), seg);

export function canvasTex(w, h, draw) {
  const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
let glowMap;
export function glowSprite(color, size, opacity = 1) {
  glowMap ||= canvasTex(128, 128, g => {
    const r = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    r.addColorStop(0, "#fff"); r.addColorStop(.25, "rgba(255,255,255,.42)"); r.addColorStop(1, "rgba(255,255,255,0)");
    g.fillStyle = r; g.fillRect(0, 0, 128, 128);
  });
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowMap, color, opacity, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false }));
  s.scale.setScalar(size); return s;
}
export function instanced(geo, mat, n, place) {
  const im = new THREE.InstancedMesh(geo, mat, n), o = new THREE.Object3D();
  for (let i = 0; i < n; i++) { o.position.set(0, 0, 0); o.rotation.set(0, 0, 0); o.scale.setScalar(1); place(o, i); o.updateMatrix(); im.setMatrixAt(i, o.matrix); }
  return im;
}
