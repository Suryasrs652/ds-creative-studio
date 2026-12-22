// Seven props, one per service. Each builder returns { group, tick(t) } sized to sit on a plinth of radius ~1.3.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { C, M, mesh, cyl, lathe, glowSprite, canvasTex, instanced } from "./kit.js";

const G = (...k) => { const g = new THREE.Group(); g.add(...k); return g; };
const rb = (w, h, d, r = .05) => new RoundedBoxGeometry(w, h, d, 4, r);
const flame = (s = 1) => {
  const g = new THREE.Group();
  const f = mesh(lathe([[0, 0], [.07, .05], [.1, .14], [.07, .27], [.025, .4], [0, .47]], 24), new THREE.MeshBasicMaterial({ color: 0xffb347, toneMapped: false }));
  const c = mesh(lathe([[0, .03], [.04, .08], [.05, .15], [0, .27]], 20), new THREE.MeshBasicMaterial({ color: 0xfff6dc, toneMapped: false }), 0, 0, .03);
  const h = glowSprite(0xff8a3c, 1.7, .7); h.position.y = .2; g.add(f, c, h); g.scale.setScalar(s);
  return { group: g, tick: t => { const k = 1 + Math.sin(t * 9) * .06 + Math.sin(t * 23) * .04; f.scale.set(1, k, 1); c.scale.set(1, k, 1); h.material.opacity = .55 + k * .12; } };
};

const make = {
  /* an opened parcel with a bottle rising out of it */
  product() {
    const kraft = new THREE.MeshStandardMaterial({ color: 0xe9e0cc, roughness: .78 }), g = new THREE.Group();
    const w = 1.7, h = 1.05, d = 1.3, t = .05;
    g.add(mesh(new THREE.BoxGeometry(w, h, t), kraft, 0, h / 2, d / 2), mesh(new THREE.BoxGeometry(w, h, t), kraft, 0, h / 2, -d / 2), mesh(new THREE.BoxGeometry(t, h, d), kraft, w / 2, h / 2, 0), mesh(new THREE.BoxGeometry(t, h, d), kraft, -w / 2, h / 2, 0), mesh(new THREE.BoxGeometry(w, t, d), kraft, 0, t / 2, 0));
    g.add(mesh(new THREE.BoxGeometry(.26, h + .01, .012), M.verm, 0, h / 2, d / 2 + .03), mesh(new THREE.BoxGeometry(.012, .3, .5), M.verm, w / 2 + .03, .4, 0));
    const flap = (fw, fd, x, z, rx, rz) => { const p = new THREE.Group(); p.position.set(x, h, z); const f = mesh(new THREE.BoxGeometry(fw, .035, fd), kraft, rz ? Math.sign(x) * fw / 2 : 0, 0, rx ? Math.sign(z) * fd / 2 : 0); p.add(f); p.rotation.set(rx, 0, rz); g.add(p); };
    flap(w, .55, 0, d / 2, .55, 0); flap(w, .55, 0, -d / 2, -.7, 0); flap(.6, d, w / 2, 0, 0, -.5); flap(.6, d, -w / 2, 0, 0, .35);
    const bottle = G(
      mesh(lathe([[0, 0], [.34, 0], [.38, .05], [.38, .78], [.33, .92], [.15, 1.02], [.15, 1.12], [0, 1.12]]), new THREE.MeshPhysicalMaterial({ color: C.verm, roughness: .08, clearcoat: 1, metalness: .1 })),
      mesh(cyl(.19, .36, 40), M.lacquer, 0, 1.3, 0), mesh(cyl(.195, .03, 40), M.gold, 0, 1.14, 0),
      mesh(new THREE.CylinderGeometry(.384, .384, .36, 48, 1, true, -.7, 1.4), M.ivory, 0, .42, 0));
    const gl = glowSprite(C.verm, 3, .35); gl.position.y = 1; g.add(bottle, gl);
    return { group: g, tick: t => { bottle.position.y = .82 + Math.sin(t * 1.1) * .07; bottle.rotation.set(.08, t * .5, .1); } };
  },
  /* interlocked rings, one with a stone */
  wedding() {
    const a = mesh(new THREE.TorusGeometry(.78, .1, 28, 120), M.gold, -.36, 1.02, 0), b = new THREE.Group(); b.position.set(.42, 1.12, 0); b.rotation.y = 1.15;
    a.scale.z = 1.5; const bb = mesh(new THREE.TorusGeometry(.72, .075, 28, 120), M.steel); bb.scale.z = 1.5; b.add(bb);
    const stone = mesh(lathe([[0, -.3], [.27, .02], [.27, .05], [.17, .15], [0, .15]], 8), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0, metalness: .15, clearcoat: 1, iridescence: 1, iridescenceIOR: 2.2, envMapIntensity: 3, flatShading: true }), 0, 1.0, 0);
    b.add(stone); for (let i = 0; i < 4; i++) { const q = i * Math.PI / 2 + .78; const p = mesh(cyl(.018, .3, 8), M.steel, Math.cos(q) * .19, .9, Math.sin(q) * .19); b.add(p); }
    const sp = glowSprite(0xffffff, .8, .7); sp.position.y = 1.15; b.add(sp);
    // petals resting on the plinth
    const pet = instanced(new THREE.SphereGeometry(.13, 14, 8), M.verm, 26, (o, i) => { const r = .35 + (i * .37 % 1) * .85, q = i * 2.4; o.position.set(Math.cos(q) * r, .02, Math.sin(q) * r); o.rotation.set(i, i * 2, .3); o.scale.set(1, .12, .72); });
    return { group: G(a, b, pet), tick: t => { a.rotation.y = -.25 + Math.sin(t * .5) * .1; b.rotation.y = 1.15 + Math.sin(t * .6) * .12; sp.material.opacity = .25 + Math.max(0, Math.sin(t * 1.7)) * .7; sp.material.rotation = t; } };
  },
  /* balloons */
  kids() {
    const g = new THREE.Group(), all = [], prof = [[0, -.62], [.05, -.6], [.2, -.45], [.42, -.12], [.5, .16], [.44, .42], [.26, .6], [0, .66]];
    const smooth = new THREE.SplineCurve(prof.map(p => new THREE.Vector2(...p))).getPoints(40).map(p => new THREE.Vector2(Math.max(0, p.x), p.y));
    const geo = new THREE.LatheGeometry(smooth, 48), knot = new THREE.ConeGeometry(.07, .1, 16);
    [[C.verm, 0, 1.95, .1, 1.12], [C.ivory, -.72, 1.5, -.1, .92], [0xf0b24a, .74, 1.42, .05, .95], [0x1a1a1c, .2, 1.1, -.62, .8], [C.verm, -.45, 2.45, -.45, .7]].forEach(([c, x, y, z, s], i) => {
      const m = new THREE.MeshPhysicalMaterial({ color: c, roughness: .16, clearcoat: 1, clearcoatRoughness: .05 }), b = new THREE.Group();
      b.add(new THREE.Mesh(geo, m), mesh(knot, m, 0, -.65, 0)); b.position.set(x, y, z); b.scale.setScalar(s); g.add(b); all.push({ b, x, y, i });
      const c3 = new THREE.CatmullRomCurve3([new THREE.Vector3(x, y - .68 * s, z), new THREE.Vector3(x * .5 + .06, (y - .7) * .5 + .1, z * .5), new THREE.Vector3(0, .05, 0)]);
      g.add(mesh(new THREE.TubeGeometry(c3, 24, .008, 5), M.ivory));
    });
    g.add(mesh(rb(.42, .3, .42, .04), M.verm, 0, .15, 0), mesh(new THREE.BoxGeometry(.44, .31, .08), M.ivory, 0, .15, 0), mesh(new THREE.BoxGeometry(.08, .31, .44), M.ivory, 0, .15, 0));
    return { group: g, tick: t => all.forEach(o => { o.b.rotation.z = Math.sin(t * .9 + o.i * 1.6) * .07; o.b.rotation.x = Math.cos(t * .7 + o.i) * .05; }) };
  },
  /* a two-tier cake with one candle */
  women() {
    const cream = new THREE.MeshPhysicalMaterial({ color: 0xf7efe2, roughness: .42, clearcoat: .3 });
    const tier = (r, h, y) => mesh(lathe([[0, 0], [r, 0], [r, h - .08], [r - .025, h - .025], [r - .09, h], [0, h]], 80), cream, 0, y, 0);
    const pearls = (r, y, n, m, s) => instanced(new THREE.SphereGeometry(s, 14, 12), m, n, (o, i) => { const a = i / n * Math.PI * 2; o.position.set(Math.cos(a) * r, y, Math.sin(a) * r); });
    const g = G(mesh(cyl(1.18, .05, 80), M.gold, 0, .03, 0), tier(1, .62, .06), tier(.64, .58, .68), pearls(1, .1, 44, M.ivory, .06), pearls(.64, .73, 30, M.verm, .055), pearls(.52, 1.27, 14, M.ivory, .075));
    // a poured drip over the lower tier
    g.add(instanced(new THREE.CapsuleGeometry(.05, .2, 6, 12), M.verm, 22, (o, i) => { const a = i / 22 * Math.PI * 2; o.position.set(Math.cos(a) * .99, .56 - (i * .37 % .16), Math.sin(a) * .99); o.scale.y = .7 + (i * .61 % .7); }));
    g.add(mesh(new THREE.TorusGeometry(.955, .055, 14, 80).rotateX(Math.PI / 2), M.verm, 0, .67, 0));
    g.add(mesh(cyl(.045, .5, 16), M.verm, 0, 1.5, 0)); const f = flame(.8); f.group.position.y = 1.78; g.add(f.group);
    return { group: g, tick: f.tick };
  },
  /* a game controller */
  men() {
    const s = new THREE.Shape(); s.moveTo(-.62, .5); s.bezierCurveTo(-.3, .58, .3, .58, .62, .5); s.bezierCurveTo(1.12, .5, 1.32, -.1, 1.36, -.62); s.bezierCurveTo(1.38, -.98, 1.0, -1.02, .82, -.68); s.bezierCurveTo(.7, -.44, .58, -.36, .4, -.36); s.lineTo(-.4, -.36); s.bezierCurveTo(-.58, -.36, -.7, -.44, -.82, -.68); s.bezierCurveTo(-1.0, -1.02, -1.38, -.98, -1.36, -.62); s.bezierCurveTo(-1.32, -.1, -1.12, .5, -.62, .5);
    const shell = mesh(new THREE.ExtrudeGeometry(s, { depth: .16, bevelEnabled: true, bevelSize: .13, bevelThickness: .15, bevelSegments: 10, curveSegments: 32 }), M.lacquer, 0, 0, -.08), g = G(shell);
    const F = .235, stick = (x, y) => G(mesh(cyl(.2, .05, 40).rotateX(Math.PI / 2), M.dark, x, y, F), mesh(cyl(.08, .16, 20).rotateX(Math.PI / 2), M.rubber, x, y, F + .08), mesh(cyl(.16, .06, 40, .15).rotateX(Math.PI / 2), M.rubber, x, y, F + .17), mesh(new THREE.TorusGeometry(.15, .014, 10, 40), M.verm, x, y, F + .2));
    g.add(stick(-.38, -.14), stick(.38, -.14), mesh(rb(.13, .4, .1, .03), M.ivory, -.84, .16, F), mesh(rb(.4, .13, .1, .03), M.ivory, -.84, .16, F));
    [[0, .15, M.verm], [.15, 0, M.ivory], [0, -.15, M.gold], [-.15, 0, M.steel]].forEach(([x, y, m]) => g.add(mesh(new THREE.SphereGeometry(.078, 24, 16).scale(1, 1, .6), m, .84 + x, .16 + y, F + .01)));
    g.add(mesh(rb(.46, .24, .05, .02), new THREE.MeshBasicMaterial({ color: C.verm, toneMapped: false }), 0, .24, F - .015)); const gl = glowSprite(C.verm, 1.2, .5); gl.position.set(0, .24, F + .1); g.add(gl);
    for (const x of [-.8, .8]) g.add(mesh(rb(.5, .16, .24, .06), M.verm, x, .6, -.02));
    const w = new THREE.Group(); w.add(g); g.rotation.x = -.35; g.scale.setScalar(.98);
    return { group: w, tick: t => { g.position.y = 1.2 + Math.sin(t * 1.2) * .07; g.rotation.z = Math.sin(t * .8) * .06; gl.material.opacity = .4 + Math.sin(t * 3) * .15; } };
  },
  /* a turntable */
  musical() {
    const g = G(mesh(rb(2.5, .26, 2, .07), M.lacquer, 0, .22, 0), mesh(rb(2.52, .05, 2.02, .02), M.verm, 0, .13, 0));
    for (const [x, z] of [[-1, -.8], [1, -.8], [-1, .8], [1, .8]]) g.add(mesh(cyl(.13, .1, 24), M.steel, x, .05, z));
    const label = canvasTex(256, 256, c => { c.fillStyle = "#ff4936"; c.fillRect(0, 0, 256, 256); c.fillStyle = "#080808"; c.font = "800 44px Syne, sans-serif"; c.textAlign = "center"; c.fillText("DS", 128, 92); c.font = "600 16px Manrope, sans-serif"; c.fillText("SIDE A · 33⅓", 128, 188); });
    const groove = canvasTex(512, 512, c => { c.fillStyle = "#0a0a0b"; c.fillRect(0, 0, 512, 512); for (let r = 92; r < 250; r += 2) { c.strokeStyle = `rgba(255,255,255,${r % 34 < 3 ? .02 : .05 + (r * 7 % 5) * .012})`; c.beginPath(); c.arc(256, 256, r, 0, 7); c.stroke(); } });
    const rec = new THREE.Group(); rec.position.set(-.28, .4, 0);
    const v = new THREE.MeshPhysicalMaterial({ map: groove, roughness: .3, clearcoat: .8, clearcoatRoughness: .25 });
    rec.add(mesh(cyl(.92, .035, 96), [M.rubber, v, M.rubber]), mesh(cyl(.3, .042, 64), [M.verm, new THREE.MeshStandardMaterial({ map: label, roughness: .6 }), M.verm]), mesh(cyl(.025, .14, 16), M.steel, 0, .05, 0)); g.add(rec);
    const arm = new THREE.Group(); arm.position.set(.98, .5, -.66); arm.add(mesh(cyl(.14, .3, 32), M.steel, 0, -.06, 0), mesh(cyl(.028, 1.25, 14).rotateX(Math.PI / 2), M.steel, 0, .1, .55), mesh(cyl(.09, .2, 24).rotateX(Math.PI / 2), M.dark, 0, .1, -.18), mesh(rb(.13, .08, .24, .02), M.verm, 0, .06, 1.2)); g.add(arm);
    g.add(mesh(cyl(.09, .08, 24), M.gold, 1, .39, .72)); g.rotation.x = .32; g.position.y = .4;
    return { group: G(g), tick: t => { rec.rotation.y = -t * 1.6; arm.rotation.y = -.42 + Math.sin(t * .4) * .03; } };
  },
  /* a framed photograph and a lit diya */
  tribute(tex) {
    const fr = new THREE.Group(), w = 1.84, h = 1.16, b = .1;
    fr.add(mesh(rb(w, b, .1, .03), M.gold, 0, h / 2, 0), mesh(rb(w, b, .1, .03), M.gold, 0, -h / 2, 0), mesh(rb(b, h + b, .1, .03), M.gold, w / 2 - b / 2, 0, 0), mesh(rb(b, h + b, .1, .03), M.gold, -w / 2 + b / 2, 0, 0), mesh(new THREE.BoxGeometry(w - .1, h, .03), M.ivory, 0, 0, -.03));
    fr.add(mesh(new THREE.PlaneGeometry(1.5, .844), new THREE.MeshStandardMaterial({ map: tex, emissive: 0xffffff, emissiveMap: tex, emissiveIntensity: .45, roughness: .5 }), 0, 0, .0));
    fr.position.set(0, .82, -.3); fr.rotation.x = -.13;
    const clay = new THREE.MeshStandardMaterial({ color: 0xc2572f, roughness: .7 });
    const d = G(mesh(lathe([[0, 0], [.18, 0], [.3, .07], [.38, .2], [.35, .2], [.26, .1], [0, .07]], 48), clay), mesh(new THREE.CircleGeometry(.33, 40).rotateX(-Math.PI / 2), M.gold, 0, .15, 0), mesh(cyl(.018, .16, 8), M.ivory, 0, .22, .1));
    const f = flame(.85); f.group.position.set(0, .28, .1); d.add(f.group); d.position.set(.3, 0, .72);
    const mar = instanced(new THREE.IcosahedronGeometry(.09, 1), new THREE.MeshStandardMaterial({ color: 0xf2952b, roughness: .8, flatShading: true }), 17, (o, i) => { const a = -.2 + i / 16 * 3.5; o.position.set(Math.cos(a) * 1.05, .07, Math.sin(a) * .95 - .05); o.rotation.set(i, i * 2, 0); });
    return { group: G(fr, d, mar), tick: f.tick };
  }
};

export function buildProp(id, tex) { const p = make[id](tex); p.group.name = id; return p; }

/* the clapperboard for the last scene */
export function buildClapper() {
  const g = new THREE.Group(), W = 3.5, H = 2.35;
  const face = canvasTex(1024, 690, (c, w, h) => {
    c.fillStyle = "#101010"; c.fillRect(0, 0, w, h); c.strokeStyle = "#f6f2e8"; c.lineWidth = 4; c.fillStyle = "#f6f2e8";
    const L = (x1, y1, x2, y2) => { c.beginPath(); c.moveTo(x1, y1); c.lineTo(x2, y2); c.stroke(); };
    L(40, 170, w - 40, 170); L(40, 390, w - 40, 390); L(360, 170, 360, 390); L(680, 170, 680, 390); L(560, 390, 560, h - 40);
    c.font = "800 66px Syne, sans-serif"; c.fillText("DS CREATIVE STUDIO", 44, 116, w - 90);
    c.font = "500 24px 'JetBrains Mono', monospace"; c.fillStyle = "#b4b0a8";
    c.fillText("SCENE", 50, 208); c.fillText("TAKE", 384, 208); c.fillText("ROLL", 704, 208); c.fillText("PRODUCTION", 50, 430); c.fillText("DIRECTOR", 584, 430);
    c.font = "600 120px Caveat, cursive"; c.fillStyle = "#f6f2e8"; c.fillText("yours", 62, 340); c.fillStyle = "#ff4936"; c.fillText("1", 470, 345); c.fillStyle = "#f6f2e8"; c.fillText("DS", 770, 345);
    c.font = "600 92px Caveat, cursive"; c.fillText("your moment", 60, 560); c.fillText("you", 660, 560);
  });
  const stripes = canvasTex(1024, 128, (c, w, h) => { c.fillStyle = "#f6f2e8"; c.fillRect(0, 0, w, h); c.fillStyle = "#0b0b0b"; for (let x = -128; x < w; x += 170) { c.beginPath(); c.moveTo(x, h); c.lineTo(x + 85, h); c.lineTo(x + 170, 0); c.lineTo(x + 85, 0); c.fill(); } });
  const faceM = new THREE.MeshStandardMaterial({ map: face, roughness: .62 }), sM = new THREE.MeshStandardMaterial({ map: stripes, roughness: .45 });
  g.add(mesh(rb(W, H, .16, .05), M.lacquer, 0, 0, 0), mesh(new THREE.PlaneGeometry(W - .1, H - .1), faceM, 0, 0, .082));
  const bar = () => G(mesh(rb(W + .06, .4, .2, .03), M.lacquer), mesh(new THREE.PlaneGeometry(W, .36), sM, 0, 0, .102));
  const low = bar(); low.position.y = H / 2 + .2; g.add(low);
  const hinge = new THREE.Group(), top = bar(); hinge.position.set(-W / 2 + .1, H / 2 + .42, 0); top.position.set(W / 2 - .1, .2, 0); hinge.add(top); g.add(hinge);
  g.add(mesh(cyl(.11, .3, 24).rotateX(Math.PI / 2), M.steel, -W / 2 + .16, H / 2 + .36, 0));
  const flash = glowSprite(C.ivory, 9, 0); flash.position.set(.6, H / 2 + .4, .3); g.add(flash);
  return { group: g, update(p, look, idle) {
    // opens slowly, snaps shut at .55, rebounds a little
    const open = p < .5 ? .5 * Math.sin(Math.min(1, p / .4) * Math.PI / 2) : p < .56 ? .5 * (1 - (p - .5) / .06) : Math.max(0, Math.sin((p - .56) * 40) * .05 * (1 - (p - .56) * 9));
    hinge.rotation.z = open; const hit = p > .55 ? Math.max(0, 1 - (p - .55) * 9) : 0; flash.material.opacity = hit * .55;
    g.rotation.set(-look.y * .15 + .02, -.42 + look.x * .3 + p * .25, .05 - hit * .04); g.position.y = Math.sin(idle * .8) * .05 - hit * .06;
  } };
}
