// DS Creative Studio: one continuous take. The page scroll is the dolly; every section is a mark on the track.
import * as THREE from "three";
import { C, M, clamp, lerp, span, ease, damp, studioEnv, mesh, cyl, glowSprite, canvasTex } from "./kit.js";
import { buildCine } from "./cine.js";
import { buildStrip } from "./strip.js";
import { buildBlocks } from "./blocks.js";
import { buildProp, buildClapper } from "./props.js";

const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const root = window.DS_ROOT || "", html = document.documentElement, canvas = $("#world");
const film = slug => `${root}assets/films/${slug}.webp`;
const phone = () => innerWidth < 860;

function start() {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance" });
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.12;
  let dpr = Math.min(devicePixelRatio, phone() ? 1.6 : 1.75); renderer.setPixelRatio(dpr);

  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(38, 1, .05, 60);
  const black = new THREE.Color(C.black), ivory = new THREE.Color(C.ivory), bg = black.clone();
  scene.background = bg; scene.fog = new THREE.Fog(bg, 12, 26); scene.environment = studioEnv(renderer);
  const key = new THREE.DirectionalLight(0xfff1e0, 1.7), rim = new THREE.PointLight(C.verm, 60, 22, 1.7); scene.add(key, key.target, rim);

  const loader = new THREE.TextureLoader();
  const tex = slug => { const t = loader.load(film(slug)); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; };
  const look = new THREE.Vector2(), aim = new THREE.Vector2();
  addEventListener("pointermove", e => { if (e.pointerType !== "touch") aim.set(e.clientX / innerWidth * 2 - 1, -(e.clientY / innerHeight) * 2 + 1); }, { passive: true });

  /* idle motion can be paused by the visitor */
  let still = false; try { still = localStorage.getItem("ds-motion") === "paused"; } catch {}
  $$(".motion-btn").forEach(b => {
    const show = () => { b.setAttribute("aria-label", still ? "Play 3D motion" : "Pause 3D motion"); b.classList.toggle("is-still", still); };
    b.addEventListener("click", () => { still = !still; try { localStorage.setItem("ds-motion", still ? "paused" : "playing"); } catch {} show(); }); show();
  });

  const view = { sx: 0, sy: 0 };
  function size() {
    const w = canvas.clientWidth, h = canvas.clientHeight; renderer.setSize(w, h, false); cam.aspect = w / h;
    cam.fov = w < h ? 50 : 38; cam.updateProjectionMatrix();
  }
  const frameShift = () => { const w = canvas.clientWidth, h = canvas.clientHeight; cam.setViewOffset(w, h, -view.sx * w, view.sy * h, w, h); };

  const app = canvas.dataset.world === "home" ? home() : still_life();
  addEventListener("resize", () => { size(); app.layout?.(); }); size(); app.layout?.();
  if (document.fonts) document.fonts.ready.then(() => app.layout?.());
  addEventListener("load", () => app.layout?.());

  /* loop, with automatic resolution drop on slow GPUs */
  let last = performance.now(), idle = 0, slow = 0, shown = false;
  const frame = now => {
    const raw = (now - last) / 1000, dt = Math.min(.05, raw); last = now; if (!still) idle += dt;
    look.x = damp(look.x, aim.x, 4, dt); look.y = damp(look.y, aim.y, 4, dt);
    if (app.update(dt, idle) === false) return;           // covered by page content: nothing to draw
    frameShift(); renderer.render(scene, cam);
    if (!shown) { shown = true; html.classList.add("world-on"); }
    slow = raw > .04 && raw < .2 ? slow + 1 : Math.max(0, slow - .5);
    if (slow > 45 && dpr > 1) { dpr = Math.max(1, dpr * .8); renderer.setPixelRatio(dpr); size(); slow = 0; }
  };
  window.dsWorld = { renderer, scene, cam, app, step: ms => { const n = performance.now(); last = n - ms; frame(n); } };
  renderer.compileAsync(scene, cam).finally(() => renderer.setAnimationLoop(frame));

  /* ================= inner pages: one prop on a plinth ================= */
  function still_life() {
    const id = canvas.dataset.prop, host = canvas.parentElement, g = new THREE.Group(); scene.add(g);
    let tick;
    if (id === "camera") { const c = buildCine(tex("garden-of-forever-wedding-teaser")); g.add(c.group); c.group.scale.setScalar(.82); tick = (t, dt) => c.update(0, look, t, dt, -.62); }
    else { const p = buildProp(id, tex("papa-hamesha-tere-saath-hain-tribute")); g.add(p.group, plinth()); g.position.y = -1; tick = t => { p.tick(t); g.rotation.y = -.35 + look.x * .5 + Math.sin(t * .3) * .25; g.rotation.x = .1 - look.y * .1; }; }
    let on = true; new IntersectionObserver(([e]) => on = e.isIntersecting).observe(host);
    cam.position.set(0, .35, id === "camera" ? 9.5 : 7.2); key.position.set(-4, 6, 7); rim.position.set(3, 1.5, -3);
    return { update(dt, t) { if (!on) return false; const wide = canvas.clientWidth > 860; view.sx = wide ? .25 : .16; view.sy = wide ? -.01 : .22; if (!wide) cam.position.z = id === "camera" ? 14.5 : 11; tick(t, dt); } };
  }

  function plinth() {
    const g = new THREE.Group();
    g.add(mesh(cyl(1.55, .22, 96), M.lacquer, 0, -.13, 0), mesh(new THREE.TorusGeometry(1.55, .018, 10, 120).rotateX(Math.PI / 2), M.glow, 0, -.05, 0));
    return g;
  }

  /* ================= homepage: the whole take ================= */
  function home() {
    const Z = { strip: -21, wall: -42, ring: -64, room: -97, clap: -127 };
    const sec = Object.fromEntries(["top", "studio", "ai", "services", "work", "finale"].map(id => [id, $("#" + id)]));

    const cine = buildCine(tex("garden-of-forever-wedding-teaser")); scene.add(cine.group);

    let strip = null;
    const slugs = ["agent-nisha-kids-birthday-video", "garden-of-forever-wedding-teaser", "little-superhero-3rd-birthday-video", "poondhendral-tamil-lyric-video", "sandhiya-suhaas-wedding-invitation", "level-26-unlocked-birthday-video", "shruthi-elegant-birthday-video", "papa-hamesha-tere-saath-hain-tribute"];
    Promise.all(slugs.map(s => new Promise(r => { const i = new Image(); i.onload = () => r(i); i.onerror = () => r(null); i.src = film(s); }))).then(a => { strip = buildStrip(a.filter(Boolean)); strip.group.position.z = Z.strip; scene.add(strip.group); });

    const cells = phone() ? [64, 36] : [112, 63];
    const wall = buildBlocks([slugs[0], slugs[2], slugs[1], slugs[5]].map(tex), ...cells); wall.mesh.position.z = Z.wall; scene.add(wall.mesh);

    /* services carousel */
    const ids = $$(".srow", sec.services).map(a => a.dataset.s), ring = new THREE.Group(), R = 5.4, props = ids.map((id, i) => {
      const p = buildProp(id, tex("papa-hamesha-tere-saath-hain-tribute")), holder = new THREE.Group(), a = i / ids.length * Math.PI * 2;
      holder.add(p.group, plinth()); holder.position.set(Math.sin(a) * R, 0, Math.cos(a) * R); ring.add(holder); return { ...p, holder, a };
    });
    ring.position.set(0, -1.15, Z.ring); scene.add(ring);
    const pool = mesh(new THREE.PlaneGeometry(26, 26).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, toneMapped: false, map: canvasTex(256, 256, g => { const r = g.createRadialGradient(128, 128, 0, 128, 128, 128); r.addColorStop(0, "rgba(255,86,60,.34)"); r.addColorStop(.35, "rgba(255,73,54,.1)"); r.addColorStop(1, "rgba(255,73,54,0)"); g.fillStyle = r; g.fillRect(0, 0, 256, 256); }) }), 0, -1.42, Z.ring + R); scene.add(pool);

    /* screening room: projector beam */
    const beam = new THREE.Group(), cone = mesh(new THREE.ConeGeometry(5.2, 15, 64, 1, true).translate(0, -7.5, 0).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { t: { value: 0 } },
      vertexShader: `varying vec2 u; void main(){ u = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.); }`,
      fragmentShader: `varying vec2 u; uniform float t; void main(){ float r = sin(u.x*62.+t*.5)*.5+.5; r *= sin(u.x*23.-t*.3)*.5+.5; gl_FragColor = vec4(vec3(1.,.72,.55)*(.05+r*.12)*pow(u.y,1.6), 1.); }` }));
    const bulb = glowSprite(0xffe2c4, 3.6, .9); beam.add(cone, bulb); beam.position.set(4.6, 3.2, Z.room - 6); beam.rotation.set(.2, -.32, 0); scene.add(beam);

    const clap = buildClapper(); const clapHold = new THREE.Group(); clapHold.add(clap.group); clapHold.position.z = Z.clap; scene.add(clapHold);

    /* dust that streams past the lens for the whole take */
    const ND = phone() ? 260 : 620, dp = new Float32Array(ND * 3); for (let i = 0; i < ND; i++) dp.set([(Math.random() - .5) * 26, (Math.random() - .5) * 15, Math.random() * 24], i * 3);
    const dg = new THREE.BufferGeometry(); dg.setAttribute("position", new THREE.BufferAttribute(dp, 3));
    const dust = new THREE.Points(dg, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { z: { value: 0 }, t: { value: 0 }, c: { value: new THREE.Color() }, o: { value: .5 }, px: { value: 1 } },
      vertexShader: `uniform float z,t,px; varying float a; void main(){ vec3 p = position; p.x += sin(t*.2+p.z)*.5; p.y += sin(t*.16+p.x)*.4; float d = mod(p.z + z, 24.); a = smoothstep(.4,3.,d)*smoothstep(24.,14.,d); vec4 m = vec4(p.xy, -d, 1.); gl_Position = projectionMatrix*m; gl_PointSize = min(px*34./d, 14.); }`,
      fragmentShader: `uniform vec3 c; uniform float o; varying float a; void main(){ float r = length(gl_PointCoord-.5); gl_FragColor = vec4(c, smoothstep(.5,.0,r)*a*o); }` })); dust.frustumCulled = false; scene.add(dust);

    /* page marks → camera track */
    let T = {}, track = [], vh = 1;
    const layout = () => {
      vh = innerHeight; const y = el => el.getBoundingClientRect().top + scrollY; T = {};
      for (const k in sec) { const t = y(sec[k]), h = sec[k].offsetHeight; T[k] = { t, h, e: t + h - vh }; }
      const m = phone(), at = (k, p) => lerp(T[k].t, T[k].e, p);
      // [scroll, camera z, frame shift x, frame shift y]
      track = [
        [T.top.t, m ? 15 : 10.8, m ? .02 : .225, m ? .225 : .02], [at("top", .42), 5.2, 0, 0], [at("top", .92), .72, 0, 0], [at("top", 1), .5, 0, 0],
        [T.studio.t, -9, m ? .06 : .24, 0], [T.ai.t - vh * 1.1, -15.5, m ? 0 : .2, 0], [T.ai.t - vh * .1, m ? -20.5 : -26.4, m ? 0 : .225, m ? .2 : 0],
        [at("ai", .9), m ? -21 : -27, m ? 0 : .225, m ? .2 : 0], [at("ai", 1), -33, .1, .06], [T.services.t, m ? -47.6 : -50, m ? 0 : .22, m ? .17 : 0],
        [T.services.e, m ? -47.6 : -50.4, m ? 0 : .22, m ? .17 : 0], [T.work.t, Z.room + 7, 0, 0], [T.work.t + T.work.h, Z.room + 3, 0, 0],
        [T.finale.t - vh * .9, Z.clap + 16, 0, 0], [T.finale.t, m ? Z.clap + 11 : Z.clap + 9.6, m ? 0 : .25, m ? .15 : 0], [T.finale.e, m ? Z.clap + 10 : Z.clap + 8.8, m ? 0 : .25, m ? .15 : 0]
      ];
    };
    const steps = $$(".ai-card", sec.ai), rows = $$(".srow", sec.services), covers = $$("[data-cover]");
    // focusing a service with the keyboard brings its prop to the front
    rows.forEach((r, i) => r.addEventListener("focus", () => { if (r.matches(":focus-visible")) scrollTo({ top: lerp(T.services.t, T.services.e, (i + .5) / rows.length), behavior: "auto" }); }));
    const pinIn = (el, v) => el && el.style.setProperty("--p", v.toFixed(4));
    let S = scrollY, turn = 0, aiOn = -1, svcOn = -1;
    const pct = (k, s = S) => span(s, T[k].t, T[k].e);

    return { layout, update(dt, t) {
      if (Math.abs(scrollY - S) > vh * 6) S = scrollY; S = damp(S, scrollY, 7, dt);
      if (covers.some(c => { const r = c.getBoundingClientRect(); return r.top <= 0 && r.bottom >= vh; })) return false;
      let i = 0; while (i < track.length - 2 && S > track[i + 1][0]) i++;
      const a = track[i], b = track[i + 1], k = span(S, a[0], b[0]), z = lerp(a[1], b[1], k);
      view.sx = lerp(a[2], b[2], k); view.sy = lerp(a[3], b[3], k);
      const heroP = pct("top"), inHero = S < T.top.e + 2, steady = inHero ? 1 - span(heroP, .15, .4) : 1;
      cam.position.set(look.x * .3 * steady, look.y * .2 * steady, z); cam.rotation.set(look.y * .012 * steady, -look.x * .018 * steady, 0);

      /* backdrop: black set → ivory gallery → black again */
      const iv = heroP >= .93 ? 1 - ease(span(S, T.ai.t - vh * 1.2, T.ai.t - vh * .82)) : 0;
      bg.copy(black).lerp(ivory, iv); scene.fog.color.copy(bg); html.classList.toggle("on-ivory", iv > .5);
      key.position.set(-4, 7, z + 1); key.target.position.set(0, 0, z - 8); rim.position.set(4.2, 1.6, z - 11); rim.intensity = 60 * (1 - iv);
      dust.material.uniforms.z.value = -z; dust.material.uniforms.t.value = t; dust.material.uniforms.px.value = dpr; dust.material.uniforms.o.value = lerp(.5, .16, iv); dust.material.uniforms.c.value.setHex(iv > .5 ? 0x5a5148 : 0xffd9c2);
      dust.visible = !(inHero && heroP > .5 && heroP < .93);

      cine.group.visible = inHero && heroP < .93;
      if (cine.group.visible) { rim.position.set(4.6, 3.6, -6.2); rim.intensity = 34; cine.update(heroP, look, t, dt, phone() ? -.42 : -.5); }
      pinIn(sec.top, heroP); sec.top.style.setProperty("--v", heroP > .2 ? "hidden" : "visible");

      if (strip) { const v = S > T.top.e - vh * .1 && S < T.ai.t - vh * .2; strip.group.visible = v; if (v) { const p = span(S, T.studio.t - vh, T.ai.t); strip.update(p, t); const out = ease(span(S, T.ai.t - vh * 1.25, T.ai.t - vh * .45)); strip.group.position.set(out * 9, (phone() ? span(S, T.studio.t - vh * .2, T.studio.t + vh * .7) * 9 : 0) + out * 17, Z.strip); } }

      /* blocks */
      const ap = pct("ai"), aiNear = S > T.ai.t - vh && S < T.services.t; wall.mesh.visible = aiNear;
      if (aiNear) {
        const u = wall.u, enter = span(S, T.ai.t - vh * .75, T.ai.t + (T.ai.e - T.ai.t) * .07), leave = span(S, lerp(T.ai.t, T.ai.e, .93), T.ai.e + vh * .5);
        u.uScatter.value = Math.max(1 - ease(enter), ease(leave)); u.uTime.value = t; u.fogC.value.copy(bg);
        const cut = [.24, .49, .74], w = .085; let n = 0, mx = 0;
        cut.forEach((c, j) => { if (ap > c - w / 2) { n = j; mx = span(ap, c - w / 2, c + w / 2); } });
        u.tA.value = wall.textures[n]; u.tB.value = wall.textures[n + 1]; u.uMix.value = mx;
        const gr = span(ap, .56, .69); u.gA.value = n === 2 ? gr : 1; u.gB.value = n === 1 ? gr : 1; if (n === 2 && gr >= 1) u.gA.value = 1;
        u.uSplit.value = ease(span(ap, .8, .86)); const settle = n === 0 && mx === 0 ? span(ap, .02, .1) : 1;
        u.uCrisp.value = settle * (1 - Math.sin(mx * Math.PI)); u.uDepth.value = .55;
        u.uPtr.value.set((look.x - view.sx * 2) * 5.6, look.y * 3.4);
        wall.mesh.rotation.y = -.3 + look.x * .1 + ap * .16; wall.mesh.rotation.x = -look.y * .05;
        const on = clamp(Math.floor(ap < cut[0] ? 0 : ap < cut[1] ? 1 : ap < cut[2] ? 2 : 3), 0, 3); if (on !== aiOn) { aiOn = on; steps.forEach((s, j) => s.classList.toggle("on", j === on)); }
        pinIn(sec.ai, ap);
      }

      /* services */
      const sp = pct("services"), svNear = S > T.services.t - vh && S < T.work.t; ring.visible = pool.visible = svNear;
      if (svNear) {
        const f = clamp(sp * props.length - .5, 0, props.length - 1), n = Math.round(f), snap = n + Math.sign(f - n) * Math.pow(Math.abs(f - n) * 2, 3) / 2;
        turn = damp(turn, snap, 9, dt); ring.rotation.y = -turn / props.length * Math.PI * 2;
        props.forEach((p, j) => { const d = Math.abs(j - turn), near = 1 - clamp(d); p.holder.scale.setScalar(.62 + ease(near) * .38); p.holder.rotation.y = -ring.rotation.y + look.x * .45 * near + (j - turn) * 1.5 + Math.sin(t * .4) * .18; const gone = clamp((turn - j) * 1.5); p.holder.position.y = -ease(gone) * 6; p.holder.visible = d < 2.2 && gone < 1; if (d < 1.2) p.tick(t); });
        ring.rotation.x = .07; if (n !== svcOn) { svcOn = n; rows.forEach((r, j) => r.classList.toggle("on", j === n)); }
        pinIn(sec.services, sp);
      }
      beam.visible = S > T.work.t - vh * 1.2 && S < T.work.t + T.work.h; if (beam.visible) { cone.material.uniforms.t.value = t; bulb.material.opacity = .75 + Math.sin(t * 17) * .04; beam.rotation.y = -.32 + look.x * .08; }
      clapHold.visible = S > T.finale.t - vh * 1.4; if (clapHold.visible) { clap.update(span(S, T.finale.t - vh * .6, T.finale.e), look, t); pinIn(sec.finale, pct("finale")); }
    } };
  }
}

if (canvas && html.classList.contains("w3d")) { try { start(); } catch (e) { console.warn("3D unavailable, showing the flat page", e); html.classList.remove("w3d"); } }
