  // ---------- Video 47: Kevins Haus (Nacht), Veranda, Wandschrank, Ich-Perspektive mit Handy ----------
  const KH = 9000; const kh47 = new THREE.Group(); kh47.position.set(KH, 0, 0); scene.add(kh47); kh47.visible = false;
  const KHL = {};
  { const G = kh47;
    const plankC = cv(512, 512), pg = plankC.getContext("2d"); for (let i = 0; i < 8; i++) { pg.fillStyle = ["#8A5A36", "#94633D", "#7E5231", "#8F5E39"][i % 4]; pg.fillRect(0, i * 64, 512, 64); pg.fillStyle = "rgba(0,0,0,0.25)"; pg.fillRect(0, i * 64, 512, 3); pg.fillRect((i * 173) % 512, i * 64, 3, 64); }
    const plankT = new THREE.CanvasTexture(plankC); plankT.colorSpace = THREE.SRGBColorSpace; plankT.wrapS = plankT.wrapT = THREE.RepeatWrapping; plankT.repeat.set(4, 4);
    const wpC = cv(256, 256), wg = wpC.getContext("2d"); wg.fillStyle = "#3E5C7A"; wg.fillRect(0, 0, 256, 256); wg.fillStyle = "#47698A"; for (let i = 0; i < 8; i++) wg.fillRect(i * 32, 0, 14, 256); wg.fillStyle = "#E8D9B0"; for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) if ((i + j) % 2 === 0) { wg.beginPath(); wg.arc(i * 32 + 7, j * 32 + 16, 2.5, 0, 6.3); wg.fill(); }
    const wpT = new THREE.CanvasTexture(wpC); wpT.colorSpace = THREE.SRGBColorSpace; wpT.wrapS = wpT.wrapT = THREE.RepeatWrapping; wpT.repeat.set(5, 2);
    const fl = add(new THREE.Mesh(new THREE.PlaneGeometry(12, 10), std({ map: plankT, roughness: 0.6 })), G, false, true); fl.rotation.x = -Math.PI / 2;
    const wallM = std({ map: wpT, roughness: 0.9 }), trimM = std({ color: 0xF2EBDD }), H4 = 4.2;
    box(12, H4, 0.2, wallM, 0, H4 / 2, 5.1, G); box(12, 0.3, 0.24, trimM, 0, 0.15, 4.98, G, false);
    // Nordwand mit Haustür (x -3, Breite 1.6, Höhe 3.0)
    box(8.2, H4, 0.2, wallM, 1.9, H4 / 2, -5.1, G); box(2.2, H4, 0.2, wallM, -4.9, H4 / 2, -5.1, G); box(1.6, H4 - 3.0, 0.2, wallM, -3, 3.0 + (H4 - 3.0) / 2, -5.1, G);
    box(0.16, 3.1, 0.3, trimM, -3.88, 1.55, -5.0, G); box(0.16, 3.1, 0.3, trimM, -2.12, 1.55, -5.0, G); box(1.92, 0.16, 0.3, trimM, -3, 3.08, -5.0, G);
    const door = new THREE.Group(); door.position.set(-3.8, 0, -5.1); G.add(door); KHL.door = door;
    box(1.6, 3.0, 0.12, std({ color: 0x7A2E22, roughness: 0.55 }), 0.8, 1.5, 0, door); for (const [y, h] of [[2.25, 0.9], [0.95, 1.1]]) box(1.1, h, 0.04, std({ color: 0x6A261C }), 0.8, y, 0.07, door, false);
    const knob = add(new THREE.Mesh(new THREE.SphereGeometry(0.075, 12, 10), std({ color: 0xD9A520, metalness: 0.8, roughness: 0.3 })), door); knob.position.set(1.42, 1.45, 0.1); KHL.knob = knob;
    const peep = add(new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.05, 14), std({ color: 0xD9A520, metalness: 0.8, roughness: 0.3 })), door, false); peep.rotation.x = Math.PI / 2; peep.position.set(0.8, 2.35, 0.08);
    box(12, 0.2, 10.4, std({ color: 0xE8E2D4 }), 0, H4 + 0.1, 0, G, false);
    // Westwand mit Fenster (z -1..1)
    box(0.2, H4, 4.0, wallM, -6.1, H4 / 2, -3.0, G); box(0.2, H4, 4.0, wallM, -6.1, H4 / 2, 3.0, G); box(0.2, 1.3, 2.0, wallM, -6.1, 0.65, 0, G); box(0.2, H4 - 3.2, 2.0, wallM, -6.1, 3.2 + (H4 - 3.2) / 2, 0, G);
    const winGl = box(0.05, 1.9, 2.0, basic({ color: 0x15203A, toneMapped: false }), -6.12, 2.25, 0, G, false); KHL.win = winGl;
    box(0.14, 2.0, 0.1, trimM, -6.0, 2.25, 0, G, false); box(0.14, 0.1, 2.0, trimM, -6.0, 2.25, 0, G, false); box(0.2, 0.12, 2.3, trimM, -5.95, 1.28, 0, G, false);
    KHL.streaks = []; for (let i = 0; i < 14; i++) { const s0 = box(0.02, 0.28, 0.02, basic({ color: 0x8FB0E0, transparent: true, opacity: 0.6 }), -6.05, 2, -0.9 + (i * 0.137 % 1) * 1.8, G, false); s0.userData = { o: (i * 0.29) % 1, sp: 0.6 + (i % 4) * 0.25 }; KHL.streaks.push(s0); }
    for (const sz of [-1.1, 1.1]) box(0.08, 2.7, 0.5, std({ color: 0x7A3B52 }), -5.92, 2.4, sz, G, false);
    // Ostwand mit Wandschrank-Nische (z 1.4..3.4)
    box(0.2, H4, 6.4, wallM, 6.1, H4 / 2, -1.8, G); box(0.2, H4, 1.6, wallM, 6.1, H4 / 2, 4.2, G); box(0.2, H4 - 3.0, 2.0, wallM, 6.1, 3.0 + (H4 - 3.0) / 2, 2.4, G);
    const clo = new THREE.Group(); clo.position.set(6.1, 0, 2.4); G.add(clo); KHL.clo = clo;
    box(1.4, 0.1, 2.2, std({ color: 0x5E4630 }), 0.7, 0.05, 0, clo, false); box(1.4, 3.0, 0.1, std({ color: 0x2E3440 }), 0.7, 1.5, -1.05, clo); box(1.4, 3.0, 0.1, std({ color: 0x2E3440 }), 0.7, 1.5, 1.05, clo);
    box(0.1, 3.0, 2.2, std({ color: 0x2E3440 }), 1.4, 1.5, 0, clo); box(1.5, 0.1, 2.2, std({ color: 0x2A2F38 }), 0.7, 3.0, 0, clo);
    box(0.05, 0.05, 2.0, std({ color: 0xBFC2C9, metalness: 0.6 }), 1.1, 2.55, 0, clo, false);
    [[0x2B59C3, 0.25], [0xF4A261, 0.55], [0x5E8C6A, 0.85]].forEach(([col, z]) => { box(0.5, 1.0, 0.12, std({ color: col }), 1.1, 2.0, z, clo); box(0.5, 0.25, 0.3, std({ color: col }), 1.1, 2.4, z, clo, false); });
    box(0.6, 0.4, 0.5, std({ color: 0xB08A5A }), 0.9, 0.3, -0.6, clo); box(0.5, 0.35, 0.45, std({ color: 0xC49A64 }), 0.9, 0.72, -0.6, clo);
    KHL.slats = []; const slM = std({ color: 0x8A7560, roughness: 0.8 });
    for (const side of [-1, 1]) { const d = new THREE.Group(); d.position.set(0.03, 0, side * 0.5); clo.add(d); KHL.slats.push(d);
      box(0.06, 3.0, 0.08, slM, 0, 1.5, -0.46, d); box(0.06, 3.0, 0.08, slM, 0, 1.5, 0.46, d); box(0.06, 0.08, 1.0, slM, 0, 2.96, 0, d); box(0.06, 0.1, 1.0, slM, 0, 0.05, 0, d);
      for (let i = 0; i < 14; i++) { const sl = box(0.05, 0.04, 0.86, slM, 0, 0.25 + i * 0.19, 0, d, false); sl.rotation.z = 0.35; } }
    const cKnob = add(new THREE.Mesh(new THREE.SphereGeometry(0.06, 10, 8), std({ color: 0xD9A520, metalness: 0.8, roughness: 0.3 })), clo); cKnob.position.set(-0.04, 1.45, -0.1); KHL.cKnob = cKnob;
    const cKnobIn = add(new THREE.Mesh(new THREE.SphereGeometry(0.05, 10, 8), std({ color: 0xBFC2C9, metalness: 0.8, roughness: 0.3 })), clo); cKnobIn.position.set(0.1, 1.45, -0.1); KHL.cKnobIn = cKnobIn;
    // Sofa, Tisch, TV, Schlafsäcke, Lampe
    const sofaM = std({ color: 0x5A6B8C, roughness: 0.9 }); box(3.4, 0.55, 1.2, sofaM, 1.0, 0.28, 2.3, G); box(3.4, 1.0, 0.35, sofaM, 1.0, 0.9, 2.85, G); box(0.35, 0.8, 1.2, sofaM, -0.85, 0.65, 2.3, G); box(0.35, 0.8, 1.2, sofaM, 2.85, 0.65, 2.3, G);
    box(1.4, 0.18, 1.0, std({ color: 0x6A7B9C }), 0.3, 0.62, 2.25, G, false); box(1.4, 0.18, 1.0, std({ color: 0x6A7B9C }), 1.75, 0.62, 2.25, G, false);
    box(0.5, 0.4, 0.15, std({ color: 0xFFD23F }), -0.4, 0.95, 2.5, G, false); box(0.5, 0.4, 0.15, std({ color: 0xE63946 }), 2.4, 0.95, 2.5, G, false);
    box(1.8, 0.1, 0.9, std({ color: 0x6B4A2E }), 1.0, 0.5, 0.6, G); for (const [x, z] of [[0.2, 0.25], [1.8, 0.25], [0.2, 0.95], [1.8, 0.95]]) box(0.08, 0.45, 0.08, std({ color: 0x4A3220 }), x, 0.23, z, G, false);
    box(0.8, 0.06, 0.8, std({ color: 0xF2EBDD }), 1.45, 0.58, 0.6, G, false); { const pz = std({ color: 0xF2B544 }); const pzm = add(new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.34, 0.03, 20), pz), G, false); pzm.position.set(1.45, 0.63, 0.6); for (let i = 0; i < 6; i++) { const pp = add(new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.02, 10), std({ color: 0xB8322A })), G, false); pp.position.set(1.45 + Math.cos(i) * 0.2, 0.65, 0.6 + Math.sin(i) * 0.2); } }
    { const bw = add(new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.14, 0.16, 16), std({ color: 0xE8E2D4 })), G, false); bw.position.set(0.45, 0.63, 0.55); for (let i = 0; i < 9; i++) box(0.09, 0.02, 0.07, std({ color: 0xF2C14E }), 0.45 + Math.cos(i * 2.1) * 0.1, 0.72, 0.55 + Math.sin(i * 2.1) * 0.1, G, false).rotation.y = i; }
    for (const [x, col] of [[0.85, 0xE63946], [1.05, 0x2B59C3]]) { const cn = add(new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.2, 12), std({ color: col, metalness: 0.5, roughness: 0.4 })), G, false); cn.position.set(x, 0.65, 0.9); }
    box(2.6, 0.7, 0.6, std({ color: 0x3A2A22 }), 2.6, 0.35, -4.6, G); box(2.4, 1.4, 0.12, std({ color: 0x111114, roughness: 0.3 }), 2.6, 1.6, -4.62, G);
    const tvS = box(2.2, 1.22, 0.02, basic({ color: 0x2B4C7A, toneMapped: false }), 2.6, 1.6, -4.55, G, false); KHL.tvS = tvS;
    KHL.tvL = new THREE.PointLight(0x7FA8FF, 0, 9, 1.4); KHL.tvL.position.set(2.6, 1.6, -3.6); G.add(KHL.tvL);
    box(1.0, 0.25, 2.4, std({ color: 0xD62839, roughness: 0.9 }), -1.6, 0.13, 0.2, G); box(0.9, 0.18, 0.5, std({ color: 0xF2EBDD }), -1.6, 0.32, -0.7, G, false);
    box(1.0, 0.25, 2.4, std({ color: 0x2B59C3, roughness: 0.9 }), 3.9, 0.13, 0.9, G); box(0.9, 0.18, 0.5, std({ color: 0xF2EBDD }), 3.9, 0.32, 0.0, G, false);
    box(3.6, 0.03, 2.6, std({ color: 0x8C4A5A, roughness: 1 }), 1.0, 0.015, 0.8, G, false);
    box(0.08, 2.6, 0.08, std({ color: 0x2A2A2A, metalness: 0.5 }), -2.2, 1.3, 4.3, G); { const sh = add(new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.4, 0.5, 14, 1, true), std({ color: 0xF2DDB0, emissive: 0xFFC870, emissiveIntensity: 0.6, side: THREE.DoubleSide })), G, false); sh.position.set(-2.2, 2.7, 4.3); KHL.shade = sh; }
    KHL.lamp = new THREE.PointLight(0xFFC98A, 0, 16, 1.2); KHL.lamp.position.set(-2.2, 2.6, 4.0); KHL.lamp.castShadow = false; G.add(KHL.lamp);
    KHL.ceil = new THREE.PointLight(0xFFE2B0, 0, 18, 1.3); KHL.ceil.position.set(0.5, 3.8, 0); G.add(KHL.ceil);
    KHL.moon = new THREE.PointLight(0x5A7FD8, 0, 14, 1.2); KHL.moon.position.set(-5.0, 2.6, 0); G.add(KHL.moon);
    KHL.doorL = new THREE.PointLight(0xBFD0FF, 0, 9, 1.3); KHL.doorL.position.set(-3, 2.6, -4.3); G.add(KHL.doorL);
    KHL.flash = new THREE.PointLight(0xCFE0FF, 0, 30, 1.0); KHL.flash.position.set(-7.5, 3, 0); G.add(KHL.flash);
    // Küche (Ost-Nord)
    box(0.8, 1.1, 3.0, std({ color: 0xE8E2D4 }), 5.6, 0.55, -3.3, G); box(0.85, 0.08, 3.0, std({ color: 0x3A3F55 }), 5.58, 1.14, -3.3, G, false);
    box(0.9, 2.6, 0.9, std({ color: 0xE6E9EE, roughness: 0.35, metalness: 0.2 }), 5.5, 1.3, -1.2, G); box(0.05, 0.6, 0.05, std({ color: 0x9AA0AA, metalness: 0.7 }), 5.0, 1.6, -0.85, G, false);
    // Bilder: Familienfoto Kevin + Mama
    const ph = screen(0.9, 0.7, 180, 140, (g) => { g.fillStyle = "#F7E7C6"; g.fillRect(0, 0, 180, 140); g.fillStyle = "#8FC8F0"; g.fillRect(8, 8, 164, 124);
      for (const [x, s, skin, hair, shirt] of [[60, 1.1, "#FFDBAC", "#E8C66A", "#B5838D"], [120, 0.85, "#FFDBAC", "#E8C66A", "#E63946"]]) { g.fillStyle = shirt; g.fillRect(x - 22 * s, 82, 44 * s, 60); g.fillStyle = skin; g.fillRect(x - 18 * s, 82 - 38 * s, 36 * s, 36 * s); g.fillStyle = hair; g.fillRect(x - 19 * s, 82 - 42 * s, 38 * s, 12 * s); g.fillStyle = "#1B1410"; g.fillRect(x - 9 * s, 82 - 26 * s, 5, 7); g.fillRect(x + 5 * s, 82 - 26 * s, 5, 7); } }, false);
    ph.position.set(-1.2, 2.5, 4.99); ph.rotation.y = Math.PI; G.add(ph); box(1.0, 0.8, 0.05, std({ color: 0x6B4A2E }), -1.2, 2.5, 5.02, G, false);
    const ph2 = screen(0.7, 0.9, 140, 180, (g) => { g.fillStyle = "#EDE6D6"; g.fillRect(0, 0, 140, 180); g.fillStyle = "#5E8C6A"; g.fillRect(10, 10, 120, 160); g.fillStyle = "#C98B3C"; g.fillRect(40, 70, 60, 50); g.fillStyle = "#3A2214"; g.fillRect(48, 82, 8, 8); g.fillRect(84, 82, 8, 8); g.fillStyle = "#1B1410"; g.fillRect(64, 98, 12, 8); }, false);
    ph2.position.set(3.4, 2.5, 4.99); ph2.rotation.y = Math.PI; G.add(ph2); box(0.8, 1.0, 0.05, std({ color: 0x3A2A22 }), 3.4, 2.5, 5.02, G, false);
    // Veranda draußen (z < -5)
    const por = new THREE.Group(); G.add(por); KHL.por = por;
    box(5.0, 0.2, 4.0, std({ map: plankT, color: 0x9A9A9A }), -3, -0.1, -7.2, por); box(5.0, 0.3, 1.0, std({ color: 0x7A7A80 }), -3, -0.45, -9.6, por);
    for (const x of [-5.3, -0.7]) { box(0.2, 3.4, 0.2, trimM, x, 1.7, -9.0, por); box(0.12, 1.0, 3.8, trimM, x, 0.5, -7.2, por, false); }
    box(5.0, 0.2, 4.2, std({ color: 0x5A4A44 }), -3, 3.5, -7.1, por, false);
    { const exM = std({ color: 0xBFD7EA }); box(2.2, H4, 0.2, exM, -4.9, H4 / 2, -5.32, por); box(8.2, H4, 0.2, exM, 1.9, H4 / 2, -5.32, por); box(1.6, H4 - 3.0, 0.2, exM, -3, 3.0 + (H4 - 3.0) / 2, -5.32, por); }
    const plamp = box(0.22, 0.34, 0.22, basic({ color: 0xFFE0A0, toneMapped: false }), -1.8, 3.0, -5.45, por, false); KHL.plamp = plamp;
    KHL.porchL = new THREE.PointLight(0xFFC070, 0, 9, 1.3); KHL.porchL.position.set(-2.4, 2.9, -6.0); por.add(KHL.porchL);
    const yard = add(new THREE.Mesh(new THREE.PlaneGeometry(60, 40), std({ color: 0x1A2A1E })), por, false, true); yard.rotation.x = -Math.PI / 2; yard.position.set(-3, -0.6, -28);
    for (let i = 0; i < 6; i++) { const sl = new THREE.PointLight(0xFFB060, 0, 14, 1.6); sl.position.set(-14 + i * 6, 4, -24); por.add(sl); box(0.15, 4, 0.15, std({ color: 0x333333 }), -14 + i * 6, 1.4, -24, por, false); box(0.4, 0.2, 0.4, basic({ color: 0xFFD08A, toneMapped: false }), -14 + i * 6, 3.5, -24, por, false); (KHL.sl = KHL.sl || []).push(sl); }
    for (let i = 0; i < 4; i++) box(5, 4 + (i % 2), 4, std({ color: [0x3A4A5A, 0x4A3A4A, 0x3A4A3E, 0x50463A][i] }), -16 + i * 9, 1.5, -32, por);
  }
  const NOTE47 = document.getElementById("note47"), PEEP47 = document.getElementById("peep47"), CHO47 = document.getElementById("cho47"), PART47 = document.getElementById("part47");
  // Handy-Bildschirme (Canvas)
  const RULES47 = ["When Kevin's mom knocks tonight, DON'T let him open the door.", "Lights off. Hide in the closet. Don't make a sound.", "Stay in the closet. She can't open closets.", "Kevin is lying. RUN. NOW.", "Don't look back. No matter what you hear.", "Go to the hospital. Find the real mom.", "You forgot to say goodbye, bro.", "", "Don't look up tonight."];
  function wrap47(g, txt, x, y, maxW, lh) { const ws = txt.split(" "); let line = "", yy = y; for (const w of ws) { const t2 = line ? line + " " + w : w; if (g.measureText(t2).width > maxW && line) { g.fillText(line, x, yy); line = w; yy += lh; } else line = t2; } if (line) g.fillText(line, x, yy); return yy; }
  function rr47(g, x, y, w, h, r, col) { g.fillStyle = col; g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); g.fill(); }
  function drawPhone47(g, k, w, h) {
    const sans = "'DejaVu Sans', sans-serif"; const time = { lock0: "11:59", lock1: "12:00", lock2: "12:14", lock3: "12:21", lock4: "12:33", lock5: "12:36", lock6: "12:41", lock7: "1:04", kmsg: "1:04", chat3: "12:22", callK: "12:09", sentK: "12:22", darkK: "12:22" }[k] || "12:00";
    if (k.startsWith("lock")) { const n = +k.slice(4); const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#2A1E5C"); gr.addColorStop(1, "#0E1230"); g.fillStyle = gr; g.fillRect(0, 0, w, h);
      g.fillStyle = "#FFFFFF"; g.textAlign = "center"; g.font = `bold 150px ${sans}`; g.fillText(time, w / 2, 260); g.font = `34px ${sans}`; g.fillStyle = "#C8CCE8"; g.fillText("Saturday, November 29", w / 2, 320);
      if (n > 0) { const red = n === 4, msg = n === 7; rr47(g, 24, 400, w - 48, 300, 34, red ? "rgba(70,12,18,0.92)" : msg ? "rgba(14,40,26,0.94)" : "rgba(30,30,44,0.92)"); g.textAlign = "left"; g.fillStyle = red ? "#FF6B6B" : msg ? "#7FE0A8" : "#9AA0B8"; g.font = `bold 30px ${sans}`; g.fillText(msg ? "MESSAGES" : "UNKNOWN NUMBER", 60, 455); g.textAlign = "right"; g.fillText("now", w - 56, 455);
        g.textAlign = "left"; g.fillStyle = red ? "#FF4D5E" : msg ? "#2BB673" : "#FFD23F"; g.font = `bold 58px ${sans}`; g.fillText(msg ? "Kevin" : "RULE " + n, 60, 530); g.fillStyle = "#FFFFFF"; g.font = `36px ${sans}`; wrap47(g, RULES47[n - 1], 60, 585, w - 120, 44); }
      g.fillStyle = "rgba(255,255,255,0.8)"; rr47(g, w / 2 - 90, h - 40, 180, 10, 5, "rgba(255,255,255,0.7)"); return; }
    const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#14161E"); gr.addColorStop(1, "#0A0B10"); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.fillStyle = "#FFFFFF"; g.font = `bold 30px ${sans}`; g.textAlign = "left"; g.fillText(time, 40, 56);
    if (k === "kmsg") { g.fillStyle = "#1C1E28"; g.fillRect(0, 70, w, 120); g.fillStyle = "#2BB673"; g.beginPath(); g.arc(80, 130, 36, 0, 6.3); g.fill(); g.fillStyle = "#FFF"; g.font = `bold 40px ${sans}`; g.textAlign = "center"; g.fillText("T", 80, 144);
      g.textAlign = "left"; g.font = `bold 38px ${sans}`; g.fillText("Townie \u{1F308}", 136, 140); rr47(g, 110, 300, w - 140, 150, 26, "#2E7CF6"); g.fillStyle = "#FFF"; g.font = `36px ${sans}`; wrap47(g, "You forgot to say goodbye, bro.", 132, 352, w - 190, 44);
      g.fillStyle = "#7FA8FF"; g.font = `bold 28px ${sans}`; g.textAlign = "right"; g.fillText("Delivered", w - 40, 490); return; }
    if (k === "darkK") { g.fillStyle = "#000"; g.fillRect(0, 0, w, h); return; }
    if (k === "callK") { const g2 = g.createRadialGradient(w / 2, 300, 20, w / 2, 300, 420); g2.addColorStop(0, "#3A6A5A"); g2.addColorStop(1, "#10181A"); g.fillStyle = g2; g.fillRect(0, 70, w, h - 70);
      g.fillStyle = "#E8C66A"; g.beginPath(); g.arc(w / 2, 300, 110, 0, 6.3); g.fill(); g.fillStyle = "#1B1410"; g.font = `bold 120px ${sans}`; g.textAlign = "center"; g.fillText("M", w / 2, 345);
      g.fillStyle = "#FFFFFF"; g.font = `bold 66px ${sans}`; g.fillText("Mom ♥", w / 2, 500); g.font = `38px ${sans}`; g.fillStyle = "#9FE8C0"; g.fillText("00:07", w / 2, 560);
      g.fillStyle = "#E63946"; g.beginPath(); g.arc(w / 2, h - 170, 70, 0, 6.3); g.fill(); g.fillStyle = "#FFF"; g.fillRect(w / 2 - 34, h - 178, 68, 18); return; }
    const sent = k === "sentK"; const n = sent ? 3 : +k.slice(4);
    g.fillStyle = "#1C1E28"; g.fillRect(0, 70, w, 120); g.fillStyle = sent ? "#2BB673" : "#5A5E70"; g.beginPath(); g.arc(80, 130, 36, 0, 6.3); g.fill(); g.fillStyle = "#FFF"; g.font = `bold 40px ${sans}`; g.textAlign = "center"; g.fillText(sent ? "T" : "?", 80, 144);
    g.textAlign = "left"; g.font = `bold 38px ${sans}`; g.fillText(sent ? "Townie \u{1F308}" : "Unknown Number", 136, 126); g.font = `26px ${sans}`; g.fillStyle = sent ? "#7FE0A8" : "#9AA0B8"; g.fillText(sent ? "Scheduled messages" : "No Caller ID", 136, 162);
    let y = 240; g.font = `33px ${sans}`;
    for (let i = 0; i < n; i++) { const txt = "RULE " + (i + 1) + ": " + RULES47[i]; const lines = []; { const ws = txt.split(" "); let ln = ""; for (const wd of ws) { const t2 = ln ? ln + " " + wd : wd; if (g.measureText(t2).width > w - 200 && ln) { lines.push(ln); ln = wd; } else ln = t2; } lines.push(ln); }
      const bh = lines.length * 42 + 30, bw = w - 140, bx = sent ? 110 : 30; rr47(g, bx, y, bw, bh, 26, sent ? "#2E7CF6" : "#2A2D3A"); g.fillStyle = "#FFFFFF"; lines.forEach((ln, j) => g.fillText(ln, bx + 22, y + 46 + j * 42)); y += bh + 22; }
    if (sent) { g.fillStyle = "#7FA8FF"; g.font = `bold 28px ${sans}`; g.textAlign = "right"; g.fillText("Sent ✓✓", w - 40, y + 10); }
  }
  const phScr47 = screen(0.135, 0.27, 512, 1024, drawPhone47, true);
  const kph47 = new THREE.Group(); scene.add(kph47); kph47.visible = false; box(0.34, 0.66, 0.04, std({ color: 0x1A1A22, roughness: 0.3 }), 0, 0, 0, kph47);
  const kScr47 = screen(0.31, 0.62, 512, 1024, drawPhone47, true); kScr47.position.z = 0.022; kph47.add(kScr47);
  const kphL47 = new THREE.PointLight(0xBFD8FF, 0, 3.5, 1.5); scene.add(kphL47);
  // Ich-Perspektive: Arm (grüner Hoodie), Hand, Handy – Kind der Kamera
  const fp47 = new THREE.Group(); fp47.visible = false;
  { const sleeve = std({ color: 0x2BB673, roughness: 0.85 }), skin = std({ color: 0xE0AC69, roughness: 0.7 });
    const arm = new THREE.Group(); fp47.add(arm); fp47.userData.arm = arm;
    box(0.11, 0.11, 0.3, sleeve, 0.03, -0.06, 0.18, arm, false).rotation.x = 0.35; box(0.125, 0.125, 0.05, std({ color: 0x23955E }), 0.025, -0.02, 0.04, arm, false);
    const hand = box(0.1, 0.13, 0.05, skin, 0.0, 0.0, 0.0, arm, false); hand.position.set(0.0, 0.01, -0.01);
    box(0.035, 0.09, 0.035, skin, -0.07, 0.03, 0.0, arm, false).rotation.z = -0.5; for (let i = 0; i < 3; i++) box(0.03, 0.03, 0.04, skin, 0.065, 0.06 - i * 0.04, -0.02, arm, false);
    const ph = new THREE.Group(); ph.position.set(0, 0.04, -0.035); arm.add(ph); box(0.145, 0.29, 0.014, std({ color: 0x15151C, roughness: 0.25, metalness: 0.3 }), 0, 0, 0, ph, false); phScr47.position.z = 0.0075; ph.add(phScr47); fp47.userData.ph = ph; }
  const fpGlow47 = new THREE.PointLight(0xC8D8FF, 0, 2.5, 1.6); fp47.add(fpGlow47); fpGlow47.position.set(0, 0.1, -1.1); fpGlow47.distance = 4;
  // Hunde-Bürgermeister: Hut + Podest
  const podium47 = new THREE.Group(); scene.add(podium47); podium47.visible = false;
  { box(1.4, 1.3, 0.9, std({ color: 0x6B3A22 }), 0, 0.65, 0, podium47); box(1.5, 0.1, 1.0, std({ color: 0x4A2814 }), 0, 1.33, 0, podium47); const st = screen(0.9, 0.5, 180, 100, (g) => { g.fillStyle = "#1E3A8A"; g.fillRect(0, 0, 180, 100); big(g, "MAYOR", 90, 54, 40, "#FFD23F"); }, false); st.position.set(0, 0.75, 0.46); podium47.add(st);
    box(2.6, 0.06, 0.06, std({ color: 0xD9A520, metalness: 0.6 }), 0, 2.4, -0.6, podium47, false); }
  const dogHat47 = new THREE.Group(); scene.add(dogHat47); dogHat47.visible = false; box(0.34, 0.04, 0.34, std({ color: 0x111111 }), 0, 0, 0, dogHat47, false); box(0.22, 0.3, 0.22, std({ color: 0x111111 }), 0, 0.16, 0, dogHat47, false); box(0.23, 0.05, 0.23, std({ color: 0xC81E3A }), 0, 0.06, 0, dogHat47, false);
  function setMode47(m, s, t) {
    hL48.intensity = 0; hG48.visible = m === "hosp47";
    if (m === "hospN") { shopIn.visible = false; hospOut.visible = true; scene.background = new THREE.Color(0x05070E); scene.fog.color.set(0x05070E); scene.fog.near = 20; scene.fog.far = 70; hemi.intensity = 0.32; hemi.color.set(0x7F94D0); hemi.groundColor.set(0x1A1420); sun.intensity = 0; renderer.toneMappingExposure = 1.2; RAIN.visible = true; hN48.intensity = 40; }
    else hN48.intensity = 0;
    if (s.rain47 && !["kh", "khDark", "clo"].includes(m)) RAIN.visible = true;
    const on = ["kh", "khDark", "porch", "clo"].includes(m); kh47.visible = on; KHL.por.visible = on;
    if (m === "hosp47") { shopIn.visible = false; hospIn.visible = true; LIGHTS_C.forEach(([lm, pl]) => (pl.intensity = 8)); scene.background = new THREE.Color(0x070A14); hL48.intensity = 16; hemi.intensity = 0.9; hemi.color.set(0xEAF4FF); sun.intensity = 0; renderer.toneMappingExposure = 1.1; }
    if (!on) { KHL.lamp.intensity = 0; return; }
    shopIn.visible = false; scene.background = new THREE.Color(0x05070E); scene.fog.color.set(0x05070E); scene.fog.near = 14; scene.fog.far = 46;
    const dark = m === "khDark" || m === "clo"; const fl = s.flicker47 && Math.sin(t * 37) * Math.sin(t * 13) > 0.1 ? 0.1 : 1;
    hemi.intensity = dark ? 0.16 : m === "porch" ? 0.3 : 0.42; hemi.color.set(dark ? 0x4A62B0 : 0x9FAEE0); hemi.groundColor.set(0x1A1420); sun.intensity = 0;
    KHL.lamp.intensity = dark ? 0 : 22 * fl; KHL.shade.material.emissiveIntensity = dark ? 0 : 0.6 * fl; KHL.ceil.intensity = 0; KHL.tvL.intensity = dark ? 0 : 7 * (0.8 + 0.2 * Math.sin(t * 7));
    KHL.tvS.material.color.set(dark ? 0x05060A : [0x2B4C7A, 0x3A6A9A, 0x24405E][Math.floor(t * 1.3) % 3]); KHL.moon.intensity = dark ? 9 : 4;
    KHL.porchL.intensity = m === "porch" ? 12 * (s.pflick ? (Math.sin(t * 41) > 0.3 ? 0.2 : 1) : 1) : 6; KHL.plamp.material.color.set(KHL.porchL.intensity > 10 ? 0xFFE0A0 : 0x8A7040); KHL.sl.forEach((l) => (l.intensity = 18));
    renderer.toneMappingExposure = dark ? 1.25 : 1.2; RAIN.visible = m === "porch" || (!!s.rain47 && m === "porch");
  }
  // Gabeldach + beleuchtete Fenster für die Außenansicht
  { const P0 = KHL.por; for (const sx of [-1, 1]) { const r = box(12.6, 0.3, 6.2, std({ color: 0x3A2A2E }), 0, 5.6, -0.2 + sx * 2.6, P0, false); r.rotation.x = sx * 0.55; }
    for (const x of [0.2, 3.4]) { box(1.3, 1.5, 0.05, basic({ color: 0xFFC870, toneMapped: false }), x, 2.2, -5.45, P0, false); box(1.45, 0.1, 0.1, std({ color: 0xF2EBDD }), x, 2.2, -5.47, P0, false); box(0.1, 1.6, 0.1, std({ color: 0xF2EBDD }), x, 2.2, -5.47, P0, false); } }
  Object.assign(A, { momF: makeChar({ shirt: 0x9B5DE5, pants: 0x3D405B, design: null, hair: "long", hairCol: 0xE8C66A, skin: 0xFFDBAC }),
    kevinF: makeChar({ shirt: 0xE63946, pants: 0x2E3A59, design: "star", hair: "messy", hairCol: 0xE8C66A, skin: 0xFFDBAC }),
    momR: makeChar({ shirt: 0x2A9D8F, pants: 0x2A9D8F, design: "zip", hair: "bun", hairCol: 0xE8C66A, skin: 0xFFDBAC }) });
  const BUZZ47 = [29.3, 46.45, 99.9], KNOCK47 = [], FLASH47 = [1.0, 22.9, 37.0, 54.5, 89.3], NOTES47 = [[3.75, 7.6, 4], [29.45, 35.6, 5], [46.65, 51.6, 6], [100.1, 999, 7]], CHOICE47 = 103.3;
  // Video 48: Krankenhaus-Glastür (z = +5) mit Fake-Kevin draußen, Nachtlicht am Eingang außen
  const hG48 = new THREE.Group(); scene.add(hG48); hG48.visible = false; const H48 = 5100, hStreaks48 = [];
  { const fr = std({ color: 0xBFC5CC, metalness: 0.5, roughness: 0.4 });
    box(0.16, 3.6, 0.16, fr, H48 - 1.95, 1.8, 5.0, hG48); box(0.16, 3.6, 0.16, fr, H48 + 1.95, 1.8, 5.0, hG48); box(0.12, 3.0, 0.12, fr, H48, 1.5, 5.0, hG48); box(4.0, 0.16, 0.16, fr, H48, 3.0, 5.0, hG48); box(4.0, 0.6, 0.12, fr, H48, 3.3, 5.0, hG48);
    for (const sx of [-1, 1]) { const gl = box(1.85, 2.9, 0.03, basic({ color: 0x9FC8E0, transparent: true, opacity: 0.16, depthWrite: false }), H48 + sx * 0.98, 1.5, 5.0, hG48, false); box(0.05, 0.4, 0.06, fr, H48 + sx * 0.2, 1.4, 4.92, hG48, false); }
    const sg = screen(1.6, 0.36, 320, 72, (g, k, w, h) => { g.fillStyle = "#1A3A2A"; g.fillRect(0, 0, w, h); big(g, "EXIT", w / 2, h / 2 + 2, h * 0.7, "#5CFF9A"); }, false); sg.position.set(H48, 3.3, 4.92); sg.rotation.y = Math.PI; hG48.add(sg);
    const gr = add(new THREE.Mesh(new THREE.PlaneGeometry(30, 30), std({ color: 0x1C2028, roughness: 0.4, metalness: 0.2 })), hG48, false, true); gr.rotation.x = -Math.PI / 2; gr.position.set(H48, -0.02, 20);
    box(0.14, 4.4, 0.14, std({ color: 0x333333 }), H48 + 2.6, 2.2, 9.0, hG48, false); box(0.5, 0.18, 0.5, basic({ color: 0xCFE0FF, toneMapped: false }), H48 + 2.6, 4.4, 9.0, hG48, false);
    for (let i = 0; i < 40; i++) { const st = box(0.02, 0.5, 0.02, basic({ color: 0xA8C4F0, transparent: true, opacity: 0.55 }), H48 - 3 + (i * 0.173 % 1) * 6, 2, 5.6 + (i * 0.311 % 1) * 5, hG48, false); st.userData = { o: (i * 0.37) % 1, sp: 1.2 + (i % 3) * 0.4 }; hStreaks48.push(st); } }
  const hL48 = new THREE.PointLight(0xA8C0FF, 0, 9, 1.3); hL48.position.set(5101.6, 3.6, 8.0); scene.add(hL48);
  const hN48 = new THREE.PointLight(0xFFD8A0, 0, 16, 1.4); hN48.position.set(4802, 4.0, -12.0); scene.add(hN48);
  let whip47 = 0, GRADE47 = "";
  function tgt47(c, shot, castPos, pp) { const l3 = (a, b, q) => a.map((v, k) => v + (b[k] - v) * q);
    let E = c.e2 ? l3(c.e, c.e2, pp) : c.e.slice(), Aim;
    if (c.atc) { const pos = castPos && castPos[c.atc], ent = (shot.cast || []).find((e) => e[0] === c.atc); let x = 0, z = 0, y0 = 0; const ps = ent ? ent[4] : "idle";
      if (pos) { x = pos[0]; z = pos[1]; y0 = pos[4] + 0.5 * /sit|crouch/.test(ps); } else if (ent) { const o = ent[6] || {}; x = ent[1]; z = ent[2]; y0 = o.y || 0; if (o.to) { x = o.to[0]; z = o.to[1]; } }
      Aim = [x, y0 + (/sit|crouch/.test(ps) ? 1.81 : 2.31) + (c.ady || 0), z];
      if (pos && A[c.atc]) { const ch = A[c.atc]; ch.root.updateMatrixWorld(true); const hv = ch.head.getWorldPosition(new THREE.Vector3()); Aim = [hv.x, hv.y + 0.3 + (c.ady || 0), hv.z]; } }
    else if (c.atHand) { const ch = A[c.atHand]; ch.root.updateMatrixWorld(true); const hv = ch.armR.localToWorld(new THREE.Vector3(0, -0.95, 0.2)); Aim = [hv.x, hv.y + 0.18, hv.z]; }
    else Aim = c.at2 ? l3(c.at, c.at2, pp) : c.at.slice();
    const d = Aim.map((v, k) => v - E[k]), L = Math.hypot(...d), pu = (c.push === undefined ? 0.15 : c.push) * pp; if (L > 0.6) E = E.map((v, k) => v + d[k] / L * Math.min(pu, L - 0.5));
    return [E, Aim]; }
  function pov47(c, s, i, u, dur, p, t, castPos) { let [E, Aim] = tgt47(c, s, castPos, p);
    let cu = u, pc = null, ps = null;
    if (s.cams) { const n = s.cams.length, f = clamp(u / dur, 0, 0.9999) * n, kk = Math.floor(f); cu = (f - kk) * dur / n; if (kk > 0) { pc = s.cams[kk - 1]; ps = s; } }
    if (!pc && i > 0) { ps = S[i - 1]; pc = ps.cams ? ps.cams[ps.cams.length - 1] : ps.cam; }
    whip47 = 0;
    if (pc && pc.pov && cu < 0.22) { const [E0, A0] = tgt47(pc.pov, ps, null, 1); if (Math.hypot(E0[0] - E[0], E0[1] - E[1], E0[2] - E[2]) < 4) { const w = smooth(cu / 0.22);
        const d0 = A0.map((v, k) => v - E0[k]), d1 = Aim.map((v, k) => v - E[k]), n0 = Math.hypot(...d0), n1 = Math.hypot(...d1);
        const dir = d0.map((v, k) => v / n0 * (1 - w) + d1[k] / n1 * w); E = E0.map((v, k) => v + (E[k] - v) * w); Aim = E.map((v, k) => v + dir[k] * 3); whip47 = 1 - w; } }
    const bob = c.walk ? Math.abs(Math.sin(u * 7.5)) * 0.05 : Math.sin(t * 1.7) * 0.006; E[1] += bob; Aim[1] += bob * 0.6; Aim[0] += Math.sin(t * 0.9) * 0.01;
    return [E, Aim]; }
