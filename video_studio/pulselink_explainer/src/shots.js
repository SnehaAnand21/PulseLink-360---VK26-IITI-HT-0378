import * as THREE from 'three';
import { makeHuman } from './human.js';
import { glowSprite, sparks, rippleOverlay } from './props.js';
import { materials } from './materials.js';
import { lerp, smooth, easeInOut, range, V, cam, place, shake } from './anim.js';

export const DURATION = 63.51;

// Exact word-synced captions generated from audio/vo.words.json
export const CAPTIONS = [
  [0.10, 'If an elderly'],
  [0.74, 'patient collapses alone'],
  [2.04, 'at home some'],
  [2.92, 'people think a smartwatch'],
  [4.13, 'or manual SOS'],
  [5.22, 'button is enough'],
  [6.96, 'But during a cardiac'],
  [8.10, 'event or sudden'],
  [8.99, 'fall they cannot'],
  [9.94, 'press a button'],
  [10.98, 'Every minute without'],
  [11.89, 'help cuts survival'],
  [12.91, 'by up to ten'],
  [13.54, 'percent'],
  [31.89, 'Motion gating suppresses'],
  [33.18, 'false readings while'],
  [34.13, 'moving'],
  [34.60, 'On a real'],
  [35.37, 'fall or abnormal'],
  [36.50, 'vitals a thirty-second'],
  [37.95, 'haptic and buzzer'],
  [38.94, 'window lets the patient'],
  [40.16, 'cancel false alarms'],
  [42.35, 'If uncancelled PulseLink'],
  [43.85, '360 alerts the caregiver'],
  [45.48, 'with live GPS'],
  [46.91, 'After sixty seconds'],
  [48.12, 'with no acknowledgement'],
  [49.27, 'it auto-escalates to the'],
  [50.40, 'emergency team with medical'],
  [51.94, 'history ready'],
  [53.85, 'With SMS'],
  [54.42, 'and store-and-forward'],
  [55.37, 'fallback PulseLink'],
  [56.53, '360 turns unnoticed'],
  [58.47, 'emergencies into a thirty-second'],
  [60.17, 'closed-loop response', 61.70],
];

// Dip to black right on the "But" twist (6.86s)
export const FADES = [[6.70, 6.84, 6.96, 7.14]];

const STAND = {
  lSh: [0.05, 0, 0.16], rSh: [0.05, 0, -0.16],
  lEl: [-0.25, 0, 0], rEl: [-0.25, 0, 0],
  lHip: [0, 0, 0.07], rHip: [0, 0, -0.07],
  lAn: [0, 0, -0.07], rAn: [0, 0, 0.07],
};
function idle(t) { return Math.sin(t * 1.6) * 0.012; }

function wristUnit(ledColor = 0x10b981) {
  const g = new THREE.Group();
  const strap = new THREE.Mesh(
    new THREE.TorusGeometry(0.038, 0.008, 12, 32),
    new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.75 })
  );
  strap.rotation.x = Math.PI / 2;
  g.add(strap);

  const caseM = new THREE.Mesh(
    new THREE.BoxGeometry(0.044, 0.015, 0.038),
    new THREE.MeshPhysicalMaterial({ color: 0x1d4ed8, roughness: 0.25, clearcoat: 0.7 })
  );
  caseM.position.set(0, 0.002, 0.039);
  g.add(caseM);

  const sos = new THREE.Mesh(
    new THREE.BoxGeometry(0.01, 0.008, 0.016),
    new THREE.MeshStandardMaterial({ color: 0xef4444, emissive: 0x991b1b })
  );
  sos.position.set(0.025, 0.003, 0.039);
  g.add(sos);

  const ledMat = new THREE.MeshBasicMaterial({ color: ledColor, toneMapped: false });
  const led = new THREE.Mesh(new THREE.BoxGeometry(0.026, 0.005, 0.022), ledMat);
  led.position.set(0, 0.002, 0.048);
  g.add(led);
  g.ledMat = ledMat;
  return g;
}

function makeMonitorTexture(title, statusColor, line1, line2, line3) {
  const c = document.createElement('canvas');
  c.width = 640; c.height = 360;
  const x = c.getContext('2d');
  x.fillStyle = '#0b1220'; x.fillRect(0, 0, 640, 360);
  x.fillStyle = statusColor; x.fillRect(0, 0, 640, 68);
  x.fillStyle = '#ffffff'; x.font = 'bold 28px system-ui';
  x.fillText(title, 26, 44);
  x.fillStyle = '#38bdf8'; x.font = 'bold 34px system-ui';
  x.fillText(line1, 26, 130);
  x.fillStyle = '#e2e8f0'; x.font = '600 24px system-ui';
  x.fillText(line2, 26, 195);
  x.fillStyle = '#94a3b8'; x.font = '500 21px monospace';
  x.fillText(line3, 26, 265);
  x.strokeStyle = statusColor; x.lineWidth = 4; x.strokeRect(8, 8, 624, 344);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

function buildLivingRoom(scene) {
  const wallM = new THREE.MeshStandardMaterial({ color: 0xcbd5e1, roughness: 0.9 });
  const floorM = new THREE.MeshStandardMaterial({ color: 0x64748b, roughness: 0.8 });
  const woodM = new THREE.MeshStandardMaterial({ color: 0x7c5c44, roughness: 0.75 });

  const fl = new THREE.Mesh(new THREE.BoxGeometry(8, 0.04, 8), floorM);
  fl.position.y = -0.02; fl.receiveShadow = true; scene.add(fl);

  const backWall = new THREE.Mesh(new THREE.BoxGeometry(8, 3.2, 0.12), wallM);
  backWall.position.set(0, 1.6, -2.2); backWall.receiveShadow = true; scene.add(backWall);

  const sideWall = new THREE.Mesh(new THREE.BoxGeometry(0.12, 3.2, 8), wallM);
  sideWall.position.set(-2.6, 1.6, 0); sideWall.receiveShadow = true; scene.add(sideWall);

  const sofa = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.45, 0.75), new THREE.MeshStandardMaterial({ color: 0x334155, roughness: 0.85 }));
  sofa.position.set(-1.3, 0.225, -1.5); sofa.castShadow = sofa.receiveShadow = true; scene.add(sofa);
  const tbl = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.55, 0.6), woodM);
  tbl.position.set(1.2, 0.275, -1.4); tbl.castShadow = tbl.receiveShadow = true; scene.add(tbl);
}

// ============ SHOT 1 (0 -> 6.86s): Elderly patient alone at home wearing PulseLink 360 ============
function shot1({ makeStage }) {
  const scene = makeStage({ shadowSize: 4.5, sunDir: [3, 7, 5], sun: 2.1 });
  buildLivingRoom(scene);
  const man = makeHuman('civilian');
  man.root.position.set(-0.25, 0, -0.2);
  scene.add(man.root);

  const band = wristUnit(0x10b981);
  man.j.lWr.add(band);
  band.position.set(0, -0.03, 0);
  const glow = glowSprite(0x10b981, 0.22);
  band.add(glow); glow.position.set(0, 0.02, 0.04);

  const c = cam(38);
  return {
    scene, camera: c,
    update(t) {
      const sway = Math.sin(t * 0.9) * 0.08;
      man.setPose({
        ...STAND,
        chest: [idle(t) + sway * 0.3, 0.1, 0],
        lSh: [0.35, 0, 0.25],
        lEl: [-0.85, 0, 0],
        neck: [0.05, -0.1, 0],
      });
      man.setMouth(smooth(range(t, 4.2, 6.2)) * 0.35);
      const hr = Math.round(lerp(76, 134, smooth(range(t, 3.2, 6.7))));
      const spo2 = Math.round(lerp(98, 91, smooth(range(t, 4.5, 6.7))));
      band.ledMat.color.setHex(hr > 120 ? 0xf59e0b : 0x10b981);
      glow.material.color.setHex(hr > 120 ? 0xf59e0b : 0x10b981);
      glow.material.opacity = 0.35 + 0.25 * Math.sin(t * 7);

      const k = easeInOut(range(t, 0, 6.86));
      const s = shake(t, 0.35);
      place(
        c,
        [lerp(1.25, 0.55, k) + s[0], lerp(1.55, 1.32, k) + s[1], lerp(2.7, 1.75, k)],
        [lerp(-0.1, -0.1, k), lerp(1.15, 1.18, k), -0.2]
      );
      return {
        dof: { focus: c.position.distanceTo(V(-0.2, 1.2, -0.2)), aperture: 0.0025, maxblur: 0.007 },
        bloom: 0.38,
        hud: {
          hr: `${hr} bpm`,
          spo2: `${spo2}% • 36.7°`,
          acc: '1.0g • 94',
          gps: '13.03°N, 80.18°E',
          link: 'BLE + LTE',
          status: hr > 120 ? 'ABNORMAL HR DETECTED' : 'MONITORING • NORMAL',
          level: hr > 120 ? 'warn' : '',
        },
      };
    },
  };
}

// ============ SHOT 2 (6.86 -> 14.92s): Slow-motion fall + red force-ripple ============
function shot2({ makeStage }) {
  const scene = makeStage({ shadowSize: 4.5, sunDir: [2, 6, 4], sun: 2.0 });
  buildLivingRoom(scene);
  const man = makeHuman('civilian');
  scene.add(man.root);

  const band = wristUnit(0xef4444);
  man.j.lWr.add(band);
  band.position.set(0, -0.03, 0);

  const disc = new THREE.Mesh(
    new THREE.CircleGeometry(2.2, 48),
    new THREE.MeshBasicMaterial({ transparent: true, opacity: 0.0, depthWrite: false })
  );
  disc.rotation.x = -Math.PI / 2;
  disc.position.set(-0.2, 0.015, 0.35);
  scene.add(disc);
  const rip = rippleOverlay(disc);
  rip.material.uniforms.uCenter.value.set(0, 0, 0);
  rip.material.uniforms.uRings.value = 26.0;
  rip.material.uniforms.uSpot.value = 0.25;

  const sp = sparks(80, { speed: 1.4, spread: 1.8, gravity: -3.2, life: 1.4, size: 0.025, color: [1, 0.25, 0.15], dir: V(0, 1, 0) });
  sp.position.set(-0.2, 0.15, 0.35);
  scene.add(sp);

  const c = cam(42);
  const FALL_T = 2.1;
  return {
    scene, camera: c,
    update(t) {
      const f = smooth(range(t, 0.15, FALL_T));
      man.root.position.set(-0.2, lerp(0, 0.16, f), lerp(-0.3, 0.05, f));
      man.root.rotation.x = lerp(0, Math.PI / 2 - 0.08, f);
      man.setPose({
        ...STAND,
        lSh: [lerp(0.35, -0.5, f), 0, 0.45],
        rSh: [lerp(0.1, -0.35, f), 0, -0.4],
        lEl: [-0.45, 0, 0],
        rEl: [-0.35, 0, 0],
        neck: [lerp(0.05, 0.2, f), 0, 0],
      });
      man.setMouth(0.75 * smooth(range(t, 0.4, 2.0)));

      const it = t - FALL_T;
      sp.update(it);
      if (it > 0) {
        rip.material.uniforms.uRadius.value = Math.min(2.1, it * 0.95);
        rip.material.uniforms.uAmp.value = Math.max(0, 1.0 - it * 0.18);
        rip.material.uniforms.uTime.value = it;
      } else {
        rip.material.uniforms.uAmp.value = 0;
      }

      const impShake = it > 0 && it < 0.7 ? (1 - it / 0.7) * 2.5 : 0.25;
      const s = shake(t, impShake);
      const k = easeInOut(range(t, 0, 7.5));
      place(
        c,
        [lerp(1.45, 1.95, k) + s[0], lerp(1.35, 1.15, k) + s[1], lerp(2.45, 2.55, k)],
        [-0.2, lerp(0.85, 0.25, k), lerp(0.0, 0.45, k)]
      );
      return {
        dof: { focus: c.position.distanceTo(V(-0.2, 0.25, 0.45)), aperture: 0.0025, maxblur: 0.007 },
        bloom: 0.55,
        hud: {
          hr: '146 bpm',
          spo2: '87% • 36.8°',
          acc: it > 0 ? '3.2g • STILL' : '2.8g • IMPACT',
          gps: '13.03°N, 80.18°E',
          link: 'ALERT DETECTED',
          status: 'FALL + STILLNESS CONFIRMED',
          level: 'danger',
        },
      };
    },
  };
}

// ============ SHOT 3 (14.92 -> 31.79s): Placeholder slot (composited with /breakdown MP4) ============
function shotBreakdownStub({ makeStage }) {
  const scene = makeStage({});
  const c = cam(38); place(c, [0, 1, 3], [0, 1, 0]);
  return { scene, camera: c, update() { return {}; } };
}

// ============ SHOT 4 (31.79 -> 42.25s): Wrist close-up — motion gate + 30s cancel window ============
function shot4({ makeStage }) {
  const scene = makeStage({ shadowSize: 2.0, sunDir: [-2, 5, 4], sun: 2.2 });
  const M = materials();
  const arm = new THREE.Group();
  const forearm = new THREE.Mesh(new THREE.CapsuleGeometry(0.048, 0.48, 12, 24), M.skin);
  forearm.rotation.z = Math.PI / 2;
  forearm.castShadow = true;
  arm.add(forearm);

  // Orient watch face cleanly upward (+Y) on the wrist
  const band = wristUnit(0x10b981);
  band.scale.setScalar(1.38);
  band.rotation.set(-Math.PI / 2, 0, Math.PI / 2);
  band.position.set(0.08, 0, 0);
  arm.add(band);

  const ringGeo = new THREE.RingGeometry(0.06, 0.08, 48);
  const ringMat = new THREE.MeshBasicMaterial({ color: 0xf59e0b, side: THREE.DoubleSide, transparent: true, opacity: 0 });
  const ring = new THREE.Mesh(ringGeo, ringMat);
  ring.rotation.x = -Math.PI / 2;
  ring.position.set(0.08, 0.068, 0);
  arm.add(ring);

  scene.add(arm);
  arm.position.set(0, 0.56, 0);

  const c = cam(32);
  return {
    scene, camera: c,
    update(t) {
      const moving = t < 3.5;
      if (moving) {
        arm.rotation.z = Math.sin(t * 7.5) * 0.24;
        arm.position.y = 0.56 + Math.sin(t * 5.0) * 0.06;
        band.ledMat.color.setHex(0x38bdf8);
        ringMat.opacity = 0;
      } else {
        arm.rotation.z = lerp(arm.rotation.z, 0, 0.25);
        arm.position.y = 0.56;
        band.ledMat.color.setHex(0xf59e0b);
        const ph = ((t - 3.5) * 1.4) % 1;
        ring.scale.setScalar(1 + ph * 4.2);
        ringMat.opacity = (1 - ph) * 0.9;
      }

      const secLeft = moving ? 30 : Math.max(0, Math.round(30 - (t - 3.5) * 4.3));
      const s = shake(t, 0.25);
      place(c, [0.18 + s[0], 0.94 + s[1], 0.48], [0.08, 0.56, 0]);
      return {
        dof: { focus: 0.62, aperture: 0.01, maxblur: 0.012 },
        bloom: 0.52,
        hud: moving
          ? { hr: '88 bpm', spo2: '89% (GATED)', acc: '1.85g • SQI 35', gps: '13.03°N, 80.18°E', link: 'MOTION GATE', status: 'MOTION ARTIFACT SUPPRESSED', level: 'warn' }
          : { hr: '138 bpm', spo2: '88% • 36.8°', acc: '1.00g • SQI 92', gps: '13.03°N, 80.18°E', link: 'HAPTIC + BUZZER', status: `30s CANCEL WINDOW (${secLeft}s)`, level: 'warn' },
      };
    },
  };
}

// ============ SHOT 5 (42.25 -> 53.50s): LTE + GPS waves -> Caregiver 60s -> ER Team ============
function shot5({ makeStage }) {
  const scene = makeStage({ shadowSize: 4.5, sunDir: [3, 6, 5], sun: 2.1 });
  const desk = new THREE.Mesh(
    new THREE.BoxGeometry(1.5, 0.72, 0.7),
    new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.6 })
  );
  desk.position.set(0.25, 0.36, -0.35);
  desk.castShadow = desk.receiveShadow = true;
  scene.add(desk);

  const monitor = new THREE.Mesh(
    new THREE.BoxGeometry(1.05, 0.62, 0.05),
    new THREE.MeshStandardMaterial({ color: 0x0f172a, roughness: 0.3 })
  );
  monitor.position.set(0.25, 1.06, -0.38);
  monitor.castShadow = true;
  scene.add(monitor);

  const texCare = makeMonitorTexture(
    'CAREGIVER ALERTED (60s ACK)', '#d97706',
    'HR 144 bpm • SpO2 87%', 'Trigger: FALL + STILLNESS', 'GPS: 13.0319 N, 80.1812 E'
  );
  const texEr = makeMonitorTexture(
    'ER TEAM DISPATCHED (NO ACK)', '#dc2626',
    'ESCALATED • PAT-VK26-0378', 'Cardiac History + Contacts Sent', 'GPS: 13.0319 N, 80.1812 E'
  );
  const screenMat = new THREE.MeshBasicMaterial({ map: texCare, toneMapped: false });
  const screen = new THREE.Mesh(new THREE.PlaneGeometry(0.96, 0.52), screenMat);
  screen.position.set(0.25, 1.06, -0.35);
  scene.add(screen);

  const doc = makeHuman('civilian');
  doc.root.position.set(-0.78, 0, 0.15);
  doc.root.rotation.y = 0.65;
  scene.add(doc.root);

  const waves = [];
  for (let i = 0; i < 3; i++) {
    const w = new THREE.Mesh(
      new THREE.TorusGeometry(0.25, 0.014, 12, 48),
      new THREE.MeshBasicMaterial({ color: 0x38bdf8, transparent: true, opacity: 0, toneMapped: false })
    );
    w.rotation.x = Math.PI / 2;
    w.position.set(0.25, 1.42, -0.35);
    scene.add(w);
    waves.push(w);
  }

  const c = cam(40);
  return {
    scene, camera: c,
    update(t) {
      const escalated = t > 4.6;
      screenMat.map = escalated ? texEr : texCare;
      screenMat.needsUpdate = true;
      doc.setPose({
        ...STAND,
        chest: [idle(t), 0, 0],
        rSh: [-0.7, 0, -0.1],
        rEl: [-0.8, 0, 0],
        neck: [0.05, 0.2, 0],
      });
      waves.forEach((w, i) => {
        const ph = ((t * 0.9 + i * 0.33) % 1);
        w.scale.setScalar(0.5 + ph * 3.2);
        w.position.y = 1.42 + ph * 0.45;
        w.material.color.setHex(escalated ? 0xef4444 : 0x38bdf8);
        w.material.opacity = (1 - ph) * 0.85;
      });

      const k = easeInOut(range(t, 0, 11.2));
      const s = shake(t, 0.2);
      place(c, [lerp(-0.75, 0.35, k) + s[0], lerp(1.52, 1.38, k) + s[1], lerp(2.75, 2.25, k)], [-0.15, 0.95, -0.15]);
      return {
        dof: { focus: 2.3, aperture: 0.002, maxblur: 0.006 },
        bloom: 0.45,
        hud: {
          hr: '144 bpm',
          spo2: '87% • 36.8°',
          acc: 'FALL + STILL',
          gps: '13.0319, 80.1812',
          link: 'LTE CAT-1 + GNSS',
          status: escalated ? '60s NO ACK → ER DISPATCHED' : 'CAREGIVER ALERTED (60s)',
          level: escalated ? 'danger' : 'warn',
        },
      };
    },
  };
}

// ============ SHOT 6 (53.50 -> 63.51s): Responder arrival + Payoff End Card ============
function shot6({ makeStage }) {
  const scene = makeStage({ shadowSize: 4.5, sunDir: [3, 6, 4], sun: 2.1 });
  buildLivingRoom(scene);
  const patient = makeHuman('civilian');
  patient.root.position.set(-0.45, 0.16, 0.35);
  patient.root.rotation.x = Math.PI / 2 - 0.08;
  scene.add(patient.root);

  const responder = makeHuman('civilian');
  responder.root.position.set(-0.95, 0, -0.95);
  responder.root.rotation.y = 0.45;
  scene.add(responder.root);

  const band = wristUnit(0x10b981);
  patient.j.lWr.add(band);
  band.position.set(0, -0.03, 0);

  const c = cam(42);
  return {
    scene, camera: c,
    update(t) {
      const k = easeInOut(range(t, 0, 5.2));
      responder.root.position.set(lerp(-1.15, -0.65, k), 0, lerp(-1.15, -0.25, k));
      responder.setPose({
        ...STAND,
        chest: [0.35 * k, 0, 0],
        lSh: [-0.5 * k, 0, 0.2],
        rSh: [-0.5 * k, 0, -0.2],
      });
      patient.setPose({ ...STAND, lSh: [-0.4, 0, 0.35], rSh: [-0.3, 0, -0.35] });

      const endAlpha = smooth(range(t, 5.6, 6.4));
      const s = shake(t, 0.2);
      place(c, [0.95 + s[0], lerp(1.55, 1.32, k) + s[1], 2.75], [-0.45, 0.65, 0.1]);
      return {
        dof: { focus: 2.4, aperture: 0.002, maxblur: 0.006 },
        bloom: 0.35,
        endcard: endAlpha,
        hud: {
          hr: '126 bpm',
          spo2: '91% • 36.8°',
          acc: 'RESPONDER ARRIVED',
          gps: '13.0319, 80.1812',
          link: 'SMS + QUEUE OK',
          status: 'ACKNOWLEDGED • LOOP CLOSED',
          level: '',
        },
      };
    },
  };
}

export const SHOTS = [
  { start: 0.00,  end: 6.86,  build: shot1 },
  { start: 6.86,  end: 14.92, build: shot2 },
  { start: 14.92, end: 31.79, build: shotBreakdownStub },
  { start: 31.79, end: 42.25, build: shot4 },
  { start: 42.25, end: 53.50, build: shot5 },
  { start: 53.50, end: 63.51, build: shot6 },
];
