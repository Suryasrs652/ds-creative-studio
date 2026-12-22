// A ribbon of 35mm film printed with the studio's own frames.
import * as THREE from "three";
import { canvasTex } from "./kit.js";

export function buildStrip(images) {
  const N = images.length, FW = 384, FH = 216, PAD = 46, H = FH + PAD * 2, W = N * (FW + 14);
  const map = canvasTex(W, H, g => {
    g.fillStyle = "#0b0a0a"; g.fillRect(0, 0, W, H);
    images.forEach((im, i) => {
      const x = i * (FW + 14) + 7, s = Math.max(FW / im.width, FH / im.height), w = FW / s, h = FH / s;
      g.drawImage(im, (im.width - w) / 2, (im.height - h) / 2, w, h, x, PAD, FW, FH);
      g.fillStyle = "#ff8a4d"; g.font = "600 13px monospace"; g.fillText(`DS ${String(i + 1).padStart(2, "0")}A`, x + 6, H - 3); g.fillStyle = "#0b0a0a";
    });
    g.globalCompositeOperation = "destination-out";
    for (let x = 9; x < W; x += W / Math.round(W / 34)) for (const y of [10, H - 34]) { g.beginPath(); g.roundRect(x, y, 16, 22, 4); g.fill(); }
  });
  map.wrapS = THREE.RepeatWrapping;
  const P = [[13, 7, -14], [5.5, 4.4, -5], [2.6, 1.5, 1.5], [-.4, -.6, -1], [-.8, -2.9, -5], [2.4, -2.3, -7.5], [4.4, .4, -5.5], [2.2, 3.2, -8], [-5, 4.6, -15], [-15, 3, -20]].map(p => new THREE.Vector3(...p));
  const curve = new THREE.CatmullRomCurve3(P, false, "centripetal"), SEG = 420, hw = .92, len = curve.getLength();
  const pos = new Float32Array((SEG + 1) * 6), uv = new Float32Array((SEG + 1) * 4), idx = [];
  const c = new THREE.Vector3(), t = new THREE.Vector3(), up = new THREE.Vector3(), b = new THREE.Vector3(), side = new THREE.Vector3();
  const rep = len / (hw * 2 * W / H);
  for (let i = 0; i <= SEG; i++) {
    const u = i / SEG; curve.getPointAt(u, c); curve.getTangentAt(u, t);
    up.set(.25, 1, .15).normalize(); b.crossVectors(t, up).normalize(); side.crossVectors(b, t).normalize();
    side.applyAxisAngle(t, Math.sin(u * 9.5) * .75);
    pos.set([c.x + side.x * hw, c.y + side.y * hw, c.z + side.z * hw, c.x - side.x * hw, c.y - side.y * hw, c.z - side.z * hw], i * 6);
    uv.set([u * rep, 1, u * rep, 0], i * 4);
    if (i < SEG) { const k = i * 2; idx.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.BufferAttribute(pos, 3)); geo.setAttribute("uv", new THREE.BufferAttribute(uv, 2)); geo.setIndex(idx); geo.computeVertexNormals();
  const mat = new THREE.MeshPhysicalMaterial({ map, emissive: 0xffffff, emissiveMap: map, emissiveIntensity: .42, roughness: .28, clearcoat: .7, side: THREE.DoubleSide, alphaTest: .5 });
  const m = new THREE.Mesh(geo, mat), group = new THREE.Group(); group.add(m);
  return { group, update(p, idle) { map.offset.x = p * 1.1 + idle * .012; group.rotation.y = -.12 + p * .3; group.rotation.z = (p - .5) * .1; } };
}
