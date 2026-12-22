// The cinema camera. Lens axis runs along +z through the origin, so the visitor can be flown straight through the glass.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { C, M, mesh, cyl, lathe, instanced, glowSprite, canvasTex, clamp, span, ease } from "./kit.js";

const irisMat = () => new THREE.ShaderMaterial({
  transparent: true,
  uniforms: { r: { value: .1 }, turn: { value: 0 } },
  vertexShader: `varying vec2 p; void main(){ p = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.); }`,
  // nine overlapping blades; every blade is a half-plane tangent to the opening
  fragmentShader: `varying vec2 p; uniform float r, turn; const float N = 9.; const float T = 6.2831853;
    void main(){
      float len = length(p), stp = T / N, a = atan(p.y, p.x) - turn;
      if (len < r) discard;
      float k = ceil((a - acos(clamp(r / len, -1., 1.))) / stp);
      float th = k * stp + turn; vec2 n = vec2(cos(th), sin(th));
      float d = dot(p, n) - r; if (d < 0.) discard;
      float along = dot(p, vec2(-n.y, n.x));
      vec3 c = mix(vec3(.085,.08,.078), vec3(.018), smoothstep(0., .42, d));
      c += vec3(.5,.46,.42) * smoothstep(.014, 0., d) * .7;
      c += vec3(1.,.29,.21) * pow(max(0., .5 + along * .9), 4.) * .16;
      gl_FragColor = vec4(c, 1.);
      #include <colorspace_fragment>
    }`
});

export function buildCine(tex) {
  const g = new THREE.Group(), body = new THREE.Group(), lens = new THREE.Group();
  g.add(body, lens);

  /* ---- lens ---- */
  const barrel = new THREE.Mesh(lathe([[.8, -.45], [.98, -.45], [.98, .3], [1.05, .34], [1.05, .82], [.99, .86], [.99, 1.14], [1.24, 1.52], [1.24, 1.6], [1.17, 1.6], [.9, 1.16], [.84, 1.05], [.84, .62], [.77, .6], [.77, .1], [.74, .02]], 96), M.lacquer.clone());
  barrel.material.side = THREE.DoubleSide; barrel.geometry.rotateX(Math.PI / 2); lens.add(barrel);
  const focus = instanced(new THREE.BoxGeometry(.05, .04, .4), M.rubber, 72, (o, i) => { const a = i / 72 * Math.PI * 2; o.position.set(Math.cos(a) * 1.065, Math.sin(a) * 1.065, .58); o.rotation.z = a + Math.PI / 2; });
  lens.add(focus);
  const ring = (r, t, z, m) => { const k = mesh(new THREE.TorusGeometry(r, t, 12, 96), m, 0, 0, z); lens.add(k); return k; };
  ring(1.0, .022, .94, M.verm); ring(1.24, .018, 1.6, M.steel); ring(.82, .018, 1.03, M.steel); ring(.76, .012, .6, M.verm); ring(.755, .012, .34, M.steel);
  const tick = instanced(new THREE.BoxGeometry(.008, .008, .07), M.ivory, 48, (o, i) => { const a = i / 48 * Math.PI * 2; o.position.set(Math.cos(a) * .995, Math.sin(a) * .995, 1.05); o.scale.z = i % 4 ? .6 : 1.4; });
  lens.add(tick);

  const glassMat = new THREE.MeshPhysicalMaterial({ color: 0x1a1030, roughness: .02, metalness: 0, transparent: true, opacity: .34, clearcoat: 1, iridescence: 1, iridescenceIOR: 1.7, iridescenceThicknessMinimum: 180, iridescenceThicknessMaximum: 420, envMapIntensity: 1.6, depthWrite: false });
  const dome = (r, R, z) => { const t = Math.asin(r / R), q = new THREE.SphereGeometry(R, 64, 24, 0, Math.PI * 2, 0, t); q.rotateX(Math.PI / 2); q.translate(0, 0, -Math.cos(t) * R); const m = mesh(q, glassMat, 0, 0, z); lens.add(m); return m; };
  const glass = [dome(.84, 1.5, 1.06), dome(.76, 1.9, .5)];
  const iris = mesh(new THREE.CircleGeometry(.78, 96), irisMat(), 0, 0, .16); lens.add(iris);
  const light = mesh(new THREE.CircleGeometry(1.4, 48), new THREE.MeshBasicMaterial({ color: C.verm, toneMapped: false, fog: false }), 0, 0, -.28); lens.add(light);
  const flare = glowSprite(C.verm, 1.7, .55); flare.position.z = .3; lens.add(flare);

  /* ---- body ---- */
  const rb = (w, h, d, r = .08) => new RoundedBoxGeometry(w, h, d, 5, r);
  body.add(mesh(rb(2.35, 2.15, 2.9, .16), M.lacquer, 0, 0, -1.92));
  body.add(mesh(rb(2.5, .16, 2.4, .05), M.verm, 0, -.62, -1.92));
  body.add(mesh(rb(2.42, .1, 2.6, .04), M.dark, 0, .74, -1.9));
  body.add(mesh(cyl(1.08, .14, 64).rotateX(Math.PI / 2), M.dark, 0, 0, -.43));
  for (const [x, y] of [[-1, .9], [1, .9], [-1, -.9], [1, -.9]]) body.add(mesh(cyl(.055, .05, 6).rotateX(Math.PI / 2), M.steel, x, y, -.46));
  // film magazine: the two reels
  const reels = [];
  const holes = new THREE.Shape(); holes.absarc(0, 0, .98, 0, Math.PI * 2);
  for (let i = 0; i < 5; i++) { const a = i / 5 * Math.PI * 2, h = new THREE.Path(); h.absarc(Math.cos(a) * .58, Math.sin(a) * .58, .235, 0, Math.PI * 2, true); holes.holes.push(h); }
  const plate = new THREE.ExtrudeGeometry(holes, { depth: .06, bevelEnabled: true, bevelSize: .015, bevelThickness: .015, bevelSegments: 2, curveSegments: 40 }); plate.rotateY(Math.PI / 2);
  for (const [z, y, fill] of [[-1.05, 1.95, .86], [-2.92, 2.2, .6]]) {
    const r = new THREE.Group(); r.position.set(0, y, z);
    r.add(mesh(plate, M.steel, .2), mesh(plate, M.steel, -.26), mesh(cyl(fill, .36, 64).rotateZ(Math.PI / 2), M.rubber), mesh(cyl(.17, .66, 32).rotateZ(Math.PI / 2), M.verm));
    body.add(r); reels.push(r);
  }
  body.add(mesh(rb(.3, 1.1, .5, .08), M.lacquer, 0, 1.4, -1.9));
  // eyepiece, side monitor, rods, tally
  const eye = new THREE.Group(); eye.position.set(-1.42, .55, -2.3);
  eye.add(mesh(cyl(.17, 1.3, 32).rotateX(Math.PI / 2), M.dark), mesh(cyl(.27, .26, 32, .2).rotateX(-Math.PI / 2), M.rubber, 0, 0, -.72)); body.add(eye);
  const mon = new THREE.Group(); mon.position.set(1.95, .72, -.95); mon.rotation.set(0, -.18, 0);
  mon.add(mesh(rb(1.36, .86, .1, .04), M.lacquer), mesh(new THREE.PlaneGeometry(1.24, .7), new THREE.MeshBasicMaterial({ map: tex, toneMapped: false }), 0, 0, .056));
  mon.add(mesh(cyl(.03, .9, 12).rotateZ(Math.PI / 2), M.steel, -.75, -.3, -.1)); body.add(mon);
  for (const x of [-.62, .62]) body.add(mesh(cyl(.05, 3.2, 20).rotateX(Math.PI / 2), M.steel, x, -1.24, -.7));
  body.add(mesh(rb(1.6, .2, .3, .05), M.dark, 0, -1.24, .35));
  const tally = mesh(new THREE.SphereGeometry(.07, 20, 16), M.glow, .92, .92, -.46), tg = glowSprite(C.verm, .9, .8); tg.position.copy(tally.position); tg.position.z += .1; body.add(tally, tg);
  // head and tripod
  body.add(mesh(rb(1.5, .24, 1.8, .06), M.dark, 0, -1.42, -1.8), mesh(cyl(.42, .5, 40, .5), M.lacquer, 0, -1.78, -1.8), mesh(cyl(.62, .12, 40), M.verm, 0, -2.04, -1.8));
  for (let i = 0; i < 3; i++) {
    const a = i / 3 * Math.PI * 2 + Math.PI / 2, leg = new THREE.Group(); leg.position.set(0, -2.1, -1.8);
    const k = mesh(cyl(.09, 5.4, 16, .055), M.lacquer, 0, -2.7, 0), s = new THREE.Group(); s.add(k, mesh(cyl(.115, .22, 16), M.steel, 0, -2.1, 0)); s.rotation.z = .36; leg.rotation.y = a; leg.add(s); body.add(leg);
  }
  // the DS mark on both flanks
  new THREE.TextureLoader().load((window.DS_ROOT || "") + "assets/logo-mark-white.png", t => {
    t.colorSpace = THREE.SRGBColorSpace;
    const mk = new THREE.MeshBasicMaterial({ map: t, transparent: true, toneMapped: false, opacity: .92 }), h = .72, w = h * t.image.width / t.image.height;
    for (const s of [-1, 1]) { const q = mesh(new THREE.PlaneGeometry(w, h), mk, s * 1.182, .1, -2.35); q.rotation.y = s * Math.PI / 2; body.add(q); }
  });

  const vC = new THREE.Color(C.verm), iC = new THREE.Color(C.ivory);
  let yaw = -1.9, pitch = 0;
  return {
    group: g,
    /* p: 0 resting shot → 1 through the iris; look: pointer −1..1; idle: seconds */
    update(p, look, idle, dt, rest = -.5) {
      const steer = 1 - ease(span(p, .1, .42));
      const ty = (rest + look.x * .42) * steer, tx = -look.y * .2 * steer, k = 1 - Math.exp(-3.2 * dt);
      yaw += (ty - yaw) * k; pitch += (tx - pitch) * k;
      if (p > .45) { yaw = 0; pitch = 0; }
      g.rotation.set(pitch, yaw, 0); g.position.y = Math.sin(idle * .7) * .04 * steer;
      reels[0].rotation.x = idle * .9 + p * 9; reels[1].rotation.x = idle * 1.15 + p * 11;
      focus.rotation.z = look.x * .5 * steer + p * 2.4; tick.rotation.z = -focus.rotation.z * .5;
      const open = ease(span(p, .3, .86));
      iris.material.uniforms.r.value = .13 + Math.sin(idle * 1.1) * .012 + open * .64;
      iris.material.uniforms.turn.value = open * 1.5;
      light.material.color.copy(vC).lerp(iC, ease(span(p, .34, .74)));
      flare.material.opacity = .55 * (1 - span(p, .3, .6));
      glassMat.opacity = .34 * (1 - ease(span(p, .5, .72)));
      const on = Math.sin(idle * 3.4) > -.3; tg.material.opacity = on ? .8 : .12;
    }
  };
}
