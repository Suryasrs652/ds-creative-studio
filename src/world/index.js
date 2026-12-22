// Real, scanned-quality objects on an ivory studio sweep. Each .view canvas sits in normal page flow and
// draws its object inside the .slot next to it, so the layout (not the camera) decides where things go.
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { HDRLoader } from "three/addons/loaders/HDRLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import { toCreasedNormals } from "three/addons/utils/BufferGeometryUtils.js";
import LOGO from "./logo.js";

const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const root = window.DS_ROOT || "", html = document.documentElement;
const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches, hover = matchMedia("(hover: hover) and (pointer: fine)").matches;
const damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt));

/* file(s), which way they face, and parts to leave out */
const TRIBUTE_STILL = "papa-hamesha-tere-saath-hain-tribute";
const MODELS = {
  camera: { parts: [{ f: "vintage_video_camera" }], yaw: .55 },
  logo: { parts: [{ make: solidLogo }], yaw: -.42 },
  product: { parts: [{ f: "Camera_01", drop: /strap/ }], yaw: .5 },
  wedding: { parts: [{ f: "Chandelier_03" }], yaw: 0, hang: true, tall: 1.15 },
  kids: { parts: [{ f: "rubber_duck_toy" }], yaw: .6 },
  women: { parts: [{ f: "strawberry_chocolate_cake" }], yaw: .2, tilt: .22 },
  men: { parts: [{ f: "gamepad", near: true }], yaw: 0, tilt: .75 },
  musical: { parts: [{ f: "boombox" }], yaw: .45 },
  tribute: { parts: [{ f: "standing_picture_frame_01", h: 1, art: true, yaw: -Math.PI / 2 + .16, x: -.3 }, { f: "brass_diya_lantern", h: .62, drop: /chain|connection/, x: .5, z: .28 }], yaw: 0 }
};

/* the studio's own mark as a solid object: a thick gloss-black D with the S inlaid in ivory */
function solidLogo() {
  const g = new THREE.Group();
  const slab = (loops, depth, bevel, mat) => loops.forEach(l => {
    const pts = []; for (let i = 0; i < l.length; i += 2) pts.push(new THREE.Vector2(l[i], l[i + 1]));
    const geo = new THREE.ExtrudeGeometry(new THREE.Shape(pts), { depth: depth - bevel * 2, bevelThickness: bevel, bevelSize: bevel, bevelOffset: -bevel * .5, bevelSegments: 4, curveSegments: 1 });
    geo.translate(0, 0, bevel - depth / 2);
    const m = new THREE.Mesh(toCreasedNormals(geo, .3), mat); m.castShadow = m.receiveShadow = true; g.add(m);
  });
  slab(LOGO.D, .24, .006, new THREE.MeshPhysicalMaterial({ color: 0x0d0c0b, roughness: .5, specularIntensity: .5, specularColor: 0xffe2c0, clearcoat: .06, clearcoatRoughness: .3 }));
  slab(LOGO.S, .15, .002, new THREE.MeshStandardMaterial({ color: 0xffedcf, roughness: .7 }));
  return g;
}

function start() {
  const views = $$("canvas.view"); if (!views.length) return;
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: "high-performance" });
  renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1.05;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.setScissorTest(true);
  let dpr = Math.min(devicePixelRatio, 2);

  const gltf = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), cache = {};
  const env = new HDRLoader().loadAsync(root + "assets/models/studio.hdr").then(t => {
    t.mapping = THREE.EquirectangularReflectionMapping; const pm = new THREE.PMREMGenerator(renderer), e = pm.fromEquirectangular(t).texture; pm.dispose(); t.dispose(); return e;
  });

  const clear = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .04, metalness: 0, transparent: true, opacity: .1, depthWrite: false }); // the scans ship their glass opaque
  /* load + normalise: standing on y = 0, centred, height 1 (or width-limited) */
  async function part(p) {
    if (p.make) return p.make();
    const g = (await gltf.loadAsync(`${root}assets/models/${p.f}.glb`)).scene, out = [];
    g.traverse(o => { if (p.drop?.test(o.name)) out.push(o); if (o.isMesh) { o.castShadow = !/glass|flame/.test(o.material.name); o.receiveShadow = true; if (o.material.map) o.material.map.anisotropy = 8; if (/(frame_01|lantern)_glass|Camera_01_lens$/.test(o.material.name)) o.material = clear; if (/flame/.test(o.material.name)) { o.material.depthWrite = false; o.material.onBeforeCompile = h => { h.fragmentShader = h.fragmentShader.replace("#include <emissivemap_fragment>", "#include <emissivemap_fragment>\ndiffuseColor.a = smoothstep(.04, .35, max(totalEmissiveRadiance.r, totalEmissiveRadiance.g));"); }; } } });
    out.forEach(o => o.removeFromParent());
    if (p.near) g.traverse(o => o.isMesh && trimCable(o));
    if (p.art) {
      const t = await new THREE.TextureLoader().loadAsync(`${root}assets/films/${TRIBUTE_STILL}.webp`); t.colorSpace = THREE.SRGBColorSpace;
      g.traverse(o => { if (o.isMesh && /artwork/.test(o.material.name)) fitArt(o, t); });
    }
    return g;
  }
  // the gamepad comes with metres of cable: keep only the controller itself
  function trimCable(m) {
    const geo = m.geometry, pos = geo.attributes.position, idx = geo.index, par = new Int32Array(pos.count).map((_, i) => i), key = new Map();
    const find = i => { while (par[i] !== i) i = par[i] = par[par[i]]; return i; };
    for (let i = 0; i < pos.count; i++) { const k = `${pos.getX(i).toFixed(4)},${pos.getY(i).toFixed(4)},${pos.getZ(i).toFixed(4)}`; if (key.has(k)) par[find(i)] = find(key.get(k)); else key.set(k, i); }
    for (let i = 0; i < idx.count; i += 3) { const a = find(idx.getX(i)); par[find(idx.getX(i + 1))] = a; par[find(idx.getX(i + 2))] = a; }
    // islands: the long thin ones are cable and plug
    const box = new Map(), v = new THREE.Vector3();
    for (let i = 0; i < pos.count; i++) { const r = find(i); if (!box.has(r)) box.set(r, Object.assign(new THREE.Box3(), { n: 0 })); const b = box.get(r); b.expandByPoint(v.fromBufferAttribute(pos, i)); b.n++; }
    // of the big pieces, the controller has the smallest footprint; the cable sprawls
    const s = new THREE.Vector3(), area = b => { b.getSize(s); return s.x * s.z; };
    const body = [...box.values()].filter(b => b.n > 800).sort((a, b) => area(a) - area(b))[0]; if (!body) return; const zone = body.clone().expandByScalar(body.getSize(s).length() * .04), keep = [];
    for (let i = 0; i < idx.count; i += 3) { const b = box.get(find(idx.getX(i))); if (zone.containsBox(b)) keep.push(idx.getX(i), idx.getX(i + 1), idx.getX(i + 2)); }
    const used = new Map(), P = [], N = [], U = [], I = [], add = i => { if (!used.has(i)) { used.set(i, P.length / 3); v.fromBufferAttribute(pos, i); P.push(v.x, v.y, v.z); v.fromBufferAttribute(geo.attributes.normal, i); N.push(v.x, v.y, v.z); U.push(geo.attributes.uv.getX(i), geo.attributes.uv.getY(i)); } I.push(used.get(i)); };
    keep.forEach(add); const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(N, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); m.geometry = g;
  }
  // put one of the studio's own frames behind the glass, cropped to the artwork's shape
  function fitArt(m, t) {
    const pos = m.geometry.attributes.position, uv = m.geometry.attributes.uv, b = new THREE.Box3().setFromBufferAttribute(pos), s = b.getSize(new THREE.Vector3());
    // the picture plane may face x or z: run u to the viewer's right as seen from its front
    const ax = s.x > s.z ? "x" : "z", nrm = m.geometry.attributes.normal, front = ax === "x" ? nrm.getZ(0) : -nrm.getX(0), lo = b.min[ax], wide = s[ax];
    const ar = wide / s.y, ir = t.image.width / t.image.height, w = Math.min(1, ar / ir), h = Math.min(1, ir / ar), U = new Float32Array(uv.count * 2);
    for (let i = 0; i < uv.count; i++) { let u = ((ax === "x" ? pos.getX(i) : pos.getZ(i)) - lo) / wide; if (front < 0) u = 1 - u; U[i * 2] = Math.min(1 - w / 2, .74) + (u - .5) * w; U[i * 2 + 1] = .5 + ((pos.getY(i) - b.min.y) / s.y - .5) * h; }
    m.geometry.setAttribute("uv", new THREE.BufferAttribute(U, 2)); m.material = new THREE.MeshStandardMaterial({ map: t, roughness: .7 });
  }
  const model = id => cache[id] ||= (async () => {
    const d = MODELS[id], inner = new THREE.Group(), spin = [], b = new THREE.Box3(), s = new THREE.Vector3(), c = new THREE.Vector3();
    for (const p of d.parts) {
      const g = await part(p), hold = new THREE.Group(); hold.add(g); hold.rotation.y = p.yaw || 0; hold.updateMatrixWorld(true);
      b.setFromObject(hold, true); b.getSize(s); const k = p.h ? p.h / s.y : 1; hold.scale.setScalar(k); b.getCenter(c);
      hold.position.set(-c.x * k + (p.x || 0), -b.min.y * k, -c.z * k + (p.z || 0)); inner.add(hold);
      if (d.spin) g.traverse(o => d.spin.test(o.name) && spin.push(o));
    }
    inner.updateMatrixWorld(true); b.setFromObject(inner, true); b.getSize(s); b.getCenter(c);
    const k = Math.min((d.tall || 1) / s.y, 1.22 / Math.hypot(s.x, s.z)); inner.scale.setScalar(k); inner.position.set(-c.x * k, -b.min.y * k, -c.z * k);
    const pose = new THREE.Group(); pose.add(inner); // tip the object toward the viewer without sinking it into the floor
    if (d.tilt) { pose.rotation.x = d.tilt; pose.updateMatrixWorld(true); b.setFromObject(pose, true); pose.position.y = -b.min.y; }
    if (d.hang) pose.position.y = .14;
    const turn = new THREE.Group(); turn.add(pose); turn.updateMatrixWorld(true); b.setFromObject(turn, true);
    return { turn, spin, d, h: b.max.y, foot: Math.max(s.x, s.z) * k };
  })();

  /* soft contact shadow that sits right under the object */
  const blob = (() => { const c = document.createElement("canvas"); c.width = c.height = 128; const g = c.getContext("2d"), r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, "rgba(40,26,14,.62)"); r.addColorStop(.45, "rgba(40,26,14,.24)"); r.addColorStop(1, "rgba(40,26,14,0)"); g.fillStyle = r; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();

  let still = reduce; try { still ||= localStorage.getItem("ds-motion") === "paused"; } catch {}
  const look = { x: 0, y: 0, tx: 0, ty: 0 };
  if (hover && !reduce) addEventListener("pointermove", e => { look.tx = e.clientX / innerWidth * 2 - 1; look.ty = e.clientY / innerHeight * 2 - 1; }, { passive: true });

  const stages = views.map(cv => {
    const host = cv.parentElement, slot = $(".slot", host), ctx = cv.getContext("2d"), scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(24, 1, .1, 30);
    const key = new THREE.DirectionalLight(0xfff0dc, 2.6); key.position.set(-2.2, 3.4, 2.4); key.castShadow = true; key.shadow.mapSize.set(512, 512); key.shadow.radius = 14; key.shadow.bias = -.0006; key.shadow.normalBias = .01;
    Object.assign(key.shadow.camera, { left: -1.6, right: 1.6, top: 1.6, bottom: -1.6, near: .5, far: 9 });
    const floor = new THREE.Mesh(new THREE.PlaneGeometry(14, 14).rotateX(-Math.PI / 2), new THREE.ShadowMaterial({ color: 0x3a2413, opacity: .22 })); floor.receiveShadow = true;
    const contact = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: blob, transparent: true, depthWrite: false, toneMapped: false })); contact.position.y = .002;
    scene.add(key, floor, contact); env.then(e => { scene.environment = e; scene.environmentIntensity = 1.05; dirty = 3; });
    const st = { cv, host, slot, ctx, scene, cam, contact, on: false, cur: null, want: null, grow: 1, spun: 0, vel: 0, drag: null };
    st.show = async id => { st.want = id; const m = await model(id); if (st.want !== id) return; st.next = m; if (!st.cur || still) { st.out = undefined; swap(st); } dirty = 3; host.classList.add("has-3d"); };
    new IntersectionObserver(([e]) => { st.on = e.isIntersecting; dirty = 3; if (st.on && !st.want) st.show(cv.dataset.model); }, { rootMargin: "35% 0px" }).observe(cv);
    // turn it by hand
    slot.addEventListener("pointerdown", e => { st.drag = e.clientX; slot.setPointerCapture(e.pointerId); });
    slot.addEventListener("pointermove", e => { if (st.drag === null) return; const dx = e.clientX - st.drag; st.drag = e.clientX; st.spun += dx * .009; st.vel = dx * .009; dirty = 3; });
    for (const n of ["pointerup", "pointercancel"]) slot.addEventListener(n, () => st.drag = null);
    return st;
  });
  function swap(st) { st.cur?.turn.removeFromParent(); st.cur = st.next; st.next = null; st.scene.add(st.cur.turn); st.grow = still ? 1 : 0; st.spun = 0; st.vel = 0; const f = st.cur.foot * (st.cur.d.hang ? 1.1 : 1.3); st.contact.scale.set(f, 1, f); st.contact.material.opacity = st.cur.d.hang ? .35 : 1; }

  let dirty = 3, W = 0, H = 0, last = performance.now(), t = 0, slow = 0;
  const box = el => el.getBoundingClientRect();
  function draw(st, dt) {
    const w = st.cv.clientWidth, h = st.cv.clientHeight; if (!w || !h) return;
    if (st.next) { st.out = Math.max(0, (st.out ?? 1) - dt * 7); if (!st.out) { st.out = undefined; swap(st); } }
    const m = st.cur; if (!m) return;
    const pw = Math.round(w * dpr), ph = Math.round(h * dpr); if (st.cv.width !== pw || st.cv.height !== ph) { st.cv.width = pw; st.cv.height = ph; }
    if (pw > W || ph > H) { W = Math.max(W, pw); H = Math.max(H, ph); renderer.setPixelRatio(1); renderer.setSize(W, H, false); }
    const q = box(st.slot), sw = st.slot.offsetWidth, sh = st.slot.offsetHeight, s = { left: q.left + (q.width - sw) / 2, top: q.top + (q.height - sh) / 2, width: sw, height: sh }, c = box(st.cv), ar = s.width / s.height;
    st.cam.aspect = ar; const need = 1.26 * Math.max(1, .98 / ar), dist = need / 2 / Math.tan(12 * Math.PI / 180), mid = m.d.hang ? .66 : .47;
    st.cam.position.set(0, mid + dist * .15, dist); st.cam.lookAt(0, mid, 0); st.cam.setViewOffset(s.width, s.height, c.left - s.left, c.top - s.top, w, h);
    st.grow = Math.min(1, st.grow + dt * 1.5); const g = 1 - Math.pow(1 - st.grow, 4), o = st.out ?? 1, k = (.82 + .18 * g) * (.86 + .14 * o);
    if (st.drag === null) { st.spun += st.vel; st.vel *= Math.exp(-3 * dt); }
    const pass = reduce ? 0 : (s.top + s.height / 2) / innerHeight - .5;
    m.turn.scale.setScalar(k); m.turn.rotation.y = m.d.yaw + st.spun + look.x * .28 + Math.sin(t * .45) * .1 - pass * .7 - (1 - g) * 1.1; m.turn.rotation.x = look.y * .03;
    for (const x of m.spin) x.rotation.x = -t * 1.3;
    st.cv.style.opacity = Math.min(g * 2.4, o);
    renderer.setViewport(0, H - ph, pw, ph); renderer.setScissor(0, H - ph, pw, ph); renderer.render(st.scene, st.cam);
    st.ctx.clearRect(0, 0, pw, ph); st.ctx.drawImage(renderer.domElement, 0, 0, pw, ph, 0, 0, pw, ph);
  }
  /* hero: the films on the inside of a slowly turning cylinder, seen from its middle */
  const wall = $(".wall"), ring = wall && $(".ring", wall), panes = wall ? $$(".pane", ring) : [];
  const W3 = { a: 0, v: still ? 0 : -.55, at: [], R: 0, on: true, drag: null, moved: 0, sy: scrollY };
  const bend = () => {
    if (!wall) return;
    const h = ring.offsetHeight, gap = Math.max(10, h * .045), w = panes.map(p => p.classList.contains("v") ? h * .5625 : h * 16 / 9);
    // radius at which all panes and gaps close the circle exactly
    const turn = R => w.reduce((s, x) => s + 2 * Math.atan(x / 2 / R) + gap / R, 0);
    let lo = h, hi = h * 12; for (let i = 0; i < 40; i++) { const m = (lo + hi) / 2; if (turn(m) > Math.PI * 2) lo = m; else hi = m; }
    const R = W3.R = hi; let a = -Math.atan(w[0] / 2 / R);
    W3.at = w.map(x => { const half = Math.atan(x / 2 / R), c = a + half; a = c + half + gap / R; return c; });
    panes.forEach((p, i) => { p.style.width = w[i] + "px"; p.style.marginLeft = -w[i] / 2 + "px"; });
    ring.style.perspective = R * .85 + "px"; wall.classList.add("bent"); W3.cut = Math.min(1.2, .35 + innerWidth / R); turnWall(0);
  };
  function turnWall(dt) {
    if (W3.drag === null) { W3.a += W3.v * dt; W3.v = damp(W3.v, still ? 0 : -.045, 1.6, dt); }
    panes.forEach((p, i) => {
      let d = (W3.at[i] + W3.a) % (Math.PI * 2); if (d > Math.PI) d -= Math.PI * 2; if (d < -Math.PI) d += Math.PI * 2;
      const show = Math.abs(d) < W3.cut, vis = show ? "visible" : "hidden"; if (p.style.visibility !== vis) p.style.visibility = vis;
      // each pane is placed on its own: a shared turning parent would sit behind the camera, where browsers cannot click its children
      if (show) p.style.transform = `translateZ(${W3.R}px) rotateY(${-d}rad) translateZ(${-W3.R}px)`;
    });
  }
  if (wall) {
    bend(); addEventListener("resize", bend); new IntersectionObserver(([e]) => W3.on = e.isIntersecting).observe(wall);
    addEventListener("scroll", () => { const d = scrollY - W3.sy; W3.sy = scrollY; if (!still && W3.on) W3.a -= Math.max(-60, Math.min(60, d)) * .0005; }, { passive: true });
    wall.addEventListener("dragstart", e => e.preventDefault());
    wall.addEventListener("pointerdown", e => { if (e.button) return; W3.drag = e.clientX; W3.moved = 0; W3.v = 0; });
    addEventListener("pointermove", e => { if (W3.drag === null) return; const d = e.clientX - W3.drag; W3.drag = e.clientX; W3.moved += Math.abs(d); W3.a += d / W3.R; W3.v = Math.max(-2, Math.min(2, d / W3.R * 40)); dirty = 3; });
    for (const n of ["pointerup", "pointercancel"]) addEventListener(n, () => W3.drag = null);
    wall.addEventListener("click", e => { if (W3.moved > 6) e.preventDefault(); });
  }
  const frame = now => {
    const raw = (now - last) / 1000, dt = Math.min(.05, raw); last = now; if (!still) t += dt;
    look.x = damp(look.x, still ? 0 : look.tx, 4, dt); look.y = damp(look.y, still ? 0 : look.ty, 4, dt);
    if (still && dirty <= 0) return; dirty--; if (wall && W3.on) turnWall(dt);
    for (const st of stages) if (st.on) draw(st, dt);
    slow = raw > .04 && raw < .2 ? slow + 1 : Math.max(0, slow - .5); if (slow > 45 && dpr > 1) { dpr = Math.max(1, dpr * .8); slow = 0; }
  };
  for (const n of ["scroll", "resize"]) addEventListener(n, () => dirty = 3, { passive: true });
  renderer.setAnimationLoop(frame);

  $$(".motion-btn").forEach(b => { const show = () => { b.setAttribute("aria-label", still ? "Play 3D motion" : "Pause 3D motion"); b.classList.toggle("is-still", still); };
    b.addEventListener("click", () => { still = !still; dirty = 3; try { localStorage.setItem("ds-motion", still ? "paused" : "playing"); } catch {} $$(".motion-btn").forEach(x => x.dispatchEvent(new Event("sync"))); }); b.addEventListener("sync", show); show(); });

  /* services: a deck of film thumbnails; hovering a service, swiping or Shuffle moves the deck */
  const sv = $("#services");
  if (sv && $(".deck", sv)) {
    const rows = $$(".srow", sv), deck = $(".deck", sv), cards = $$(".card", deck), n = cards.length, say = $(".deck-say", sv);
    const lean = [0, 3.2, -2.6, 4.6, -4.2, 5.6, -5.4]; let order = cards.map((_, i) => i), on = 0, hands = false, busy = 0;
    const pose = d => `translate(${d ? (d % 2 ? 1 : -1) * (3 + d * 1.5) : 0}px,${-d * 5}px) rotate(${lean[d]}deg) scale(${1 - d * .008})`;
    const settle = () => { order.forEach((c, d) => { cards[c].style.transform = pose(d); cards[c].style.zIndex = n - d; cards[c].classList.toggle("top", !d); }); rows.forEach((r, j) => r.classList.toggle("on", j === on)); };
    const ease = "cubic-bezier(.3,.7,.2,1)";
    // move one card from where it is, out to the side, then into its new place at the right height in the pile
    const fly = (c, via, from, delay, ms, zFrom, zTo) => { const el = cards[c], z = [zFrom, zTo];
      el.getAnimations().forEach(a => a.cancel()); el.style.zIndex = z[0];
      const a = el.animate([{ transform: from, easing: "cubic-bezier(.4,0,.6,1)" }, { transform: via, offset: .45, easing: ease }, { transform: el.style.transform }], { duration: ms, delay, fill: "backwards" }), token = busy;
      setTimeout(() => { if (token === busy) el.style.zIndex = z[1]; }, delay + ms * .45); return a; };
    const now = c => { const t = getComputedStyle(cards[c]).transform; return t === "none" ? pose(0) : t; };
    const begin = i => { on = i; busy++; };
    // deal service i to the top; the old top card goes out to one side and under the pile
    const pick = (i, dir = 1) => {
      if (i === on) return; const was = on, from = order.map((c, d) => [c, now(c), n - d]), direct = order[1] === i;
      order = [i, ...order.filter(c => c !== i && c !== was), was]; begin(i); settle(); if (still) return;
      for (const [c, t, z] of from) {
        const to = n - order.indexOf(c);
        if (c === was) fly(c, `translate(${dir * 74}%,-3%) rotate(${dir * 13}deg)`, t, 0, 720, n + 2, to);
        else if (c === i && !direct) fly(c, `translate(${-dir * 46}%,-5%) rotate(${-dir * 9}deg)`, t, 60, 680, z, n + 1);
        else { cards[c].getAnimations().forEach(a => a.cancel()); cards[c].animate([{ transform: t }, { transform: cards[c].style.transform }], { duration: 520, easing: ease }); }
      }
    };
    // riffle: split the pile left and right, then drop the cards back one by one in a new order
    const riffle = keep => {
      const from = order.map(c => [c, now(c)]), rest = cards.map((_, c) => c).filter(c => keep || c !== on);
      if (keep) order = [on, ...order.filter(c => c !== on)];
      else { for (let i = rest.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [rest[i], rest[j]] = [rest[j], rest[i]]; } order = [...rest, on]; }
      if (keep) busy++; else begin(order[0]); settle(); if (still) return;
      from.forEach(([c, t], d) => { if (keep && c === on) return; const to = order.indexOf(c), side = d % 2 ? 1 : -1;
        fly(c, `translate(${side * (side < 0 ? 24 + d * 2 : 36 + d * 3)}%,${(d - 3) * 9}px) rotate(${side * (5 + d * 1.6)}deg)`, t, (n - 1 - to) * 55, 760, n - d, n - to); });
    };
    const tell = () => { if (say) say.textContent = $("h3", rows[on]).textContent; };
    const next = d => { hands = true; d > 0 ? pick(order[1], 1) : pick(order[n - 1], -1); tell(); };
    settle();
    new IntersectionObserver(([e], ob) => { if (!e.isIntersecting) return; ob.disconnect(); if (!hands) riffle(true); setInterval(() => { if (!hands && !still && document.visibilityState === "visible" && box(deck).top < innerHeight * .7 && box(deck).bottom > innerHeight * .3) pick(order[1]); }, 4200); }, { threshold: .6 }).observe(deck);
    let wait = 0;
    rows.forEach((r, i) => { r.addEventListener("pointerenter", e => { if (e.pointerType !== "mouse") return; hands = true; clearTimeout(wait); wait = setTimeout(() => pick(i, i > on ? 1 : -1), 90); });
      r.addEventListener("pointerleave", () => clearTimeout(wait)); r.addEventListener("focus", () => { if (r.matches(":focus-visible")) { hands = true; pick(i); } }); });
    $(".deck-next", sv).addEventListener("click", () => next(1)); $(".deck-prev", sv).addEventListener("click", () => next(-1));
    $(".deck-shuffle", sv).addEventListener("click", () => { hands = true; riffle(false); tell(); });
    // swipe or throw the top card
    let x0 = null, dx = 0, el = null, moved = false;
    deck.addEventListener("dragstart", e => e.preventDefault());
    deck.addEventListener("pointerdown", e => { if (e.button) return; x0 = e.clientX; dx = 0; moved = false; el = cards[on]; hands = true; });
    addEventListener("pointermove", e => { if (x0 === null) return; dx = e.clientX - x0; if (Math.abs(dx) > 6) { if (!moved) { moved = true; busy++; el.getAnimations().forEach(a => a.cancel()); el.style.zIndex = n + 2; } el.style.transform = `translate(${dx}px,${Math.abs(dx) * -.04}px) rotate(${dx * .035}deg)`; } });
    const drop = e => { if (x0 === null) return; x0 = null; if (!moved) return; const go = e.type === "pointerup" && Math.abs(dx) > 70;
      if (go) { pick(order[1], Math.sign(dx)); tell(); } else { const t = el.style.transform; settle(); if (!still) el.animate([{ transform: t }, { transform: el.style.transform }], { duration: 420, easing: ease }); } };
    addEventListener("pointerup", drop); addEventListener("pointercancel", drop);
    deck.addEventListener("click", e => { if (moved) { e.preventDefault(); moved = false; } });
  }
  window.dsWorld = { renderer, stages, model, step: ms => { last = performance.now() - ms; dirty = 3; frame(performance.now()); } };
}
if (html.classList.contains("w3d")) { try { start(); } catch (e) { console.warn("3D unavailable, showing the flat page", e); html.classList.remove("w3d"); } }
