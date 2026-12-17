/*
 * JAY'S NETWORK // 3D uplink globe
 * Source for core/static/core/js/globe.min.js. Rebuild with: cd frontend && npm run build
 */
import {
  AdditiveBlending, BackSide, BufferAttribute, BufferGeometry, Color, Group, Line,
  Mesh, MeshBasicMaterial, PerspectiveCamera, Points, QuadraticBezierCurve3,
  RingGeometry, Scene, ShaderMaterial, SphereGeometry, Vector3, WebGLRenderer,
} from 'three';

const HOME = { lat: -25.86, lon: 28.19 }; // Centurion, ZA

// Endpoints for ambient traffic: the home lab talks to these regions.
const NODES = [
  [51.5, -0.1], [40.7, -74.0], [37.8, -122.4], [50.1, 8.7], [52.4, 4.9], [1.35, 103.8],
  [35.7, 139.7], [-33.9, 151.2], [-23.5, -46.6], [25.2, 55.3], [19.1, 72.9], [-33.9, 18.4],
  [6.5, 3.4], [-1.3, 36.8], [48.9, 2.35], [59.3, 18.1], [43.7, -79.4], [30.0, 31.2],
];

// Approximate country centroids for the live threat feed (ISO 3166 alpha-2).
const COUNTRIES = {
  US: [39.8, -98.6], CN: [35.9, 104.2], RU: [61.5, 105.3], DE: [51.2, 10.4], NL: [52.1, 5.3],
  GB: [55.4, -3.4], FR: [46.2, 2.2], IN: [20.6, 79.0], BR: [-14.2, -51.9], SG: [1.35, 103.8],
  HK: [22.3, 114.2], JP: [36.2, 138.3], KR: [35.9, 127.8], VN: [14.1, 108.3], ID: [-0.8, 113.9],
  UA: [48.4, 31.2], RO: [45.9, 25.0], PL: [51.9, 19.1], IR: [32.4, 53.7], TR: [39.0, 35.2],
  CA: [56.1, -106.3], AU: [-25.3, 133.8], ZA: [-30.6, 22.9], NG: [9.1, 8.7], KE: [-0.02, 37.9],
  EG: [26.8, 30.8], MX: [23.6, -102.6], AR: [-38.4, -63.6], SE: [60.1, 18.6], FI: [61.9, 25.7],
  IT: [41.9, 12.6], ES: [40.5, -3.7], BG: [42.7, 25.5], LT: [55.2, 23.9], TW: [23.7, 121.0],
  TH: [15.9, 100.99], PK: [30.4, 69.3], BD: [23.7, 90.4], SC: [-4.7, 55.5], PA: [8.5, -80.8],
  CH: [46.8, 8.2], IE: [53.4, -8.2], BE: [50.5, 4.5], CZ: [49.8, 15.5], MY: [4.2, 101.97],
  PH: [12.9, 121.8], AE: [23.4, 53.8], SA: [23.9, 45.1], IL: [31.0, 34.9], CL: [-35.7, -71.5],
  CO: [4.6, -74.3], BY: [53.7, 27.95], KZ: [48.0, 66.9], MD: [47.4, 28.4], LV: [56.9, 24.6],
};

const R = 1;
const CYAN = new Color('#00f2ff');
const PURPLE = new Color('#7000ff');
const RED = new Color('#ff2d55');

function toVec(lat, lon, r = R) {
  const phi = (90 - lat) * Math.PI / 180;
  const theta = (lon + 180) * Math.PI / 180;
  return new Vector3(-r * Math.sin(phi) * Math.cos(theta), r * Math.cos(phi), r * Math.sin(phi) * Math.sin(theta));
}

const dotMaterial = () => new ShaderMaterial({
  transparent: true,
  depthWrite: false,
  uniforms: { uColor: { value: CYAN }, uSize: { value: 3.0 }, uPixelRatio: { value: 1 } },
  vertexShader: /* glsl */`
    uniform float uSize; uniform float uPixelRatio;
    varying float vFacing;
    void main() {
      vec4 mv = modelViewMatrix * vec4(position, 1.0);
      vec3 n = normalize(normalMatrix * normalize(position));
      vFacing = dot(n, normalize(-mv.xyz));
      gl_PointSize = uSize * uPixelRatio * (0.55 + 0.45 * max(vFacing, 0.0));
      gl_Position = projectionMatrix * mv;
    }`,
  fragmentShader: /* glsl */`
    uniform vec3 uColor; varying float vFacing;
    void main() {
      float d = length(gl_PointCoord - 0.5);
      if (d > 0.5) discard;
      float a = smoothstep(0.5, 0.15, d) * smoothstep(-0.15, 0.45, vFacing);
      gl_FragColor = vec4(uColor, a * 0.9);
    }`,
});

const atmosphereMaterial = () => new ShaderMaterial({
  side: BackSide,
  transparent: true,
  blending: AdditiveBlending,
  depthWrite: false,
  uniforms: { uColor: { value: CYAN } },
  vertexShader: /* glsl */`
    varying vec3 vNormal; varying vec3 vView;
    void main() {
      vec4 mv = modelViewMatrix * vec4(position, 1.0);
      vNormal = normalize(normalMatrix * normal);
      vView = normalize(-mv.xyz);
      gl_Position = projectionMatrix * mv;
    }`,
  fragmentShader: /* glsl */`
    uniform vec3 uColor; varying vec3 vNormal; varying vec3 vView;
    void main() {
      float rim = pow(1.0 - abs(dot(vNormal, vView)), 4.0);
      gl_FragColor = vec4(uColor, rim * 0.9);
    }`,
});

const arcMaterial = (color) => new ShaderMaterial({
  transparent: true,
  depthWrite: false,
  blending: AdditiveBlending,
  uniforms: { uHead: { value: 0 }, uColor: { value: color }, uTrail: { value: 0.35 } },
  vertexShader: /* glsl */`
    attribute float aT; varying float vT;
    void main() { vT = aT; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
  fragmentShader: /* glsl */`
    uniform float uHead; uniform float uTrail; uniform vec3 uColor; varying float vT;
    void main() {
      float behind = uHead - vT;
      if (behind < 0.0 || behind > uTrail) discard;
      float a = 1.0 - behind / uTrail;
      gl_FragColor = vec4(uColor + a * 0.4, a * a);
    }`,
});

export function createGlobe(container, { landUrl, reducedMotion = false } = {}) {
  const renderer = new WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' });
  const pixelRatio = Math.min(window.devicePixelRatio || 1, 2);
  renderer.setPixelRatio(pixelRatio);
  renderer.setClearColor(0x000000, 0);
  container.appendChild(renderer.domElement);

  const scene = new Scene();
  const camera = new PerspectiveCamera(35, 1, 0.1, 100);
  camera.position.set(0, 0, 4.2);

  const tilt = new Group();
  tilt.rotation.x = 0.35;
  tilt.rotation.z = -0.12;
  scene.add(tilt);
  const globe = new Group();
  tilt.add(globe);

  // Occluding core so the far side's dots fade out behind it.
  globe.add(new Mesh(new SphereGeometry(R * 0.985, 64, 64), new MeshBasicMaterial({ color: 0x03070a })));
  const atmo = new Mesh(new SphereGeometry(R * 1.09, 64, 64), atmosphereMaterial());
  tilt.add(atmo);

  const dots = dotMaterial();
  dots.uniforms.uPixelRatio.value = pixelRatio;
  fetch(landUrl).then((r) => r.json()).then((flat) => {
    const pos = new Float32Array(flat.length * 1.5);
    for (let i = 0, j = 0; i < flat.length; i += 2, j += 3) {
      const v = toVec(flat[i], flat[i + 1], R * 1.002);
      pos[j] = v.x; pos[j + 1] = v.y; pos[j + 2] = v.z;
    }
    const geo = new BufferGeometry();
    geo.setAttribute('position', new BufferAttribute(pos, 3));
    globe.add(new Points(geo, dots));
  }).catch(() => { /* globe still renders without land */ });

  // Home beacon
  const homePos = toVec(HOME.lat, HOME.lon, R * 1.01);
  const beacon = new Mesh(new SphereGeometry(0.018, 16, 16), new MeshBasicMaterial({ color: CYAN }));
  beacon.position.copy(homePos);
  globe.add(beacon);

  const rings = [];
  function addRing(at, color, life = 1.6) {
    const m = new Mesh(new RingGeometry(0.02, 0.03, 40),
      new MeshBasicMaterial({ color, transparent: true, depthWrite: false, side: 2 }));
    m.position.copy(at);
    m.lookAt(at.clone().multiplyScalar(2));
    globe.add(m);
    rings.push({ m, age: 0, life });
  }

  const arcs = [];
  function addArc(fromLatLon, toLatLon, color, speed = 0.55) {
    const a = toVec(...fromLatLon, R * 1.005);
    const b = toVec(...toLatLon, R * 1.005);
    const dist = a.distanceTo(b);
    const mid = a.clone().add(b).multiplyScalar(0.5).normalize().multiplyScalar(R + dist * 0.38);
    const curve = new QuadraticBezierCurve3(a, mid, b);
    const N = 64;
    const geo = new BufferGeometry().setFromPoints(curve.getPoints(N));
    const t = new Float32Array(N + 1);
    for (let i = 0; i <= N; i++) t[i] = i / N;
    geo.setAttribute('aT', new BufferAttribute(t, 1));
    const line = new Line(geo, arcMaterial(color));
    globe.add(line);
    arcs.push({ line, head: 0, speed: speed * (1.2 / Math.max(dist, 0.4)), end: b, color, landed: false });
  }

  function ambientPing() {
    const node = NODES[Math.floor(Math.random() * NODES.length)];
    const outbound = Math.random() > 0.5;
    const home = [HOME.lat, HOME.lon];
    addArc(outbound ? home : node, outbound ? node : home, Math.random() > 0.4 ? CYAN : PURPLE);
  }

  // Interaction: drag to spin, eases back to auto-rotate.
  let dragging = false; let lastX = 0; let lastY = 0; let velX = 0; let velY = 0;
  const el = renderer.domElement;
  el.style.touchAction = 'pan-y';
  el.addEventListener('pointerdown', (e) => { dragging = true; lastX = e.clientX; lastY = e.clientY; el.setPointerCapture(e.pointerId); });
  el.addEventListener('pointermove', (e) => {
    if (!dragging) return;
    velX = (e.clientX - lastX) * 0.005; velY = (e.clientY - lastY) * 0.003;
    lastX = e.clientX; lastY = e.clientY;
  });
  const stopDrag = () => { dragging = false; };
  el.addEventListener('pointerup', stopDrag);
  el.addEventListener('pointercancel', stopDrag);

  // Start facing Africa.
  globe.rotation.y = -1.2;
  let scrollSpin = 0;

  function resize() {
    const w = container.clientWidth; const h = container.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
  }
  new ResizeObserver(resize).observe(container);
  resize();

  let visible = true; let raf = 0; let last = performance.now(); let pingClock = 0; let beat = 0;
  function frame(now) {
    raf = requestAnimationFrame(frame);
    const dt = Math.min((now - last) / 1000, 0.05); last = now;

    globe.rotation.y += (reducedMotion ? 0.02 : 0.06) * dt + velX;
    tilt.rotation.x = Math.max(-0.2, Math.min(0.9, tilt.rotation.x + velY));
    velX *= dragging ? 0.5 : 0.92; velY *= dragging ? 0.5 : 0.9;
    tilt.rotation.y += (scrollSpin - tilt.rotation.y) * 0.08;

    if (!reducedMotion) {
      pingClock += dt;
      if (pingClock > 0.7) { pingClock = 0; ambientPing(); }
    }
    beat += dt;
    if (beat > 2.2) { beat = 0; addRing(homePos, CYAN, 2.2); }

    for (let i = arcs.length - 1; i >= 0; i--) {
      const a = arcs[i];
      a.head += a.speed * dt;
      a.line.material.uniforms.uHead.value = a.head;
      if (!a.landed && a.head >= 1) { a.landed = true; addRing(a.end, a.color); }
      if (a.head > 1.4) {
        globe.remove(a.line); a.line.geometry.dispose(); a.line.material.dispose(); arcs.splice(i, 1);
      }
    }
    for (let i = rings.length - 1; i >= 0; i--) {
      const r = rings[i];
      r.age += dt;
      const k = r.age / r.life;
      r.m.scale.setScalar(1 + k * 5);
      r.m.material.opacity = 1 - k;
      if (k >= 1) { globe.remove(r.m); r.m.geometry.dispose(); r.m.material.dispose(); rings.splice(i, 1); }
    }
    renderer.render(scene, camera);
  }
  const start = () => { if (!raf && visible && !document.hidden) { last = performance.now(); raf = requestAnimationFrame(frame); } };
  const stop = () => { cancelAnimationFrame(raf); raf = 0; };

  new IntersectionObserver(([entry]) => { visible = entry.isIntersecting; visible ? start() : stop(); }).observe(container);
  document.addEventListener('visibilitychange', () => (document.hidden ? stop() : start()));
  start();

  return {
    /** Red arc from an attacker's country into the home lab. */
    threat(countryCode) {
      const c = COUNTRIES[(countryCode || '').toUpperCase()];
      const from = c || [Math.random() * 120 - 50, Math.random() * 360 - 180];
      addArc(from, [HOME.lat, HOME.lon], RED, 0.45);
    },
    /** 0..1 page scroll progress, turns the globe as you scroll. */
    setScroll(p) { scrollSpin = p * Math.PI * 0.8; },
    /** Render one frame (used when the loop is not running). */
    renderOnce() { renderer.render(scene, camera); },
  };
}

window.JNGlobe = { createGlobe };
window.dispatchEvent(new Event('jn:globe-ready'));
