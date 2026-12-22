// Real, scanned-quality objects on an ivory studio sweep. Each .view canvas sits in normal page flow and
// draws its object inside the .slot next to it, so the layout (not the camera) decides where things go.
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { HDRLoader } from "three/addons/loaders/HDRLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";

const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const root = window.DS_ROOT || "", html = document.documentElement;
const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches, hover = matchMedia("(hover: hover) and (pointer: fine)").matches;
const damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt));

/* file(s), which way they face, and parts to leave out */
const TRIBUTE_STILL = "papa-hamesha-tere-saath-hain-tribute";
const MODELS = {
  camera: { parts: [{ f: "vintage_video_camera" }], yaw: .55 },
  projector: { parts: [{ f: "filmstrip_projector_8mm", drop: /cable|connector|schuko/ }], yaw: -.6, spin: /spool_(takeup|feed)$/ },
  product: { parts: [{ f: "Camera_01", drop: /strap/ }], yaw: .5 },
  wedding: { parts: [{ f: "Chandelier_03" }], yaw: 0, hang: true, tall: 1.15 },
  kids: { parts: [{ f: "rubber_duck_toy" }], yaw: .6 },
  women: { parts: [{ f: "strawberry_chocolate_cake" }], yaw: .2, tilt: .22 },
  men: { parts: [{ f: "gamepad", near: true }], yaw: 0, tilt: .75 },
  musical: { parts: [{ f: "boombox" }], yaw: .45 },
  tribute: { parts: [{ f: "standing_picture_frame_01", h: 1, art: true, yaw: -Math.PI / 2 + .16, x: -.3 }, { f: "brass_diya_lantern", h: .62, drop: /chain|connection/, x: .5, z: .28 }], yaw: 0 }
};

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
    st.show = async id => { st.want = id; const m = await model(id); if (st.want !== id) return; st.next = m; if (!st.cur || still) swap(st); dirty = 3; host.classList.add("has-3d"); };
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
    if (st.next) { st.out = (st.out ?? 1) - dt * 6; if (st.out <= 0) { st.out = undefined; swap(st); } }
    const m = st.cur; if (!m) return;
    const pw = Math.round(w * dpr), ph = Math.round(h * dpr); if (st.cv.width !== pw || st.cv.height !== ph) { st.cv.width = pw; st.cv.height = ph; }
    if (pw > W || ph > H) { W = Math.max(W, pw); H = Math.max(H, ph); renderer.setPixelRatio(1); renderer.setSize(W, H, false); }
    const s = box(st.slot), c = box(st.cv), ar = s.width / s.height;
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
  const frame = now => {
    const raw = (now - last) / 1000, dt = Math.min(.05, raw); last = now; if (!still) t += dt;
    look.x = damp(look.x, still ? 0 : look.tx, 4, dt); look.y = damp(look.y, still ? 0 : look.ty, 4, dt);
    if (still && dirty <= 0) return; dirty--;
    for (const st of stages) if (st.on) draw(st, dt);
    slow = raw > .04 && raw < .2 ? slow + 1 : Math.max(0, slow - .5); if (slow > 45 && dpr > 1) { dpr = Math.max(1, dpr * .8); slow = 0; }
  };
  for (const n of ["scroll", "resize"]) addEventListener(n, () => dirty = 3, { passive: true });
  renderer.setAnimationLoop(frame);

  $$(".motion-btn").forEach(b => { const show = () => { b.setAttribute("aria-label", still ? "Play 3D motion" : "Pause 3D motion"); b.classList.toggle("is-still", still); };
    b.addEventListener("click", () => { still = !still; dirty = 3; try { localStorage.setItem("ds-motion", still ? "paused" : "playing"); } catch {} $$(".motion-btn").forEach(x => x.dispatchEvent(new Event("sync"))); }); b.addEventListener("sync", show); show(); });

  /* services: the list drives the object */
  const sv = $("#services"), st = sv && stages.find(s => sv.contains(s.cv));
  if (st) {
    const rows = $$(".srow", sv), cap = $(".svc-cap", sv), list = $(".srows", sv); let on = -1, hands = false, seen = false;
    const pick = i => { if (i === on) return; on = i; rows.forEach((r, j) => r.classList.toggle("on", j === i)); if (seen) st.show(rows[i].dataset.s); if (cap) { cap.textContent = $("p", rows[i]).textContent; } };
    st.want = "-"; pick(0);
    new IntersectionObserver(([e], ob) => { if (!e.isIntersecting) return; ob.disconnect(); seen = true; st.show(rows[on].dataset.s).then(async () => { for (const r of rows) await model(r.dataset.s).catch(() => {}); }); }, { rootMargin: "60% 0px" }).observe(sv);
    rows.forEach((r, i) => { r.addEventListener("pointerenter", e => { if (e.pointerType === "mouse") { hands = true; pick(i); } }); r.addEventListener("focus", () => { hands = true; pick(i); }); });
    list.addEventListener("scroll", () => { if (list.scrollWidth > list.clientWidth + 4) { const m = box(list).left + list.clientWidth / 2; let b = 0, bd = 1e9; rows.forEach((r, i) => { const q = box(r), d = Math.abs(q.left + q.width / 2 - m); if (d < bd) { bd = d; b = i; } }); pick(b); } }, { passive: true });
    setInterval(() => { if (!hands && !still && st.on && list.scrollWidth <= list.clientWidth + 4) pick((on + 1) % rows.length); }, 4200);
  }
  window.dsWorld = { renderer, stages, model, step: ms => { last = performance.now() - ms; dirty = 3; frame(performance.now()); } };
}
if (html.classList.contains("w3d")) { try { start(); } catch (e) { console.warn("3D unavailable, showing the flat page", e); html.classList.remove("w3d"); } }
