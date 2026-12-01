  // ---------- Einstellungen
  // Video 48 (Part 2): cam.pov {e,e2,at|atc,fov,push,walk}, fp {k,up}, kph, kick48, rain47, glowK
  const C = (x) => CX + x, K = (x) => KH + x, HQ = (x) => 5100 + x, HP = (x) => 4800 + x;
  const DOOR = [K(-3), 1.8, -5.0], CLO = [K(6.75), 1.45, 1.7];
  const KVc = (ex, p, ry, o) => ["kevin", K(6.72), 3.15, ry === undefined ? 178 : ry, p === "phone" ? "sitHold" : "sit", ex || "scared", Object.assign({ y: -0.45 }, o)];
  const MOMp = (ex, p, o) => ["momF", K(-3), -6.7, 0, p || "idle", ex || "grin", Object.assign({ tilt: 0.12 }, o)];
  const MOMc = (ex, o) => ["momF", K(5.4), 2.2, 90, "reach", ex || "grin", o];
  const EL = [K(4.3), 2.3, 1.6], EH = [HQ(0), 2.3, 0.6];
  const KVh = (ex, p, o) => ["kevin", HQ(0), -3.4, 0, p || "idle", ex || "neutral", o];
  const MRh = (ex, p, o) => ["momR", HQ(-1.1), -2.4, 20, p || "idle", ex || "serious", o];
  const ME_h = (ex, a) => ["me", HQ(0), 0.6, 180, "idle", ex || "wet", { show: [a, 99] }];
  const KF = (ex, p) => ["kevinF", HQ(0.3), 7.2, 180, p || "wave", ex || "smirk"];
  const RUNc = (z0, z1, from, dur, ex, show) => ["me", C(-9.5), z0, 180, "run", ex || "scared", { to: [C(-9.5), z1], from, dur, show: show || [0, 99] }];
  const S = [
    /* L0 */ { m: "porch", cams: [{ p: [K(-6.5), 2.2, -19], p2: [K(-5.5), 2.3, -15.5], t: [K(-2.5), 2.6, -5.5], fov: 50 }, { m2: "clo", pov: { e: CLO, at: [K(6.15), 1.45, 2.3], fov: 62, push: 0.1 } }], cast: [KVc("wide"), MOMc("grin")], rattle47: 0, part: 1, fp: 0 },
    /* L1 */ { m: "clo", cast: [KVc("wide"), MOMc("grin")], rattle47: 0, cam: { pov: { e: CLO, at: [K(6.9), 0.8, 1.9], fov: 81 } }, fp: { k: "lock4", up: [0, 1, 0, 0.4] } },
    /* T7.1 */ { m: "clo", cast: [KVc("smirk"), MOMc("grin")], rattle47: 0, cam: { pov: { e: CLO, atc: "kevin", fov: 74, push: 0.15 } }, fp: { k: "lock4", up: 0 } },
    /* L2 */ { m: "clo", kick48: 0.55, shake: 1, cast: [KVc("shock"), ["momF", K(5.4), 2.2, 90, "reach", "shock", { to: [K(4.6), 0.3], from: 8.85, dur: 0.35 }], ["me", K(6.2), 2.4, 270, "run", "angry", { to: [K(4.7), 2.0], from: 9.4, dur: 0.55, show: [1.15, 99] }]],
      cams: [{ pov: { e: CLO, at: [K(6.1), 1.6, 2.4], fov: 74, push: 0.2 } }, { m2: "khDark", p: [K(3.0), 2.7, 4.5], p2: [K(3.2), 2.65, 4.4], t: [K(5.6), 1.4, 2.2], fov: 58 }], fp: 0 },
    /* L3 */ { m: "khDark", kick48: -1, cast: [KVc("scared")], cam: { pov: { e: EL, atc: "kevin", fov: 84, push: 0.15 } }, fp: { k: "lock4", up: 0 } },
    /* L4 */ { m: "khDark", kick48: -1, cast: [KVc("scared"), ["momF", K(2.6), -0.4, 40, "idle", "grin", { tilt: 0.22 }]], cam: { pov: { e: EL, atc: "momF", fov: 82, push: 0.2 } }, fp: { k: "lock4", up: 0 } },
    /* L5 */ { m: "khDark", kick48: -1, cast: [KVc("smirk"), ["momF", K(2.6), -0.4, 40, "reach", "evil", { tilt: 0.35 }]], cams: [{ pov: { e: EL, atc: "momF", fov: 62, push: 0.35 } }, { pov: { e: EL, atc: "kevin", fov: 64, push: 0.2 } }], glowK: 1, fp: { k: "lock4", up: 0 } },
    /* L6 */ { m: "khDark", door47: [-1.3, -1.3], cast: [], cam: { pov: { e: [K(3.6), 2.3, 0.6], e2: [K(-1.0), 2.3, -2.6], at: DOOR, fov: 86, walk: 1 } }, fp: { k: "lock4", up: 0 } },
    /* L7 */ { m: "porch", door47: [-1.3, -1.3], cast: [["me", K(-3), -5.2, 180, "run", "scared", { to: [K(-3), -11.5], from: 19.55, dur: 1.6 }], ["kevin", K(-3), -4.7, 180, "reach", "scared"]],
      cams: [{ p: [K(-3.4), 2.0, -13.6], p2: [K(-3.4), 2.0, -12.9], t: [K(-3), 1.8, -6], fov: 52 }, { p: [K(-3.3), 2.5, -8.8], p2: [K(-3.25), 2.45, -8.4], t: [K(-3), 2.3, -4.7], fov: 38 }], fp: 0 },
    /* L8 */ { m: "porch", cam: { pov: { e: [K(-3), 2.3, -9], e2: [K(-3), 2.3, -18], at: [K(-3), 1.8, -40], fov: 84, walk: 1 } }, fp: { k: "lock4", up: 0 } },
    /* T24.6 */ { m: "porch", door47: [-1.3, -1.3], cast: [["me", K(-3), -14, 180, "run", "scared", { y: -0.6, to: [K(-3), -21.5], from: 24.6, dur: 2.3 }], ["momF", K(-3), -4.8, 180, "idle", "grin", { tilt: 0.2 }], ["kevin", K(-2.0), -6.6, 180, "idle", "smirk"]],
      cam: { p: [K(-4.3), 2.2, -27.5], p2: [K(-4.2), 2.2, -27.0], t: [K(-3), 2.0, -8], fov: 44 }, fp: 0 },
    /* L9 */ { m: "cityN", rain47: 1, cast: [RUNc(8, 1, 28.0, 1.4, "scared", [1.14, 99])], cams: [{ pov: { e: [C(-9.5), 2.3, 14], e2: [C(-9.5), 2.3, 8], at: [C(-9.5), 2.0, -25], fov: 84, walk: 1 } }, { p: [C(-9.1), 1.1, -2.6], p2: [C(-9.1), 1.1, -2.2], t: [C(-9.5), 1.0, 6], fov: 50 }], fp: { k: "lock4", up: 0 } },
    /* T29.2 */ { m: "cityN", rain47: 1, cam: { pov: { e: [C(-9.5), 2.3, 4], e2: [C(-9.5), 2.3, -1], at: [C(-9.5), 2.0, -30], fov: 84, walk: 1 } }, fp: { k: "lock5", up: [0, 1, 0.15, 0.35] } },
    /* L10 */ { m: "cityN", rain47: 1, cast: [RUNc(1, -5.5, 32.06, 4.74, "scared", [0, 2.37]), ["momF", C(-9.6), 7, 180, "idle", "grin", { tilt: 0.3, light: 0.8 }]],
      cams: [{ p: [C(-9.5), 2.5, -4], p2: [C(-9.5), 2.5, -7], t: [C(-9.5), 2.0, 0.5], t2: [C(-9.5), 2.0, -2.5], fov: 44 }, { p: [C(-9.2), 2.4, -7.5], p2: [C(-9.2), 2.4, -7.0], t: [C(-9.6), 2.2, 7], fov: 32 }], fp: 0 },
    /* L11 */ { m: "cityN", rain47: 1, shake: 1, cam: { pov: { e: [C(-9.5), 2.3, -6], e2: [C(-9.5), 2.3, -11], at: [C(-9.5), 2.0, -40], fov: 86, walk: 1 } }, fp: { k: "lock5", up: 0 } },
    /* L12 */ { m: "cityN", rain47: 1, cast: [RUNc(-10, -12.3, 39.92, 2.34, "scared")], cam: { p: [C(-9.5), 2.4, -14.2], p2: [C(-9.5), 2.4, -16.2], t: [C(-9.5), 2.1, -10.4], t2: [C(-9.5), 2.1, -12.6], fov: 36 }, fp: 0 },
    /* L13 */ { m: "cityN", rain47: 1, cast: [RUNc(-15.5, -19, 43.6, 1.4, "scared", [1.37, 99]), ["momF", C(-9.8), 1, 180, "idle", "grin", { tilt: 0.25, light: 0.5 }], ["kevin", C(-8.8), 2, 180, "idle", "smirk", { light: 0.5 }]],
      cams: [{ pov: { e: [C(-9.5), 2.3, -13], e2: [C(-9.5), 2.3, -16], at: [C(-9.5), 2.0, -45], fov: 86, walk: 1 } }, { p: [C(-4.5), 8.5, -27], p2: [C(-4.8), 8.2, -26.5], t: [C(-9.5), 0.5, -9], fov: 52 }], fp: { k: "lock5", up: 0 } },
    /* L14 */ { m: "cityN", rain47: 1, cam: { pov: { e: [C(-9.5), 2.3, -18], e2: [C(-9.5), 2.3, -20], at: [C(-9.5), 2.0, -45], fov: 84, walk: 1 } }, fp: { k: "lock5", up: 0 } },
    /* T46.6 */ { m: "cityN", rain47: 1, cam: { pov: { e: [C(-9.5), 2.3, -20], at: [C(-9.5), 1.6, -45], fov: 84 } }, fp: { k: "lock6", up: [0, 1, 0, 0.3] } },
    /* L15 */ { m: "cityN", rain47: 1, cams: [{ pov: { e: [C(-9.5), 2.3, -20], at: [C(-9.5), 1.6, -45], fov: 84 }, fpUp: 1 }, { m2: "hospN", p: [HP(2.5), 4.6, 7], p2: [HP(2.4), 4.2, 4], t: [HP(1), 5, -15], fov: 54 }], fp: { k: "lock6", up: 0 } },
    /* L16 */ { m: "hospN", cast: [["me", HP(2), -2.6, 180, "run", "scared", { to: [HP(2), -11.6], from: 52.28, dur: 4.4 }]],
      cams: [{ p: [HP(2.7), 2.6, 1.0], p2: [HP(2.5), 2.5, -2.5], t: [HP(2), 1.6, -14], fov: 48 }, { p: [HP(2.6), 2.2, -13.3], p2: [HP(2.55), 2.2, -13.1], t: [HP(2), 2.0, -8], fov: 44 }], fp: 0 },
    /* L17 */ { m: "hosp47", cast: [["momR", HQ(0), -7, 0, "walk", "shock", { to: [HQ(0), -2.6], from: 56.9, dur: 2.2 }]], cam: { pov: { e: EH, atc: "momR", fov: 80 } }, fp: 0 },
    /* L18 */ { m: "hosp47", cast: [["momR", HQ(0), -2.6, 0, "idle", "shock"], MOMp("evil", "idle", { tilt: 0.4 })], cams: [{ pov: { e: EH, atc: "momR", fov: 72, push: 0.25 } }, { m2: "porch", p: [K(-1.4), 1.5, -5.65], p2: [K(-1.5), 1.55, -5.7], t: [K(-3), 2.5, -6.7], fov: 66, grade: "saturate(0.6) contrast(1.3)" }], fp: 0 },
    /* L19 */ { m: "hosp47", cast: [["momR", HQ(0), -2.6, 0, "idle", "serious"]], cam: { pov: { e: EH, atc: "momR", fov: 76 } }, fp: 0 },
    /* L20 */ { m: "hosp47", shake: 1, cast: [["momR", HQ(0), -2.6, 0, "idle", "shock"]], cam: { pov: { e: EH, atc: "momR", fov: 68, push: 0.35 } }, fp: 0 },
    /* L21 */ { m: "hosp47", cast: [["momR", HQ(0), -2.6, 0, "idle", "sad", { to: [HQ(-1.1), -2.4], from: 70.4, dur: 0.7 }], ["kevin", HQ(0), -10, 0, "walk", "neutral", { to: [HQ(0), -3.4], from: 69.6, dur: 3.3 }]],
      cams: [{ pov: { e: EH, atc: "momR", fov: 76 } }, { pov: { e: EH, atc: "kevin", fov: 70 } }], fp: 0 },
    /* L22 */ { m: "hosp47", cast: [KVh("neutral"), MRh("serious"), ME_h("wet", 1.27)], cams: [{ pov: { e: EH, atc: "kevin", fov: 78 } }, { p: [HQ(1.7), 2.4, -2.2], p2: [HQ(1.6), 2.4, -2.0], t: [HQ(0), 2.1, 0.6], fov: 52 }], fp: 0 },
    /* L23 */ { m: "hosp47", cast: [KVh("neutral"), MRh("serious")], cam: { pov: { e: EH, atc: "kevin", fov: 70, push: 0.2 } }, fp: 0 },
    /* L24 */ { m: "hosp47", cast: [KVh("sad"), MRh("serious"), ME_h("shock", 1.26)], cams: [{ pov: { e: EH, atc: "kevin", fov: 72 } }, { p: [HQ(0.7), 3.0, -4.8], p2: [HQ(0.65), 2.95, -4.5], t: [HQ(0), 2.1, 0.6], fov: 40 }], fp: 0 },
    /* L25 */ { m: "hosp47", cast: [KVh("sad"), MRh("serious")], cam: { pov: { e: EH, atc: "momR", fov: 74 } }, fp: 0 },
    /* L26 */ { m: "hosp47", cast: [KVh("neutral"), MRh("serious")], cam: { pov: { e: EH, atc: "kevin", fov: 50, push: 0.45 } }, fp: 0 },
    /* T84.6 */ { m: "clo", kick48: -1, cast: [["kevinF", K(6.72), 3.15, 178, "sit", "grin", { y: -0.45 }]], glowK: "kevinF", cam: { pov: { e: CLO, atc: "kevinF", fov: 62, push: 0.3 } }, grade: "saturate(0.5) contrast(1.35) hue-rotate(-12deg)", fp: 0 },
    /* T86.0 */ { m: "hosp47", cast: [KVh("neutral"), MRh("serious")], cam: { pov: { e: EH, atc: "kevin", fov: 56 } }, fp: 0 },
    /* L27 */ { m: "hosp47", cast: [KF("smirk")], cams: [{ pov: { e: EH, at: [HQ(0.3), 2.0, 8], fov: 72 } }, { pov: { e: EH, atc: "kevinF", fov: 38, push: 0.6 } }], fp: 0 },
    /* L28 */ { m: "hosp47", cast: [KF("grin"), ["kevin", HQ(-0.5), -1.6, 0, "idle", "scared"], ["me", HQ(0.3), 0.6, 0, "idle", "shock"], ["momR", HQ(-1.3), -2.2, 10, "idle", "scared"]],
      cam: { p: [HQ(-1.6), 3.3, -6.6], p2: [HQ(-1.5), 3.2, -6.0], t: [HQ(0.3), 1.9, 7], fov: 30 }, fp: 0 },
    /* L29 */ { m: "hosp47", cast: [KF("grin"), ["me", HQ(0.3), 0.6, 0, "idle", "shock"], ["kevin", HQ(-0.6), -0.9, 0, "idle", "scared"], ["momR", HQ(-1.3), -1.4, 0, "reach", "scared"]],
      cams: [{ pov: { e: EH, atc: "kevinF", fov: 32 } }, { p: [HQ(0.6), 2.4, 3.9], p2: [HQ(0.55), 2.4, 3.6], t: [HQ(-0.4), 1.9, -0.8], fov: 54 }], fp: 0 },
    /* L30 */ { m: "hosp47", cast: [KF("smirk", "idle")], cam: { pov: { e: EH, atc: "kevinF", fov: 46 } }, fp: { k: "lock6", up: 0 } },
    /* T99.85 */ { m: "hosp47", cast: [KF("smirk", "idle")], cam: { pov: { e: EH, at: [HQ(0.25), 1.3, 6.5], fov: 72 } }, fp: { k: "lock7", up: [0, 1, 0.15, 0.3] } },
    /* T101.4 */ { m: "hosp47", cast: [KF("grin", "phone")], kph: ["kmsg", "kevinF", "show", 0.6], cam: { pov: { e: EH, atc: "kevinF", ady: -0.3, fov: 34, push: 0.3 } }, fp: 0 },
    /* T103.3 */ { m: "hosp47", cast: [KF("grin", "phone")], kph: ["kmsg", "kevinF", "show", 0.6], cam: { pov: { e: EH, atc: "kevinF", ady: -0.3, fov: 30 } }, fp: 0, choice: 1 },
  ];
