// "AI builds the world": thousands of blocks that assemble into real frames from the portfolio.
import * as THREE from "three";

export function buildBlocks(textures, gx, gy, W = 9.6, H = 5.4) {
  const n = gx * gy, base = new THREE.BoxGeometry(1, 1, 1), geo = new THREE.InstancedBufferGeometry();
  geo.index = base.index; for (const k of ["position", "normal", "uv"]) geo.setAttribute(k, base.attributes[k]);
  geo.instanceCount = n;
  const cell = new Float32Array(n * 2), rnd = new Float32Array(n * 4);
  for (let i = 0; i < n; i++) { cell[i * 2] = i % gx; cell[i * 2 + 1] = Math.floor(i / gx); for (let j = 0; j < 4; j++) rnd[i * 4 + j] = Math.random(); }
  geo.setAttribute("cell", new THREE.InstancedBufferAttribute(cell, 2)); geo.setAttribute("rnd", new THREE.InstancedBufferAttribute(rnd, 4));
  const u = {
    tA: { value: textures[0] }, tB: { value: textures[1] }, uMix: { value: 0 }, uScatter: { value: 1 }, uDepth: { value: .9 }, uTime: { value: 0 },
    uCrisp: { value: 0 }, gA: { value: 1 }, gB: { value: 1 }, uSplit: { value: 0 }, uGrid: { value: new THREE.Vector2(gx, gy) }, uSize: { value: new THREE.Vector2(W, H) },
    uPtr: { value: new THREE.Vector2(9, 9) }, fogC: { value: new THREE.Color(0x080808) }
  };
  const mat = new THREE.ShaderMaterial({
    uniforms: u,
    vertexShader: `
      attribute vec2 cell; attribute vec4 rnd; uniform sampler2D tA, tB; uniform float uMix, uScatter, uDepth, uTime, uSplit; uniform vec2 uGrid, uSize, uPtr;
      varying vec3 vN; varying vec2 vC, vF; varying float vW, vZ, vS;
      mat3 rot(vec3 a, float t){ float s=sin(t), c=cos(t), o=1.-c; return mat3(o*a.x*a.x+c,o*a.x*a.y-a.z*s,o*a.z*a.x+a.y*s, o*a.x*a.y+a.z*s,o*a.y*a.y+c,o*a.y*a.z-a.x*s, o*a.z*a.x-a.y*s,o*a.y*a.z+a.x*s,o*a.z*a.z+c); }
      void main(){
        vC = (cell + .5) / uGrid; vF = (cell + uv) / uGrid;
        float w = clamp(uMix * 1.7 - (vC.x * .5 + rnd.x * .2), 0., 1.); w = w * w * (3. - 2. * w); vW = w;
        vec3 col = mix(textureLod(tA, vC, 3.).rgb, textureLod(tB, vC, 3.).rgb, w);
        float lum = sqrt(dot(col, vec3(.3,.59,.11)));
        float s = clamp(uScatter * 1.5 - rnd.w * .5, 0., 1.); s = s * s * (3. - 2. * s); vS = s;
        float raised = mix(1., step(.5, vC.x), uSplit);
        float pop = sin(w * 3.14159);
        vec2 csz = uSize / uGrid;
        vec3 q = position * vec3(csz * mix(.985, .7, max(s, pop * .5)), max(csz.x, .02) + lum * uDepth * raised * (1. - s));
        mat3 R = rot(normalize(rnd.xyz - .5 + .001), (s * 7. + pop * 1.6) * (rnd.x - .3));
        q = R * q; vN = normalMatrix * (R * normal);
        vec3 c = vec3((vC - .5) * uSize, lum * uDepth * .5 * raised);
        float near = smoothstep(1.7, 0., distance(c.xy, uPtr));
        c.z += near * .55 * (1. - s) + pop * (1.2 + rnd.y * 2.6);
        c.z += sin(uTime * .8 + vC.x * 9. + vC.y * 5.) * .035 * (1. - s);
        vec3 d = (rnd.xyz - .5) * vec3(24., 15., 26.);
        d.xy += normalize(vC - .5 + .001) * 3.2; d += vec3(sin(uTime * .3 + rnd.x * 20.), cos(uTime * .26 + rnd.y * 20.), 0.) * .4;
        vec4 mv = modelViewMatrix * vec4(c + d * s + q, 1.); vZ = -mv.z; gl_Position = projectionMatrix * mv;
      }`,
    fragmentShader: `
      uniform sampler2D tA, tB; uniform float uCrisp, gA, gB, uSplit; uniform vec3 fogC; varying vec3 vN; varying vec2 vC, vF; varying float vW, vZ, vS;
      vec3 grade(vec3 c, float g, float x){ float k = smoothstep(g - .004, g + .004, x); vec3 raw = vec3(dot(c, vec3(.3,.59,.11))) * .62 + .035; return mix(c, raw, k * step(g, .999)); }
      void main(){
        vec3 n = normalize(vN); float face = step(.8, n.z);
        vec2 at = mix(vC, vF, uCrisp * face * (1. - vS));
        vec3 c = mix(grade(texture2D(tA, at).rgb, gA, at.x), grade(texture2D(tB, at).rgb, gB, at.x), vW);
        float l = .34 + .5 * max(0., n.z) + .42 * max(0., dot(n, normalize(vec3(-.5,.8,.35)))) + .2 * max(0., n.x);
        c *= l * 1.12;
        c += vec3(1.,.29,.21) * pow(1. - abs(n.z), 3.) * .1;
        float line = max(step(abs(vC.x - gB), .006) * step(gB, .995) * step(.004, gB) * vW, uSplit * step(abs(vF.x - .5), .003) * (1. - vS));
        c = mix(c, vec3(1.,.07,.04), line);
        c = mix(c, fogC, smoothstep(22., 40., vZ));
        gl_FragColor = vec4(c, 1.);
        #include <colorspace_fragment>
      }`
  });
  const m = new THREE.Mesh(geo, mat); m.frustumCulled = false;
  return { mesh: m, u, textures };
}
