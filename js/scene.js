// DS Creative Studio — 3D hero: logo monolith + orbiting ring of films + particle field
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";

const canvas = document.getElementById("scene");
const hero = document.querySelector(".hero");
// film list comes from the static portfolio cards in the page
const films = [...document.querySelectorAll("#workGrid .film")].map(a => ({ id: a.dataset.id, v: a.dataset.v === "1", src: a.querySelector("img").getAttribute("src") }));
const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
const VERM = 0xff4936, IVORY = 0xf6f2e8;

let renderer;
try {
  renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: "high-performance" });
} catch (e) {
  window.dsReady?.(); throw e; // no WebGL: page still works without the 3D hero
}
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;

const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0x080808, 8, 17);
const camera = new THREE.PerspectiveCamera(38, 1, 0.1, 100);
camera.position.set(0, 0, 10);

/* loading progress → preloader */
const manager = new THREE.LoadingManager();
manager.onProgress = (_, done, total) => window.dsProgress?.(done / total);
manager.onLoad = () => window.dsReady?.();
manager.onError = () => {};
const texLoader = new THREE.TextureLoader(manager);
const loadTex = url => { const t = texLoader.load(url); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; };

/* lights */
scene.add(new THREE.AmbientLight(0xffffff, 0.55));
const key = new THREE.DirectionalLight(0xffffff, 1.6); key.position.set(4, 5, 6); scene.add(key);
const rim = new THREE.PointLight(VERM, 40, 20, 1.6); scene.add(rim);
const fill = new THREE.PointLight(0xffd9c9, 12, 18, 1.8); fill.position.set(-5, -2, 4); scene.add(fill);

/* root group (positioned per layout) */
const root = new THREE.Group(); scene.add(root);

/* logo monolith */
const logoTex = loadTex("assets/logo-tex.jpg");
const backCanvas = document.createElement("canvas"); backCanvas.width = backCanvas.height = 1024;
const backTex = new THREE.CanvasTexture(backCanvas); backTex.colorSpace = THREE.SRGBColorSpace;
new THREE.ImageLoader(manager).load("assets/logo-mark-white.png", img => {
  const c = backCanvas.getContext("2d");
  c.fillStyle = "#FF4936"; c.fillRect(0, 0, 1024, 1024);
  const s = 560, w = s * img.width / img.height;
  c.drawImage(img, (1024 - w) / 2, 200, w, s);
  c.fillStyle = "#F6F2E8"; c.font = "600 44px Montserrat, sans-serif"; c.textAlign = "center";
  c.letterSpacing = "18px"; c.fillText("CREATIVE STUDIO", 522, 880);
  backTex.needsUpdate = true;
});
const side = new THREE.MeshStandardMaterial({ color: 0x0d0d0d, metalness: 0.7, roughness: 0.28 });
const front = new THREE.MeshStandardMaterial({ map: logoTex, emissive: 0xffffff, emissiveMap: logoTex, emissiveIntensity: 0.55, roughness: 0.45, metalness: 0.05 });
const back = new THREE.MeshStandardMaterial({ map: backTex, emissive: 0xffffff, emissiveMap: backTex, emissiveIntensity: 0.35, roughness: 0.4 });
const mono = new THREE.Mesh(new RoundedBoxGeometry(2.3, 2.3, 0.32, 6, 0.1), [side, side, side, side, front, back]);
const monoPivot = new THREE.Group(); monoPivot.add(mono); root.add(monoPivot);

// glowing halo behind the monolith
const haloTex = (() => {
  const c = document.createElement("canvas"); c.width = c.height = 256;
  const g = c.getContext("2d"), gr = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  gr.addColorStop(0, "rgba(255,73,54,.55)"); gr.addColorStop(.45, "rgba(255,73,54,.15)"); gr.addColorStop(1, "rgba(255,73,54,0)");
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256); return new THREE.CanvasTexture(c);
})();
const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: haloTex, depthWrite: false, blending: THREE.AdditiveBlending }));
halo.scale.set(7, 7, 1); halo.position.z = -1.2; root.add(halo);

/* orbit ring of film cards */
const ringTilt = new THREE.Group(); ringTilt.rotation.set(0.32, 0, -0.16); root.add(ringTilt);
const ring = new THREE.Group(); ringTilt.add(ring);
const R = 3.7, cards = [];
films.forEach((f, i) => {
  const a = (i / films.length) * Math.PI * 2;
  const [w, h] = f.v ? [0.7, 1.24] : [1.5, 0.84];
  const mat = new THREE.MeshBasicMaterial({ map: loadTex(f.src), side: THREE.DoubleSide, transparent: true, opacity: 0.95 });
  const card = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat);
  const frame = new THREE.Mesh(new THREE.PlaneGeometry(w + 0.06, h + 0.06), new THREE.MeshBasicMaterial({ color: i % 4 === 0 ? VERM : 0x1b1b1b }));
  frame.position.z = -0.01; card.add(frame);
  card.position.set(Math.cos(a) * R, (i % 3 - 1) * 0.28, Math.sin(a) * R);
  card.lookAt(0, card.position.y, 0); card.rotateY(Math.PI);
  card.userData = { id: f.id, base: card.position.y, phase: i * 1.7 };
  ring.add(card); cards.push(card);
});

// thin orbit lines
const orbit = (r, op) => {
  const pts = new THREE.EllipseCurve(0, 0, r, r).getPoints(160).map(p => new THREE.Vector3(p.x, 0, p.y));
  const l = new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({ color: 0xb4b0a8, transparent: true, opacity: op }));
  ringTilt.add(l); return l;
};
orbit(R, 0.22); orbit(R + 0.9, 0.08);
const orbit2 = orbit(2.4, 0.18); orbit2.rotation.set(1.1, 0, 0.5);

/* particle field */
const N = innerWidth < 700 ? 700 : 1600;
const pos = new Float32Array(N * 3), col = new Float32Array(N * 3);
const cV = new THREE.Color(VERM), cI = new THREE.Color(IVORY);
for (let i = 0; i < N; i++) {
  const r = 4 + Math.random() * 9, t = Math.random() * Math.PI * 2, p = Math.acos(2 * Math.random() - 1);
  pos.set([r * Math.sin(p) * Math.cos(t), r * Math.cos(p) * 0.6, r * Math.sin(p) * Math.sin(t) - 2], i * 3);
  (Math.random() < 0.35 ? cV : cI).toArray(col, i * 3);
}
const pg = new THREE.BufferGeometry();
pg.setAttribute("position", new THREE.BufferAttribute(pos, 3));
pg.setAttribute("color", new THREE.BufferAttribute(col, 3));
const dotTex = (() => { const c = document.createElement("canvas"); c.width = c.height = 64; const g = c.getContext("2d"); const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, "#fff"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
const stars = new THREE.Points(pg, new THREE.PointsMaterial({ size: 0.06, map: dotTex, vertexColors: true, transparent: true, opacity: 0.85, depthWrite: false, blending: THREE.AdditiveBlending }));
scene.add(stars);

/* layout: logo on the right on wide screens, above the headline on phones */
let wide = true;
function resize() {
  const w = hero.clientWidth, h = hero.clientHeight;
  renderer.setSize(w, h, false);
  camera.aspect = w / h; camera.updateProjectionMatrix();
  wide = w / h > 1.05;
  const halfW = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)) * 10 * camera.aspect;
  if (wide) { root.position.set(halfW * 0.68, 0.15, 0); root.scale.setScalar(Math.min(0.9, halfW * 0.36 / R)); }
  else { root.position.set(0, 2.55, -1.5); root.scale.setScalar(Math.max(0.55, Math.min(0.8, w / 600))); }
}
new ResizeObserver(resize).observe(hero); resize();

/* interaction: pointer parallax, drag to spin ring, click card to play */
const pointer = new THREE.Vector2(), ndc = new THREE.Vector2(-2, -2), ray = new THREE.Raycaster();
let spinVel = 0, dragging = false, lastX = 0, downX = 0, downY = 0, hovered = null;
const toNdc = e => { const r = canvas.getBoundingClientRect(); ndc.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1); };
addEventListener("pointermove", e => {
  pointer.set(e.clientX / innerWidth * 2 - 1, -(e.clientY / innerHeight) * 2 + 1);
  if (e.target === canvas) toNdc(e); else ndc.set(-2, -2);
  if (dragging) { spinVel += (e.clientX - lastX) * 0.00035; lastX = e.clientX; }
});
canvas.addEventListener("pointerdown", e => { dragging = true; lastX = downX = e.clientX; downY = e.clientY; });
addEventListener("pointerup", e => {
  if (!dragging) return; dragging = false;
  if (Math.hypot(e.clientX - downX, e.clientY - downY) < 6 && e.target === canvas) {
    toNdc(e); ray.setFromCamera(ndc, camera);
    const hit = ray.intersectObjects(cards, false)[0];
    if (hit) window.openFilm?.(hit.object.userData.id);
  }
});

/* render only while the hero is visible */
let visible = true;
new IntersectionObserver(([e]) => { visible = e.isIntersecting; if (visible) tick(); }).observe(hero);

const clock = new THREE.Clock();
let running = false;
function tick() {
  if (running) return; running = true;
  const frame = () => {
    if (!visible) { running = false; return; }
    const t = clock.getElapsedTime();
    const sp = Math.min(1, scrollY / innerHeight); // hero scroll progress
    const m = reduce ? 0 : 1;

    // monolith: slow turn + follow pointer
    monoPivot.rotation.y = m * (t * 0.35) + pointer.x * 0.35;
    monoPivot.rotation.x = -pointer.y * 0.25 + Math.sin(t * 0.6) * 0.05 * m;
    mono.position.y = Math.sin(t * 1.1) * 0.12 * m;

    // ring spin with inertia
    spinVel *= 0.94;
    ring.rotation.y += (0.0025 * m + spinVel + sp * 0.01);
    cards.forEach(c => { c.position.y = c.userData.base + Math.sin(t + c.userData.phase) * 0.08 * m; });
    ringTilt.rotation.x = 0.32 + pointer.y * 0.08 + sp * 0.4;
    orbit2.rotation.z = 0.5 + t * 0.2 * m;

    stars.rotation.y = t * 0.02 * m; stars.rotation.x = pointer.y * 0.05;
    rim.position.set(Math.cos(t * 0.7) * 4 + root.position.x, 2 + Math.sin(t) * 1.2, 3);
    halo.material.opacity = 0.8 + Math.sin(t * 1.4) * 0.2;

    // camera parallax + scroll dolly
    camera.position.x += (pointer.x * 0.6 - camera.position.x) * 0.05;
    camera.position.y += (pointer.y * 0.4 - sp * 1.5 - camera.position.y) * 0.05;
    camera.position.z = 10 + sp * 3;
    camera.lookAt(root.position.x * 0.35, -sp * 1.2, 0);

    // hover on cards
    if (!dragging) {
      ray.setFromCamera(ndc, camera);
      const hit = ray.intersectObjects(cards, false)[0]?.object || null;
      if (hit !== hovered) { hovered = hit; canvas.style.cursor = hit ? "pointer" : "grab"; document.body.dataset.hot = hit ? "1" : ""; }
    }
    cards.forEach(c => { const s = c === hovered ? 1.18 : 1; c.scale.x += (s - c.scale.x) * 0.15; c.scale.y = c.scale.x; });

    renderer.render(scene, camera);
    requestAnimationFrame(frame);
  };
  requestAnimationFrame(frame);
}
tick();
