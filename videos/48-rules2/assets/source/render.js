    // ---- Video 47: Ich-Perspektive, Handy, Spion, Tür, Blitze, Overlays ----
    { const cm = c.m2 || s.m, pv = !!c.pov, peepOn = !!(c.peep || s.peep);
      if (!fp47.parent) { scene.add(camera); camera.add(fp47); }
      const fpo = c.fpUp !== undefined ? Object.assign({}, s.fp || {}, { up: c.fpUp }) : s.fp;
      fp47.visible = pv && !!fpo && !peepOn; fpGlow47.intensity = 0;
      if (fp47.visible) { phScr47.userData.set(fpo.k || "lock0"); let up = fpo.up || 0; if (Array.isArray(up)) up = up[0] + (up[1] - up[0]) * smooth((u - up[2]) / up[3]);
        const gv = fpo.give ? smooth(u / 0.5) : 0, arm = fp47.userData.arm;
        const lo = [0.19, -0.46, -0.5], hi = [0.03, -0.11, -0.36], gp = [-0.02, -0.06, -0.62];
        const pos = lo.map((v, k) => v + (hi[k] - v) * up).map((v, k) => v + (gp[k] - v) * gv);
        const wk = c.pov.walk ? Math.abs(Math.sin(u * 7.5)) * 0.012 : 0;
        arm.position.set(pos[0] + Math.sin(t * 1.3) * 0.004, pos[1] + Math.sin(t * 1.1) * 0.004 + wk, pos[2]);
        arm.rotation.set(-0.7 * (1 - up) - 0.06 * up, -0.3 * (1 - up) + 0.03 * up - gv * 0.4, 0.22 * (1 - up) + 0.04 * up);
        if (BUZZ47.some((b) => t >= b && t < b + 0.55)) { arm.position.x += Math.sin(t * 170) * 0.0035; arm.rotation.z += Math.sin(t * 140) * 0.03; }
        fpGlow47.intensity = (cm === "clo" || cm === "khDark") ? 0.8 + up * 1.4 : 0; }
      kph47.visible = false; kphL47.intensity = 0;
      if (s.kph) { const [key, who, md, sc] = s.kph; const ch = A[who]; if (ch && ch.root.visible) { kScr47.userData.set(key); ch.root.updateMatrixWorld(true);
        const hv = ch.head.getWorldPosition(new THREE.Vector3()); const dx = P[0] - hv.x, dz = P[2] - hv.z, dl = Math.hypot(dx, dz) || 1;
        kph47.visible = true; kph47.position.set(hv.x + dx / dl * 0.62, hv.y - 0.45, hv.z + dz / dl * 0.62); kph47.scale.setScalar(sc || 0.55);
        if (md === "show") kph47.lookAt(P[0], P[1], P[2]); else { kph47.rotation.set(-0.55, ch.root.rotation.y + Math.PI, 0, "YXZ"); }
        kphL47.position.set(hv.x + (P[0] - hv.x) * 0.15, hv.y + 0.5, hv.z + (P[2] - hv.z) * 0.15); kphL47.intensity = (cm === "clo" || cm === "khDark" || cm === "cityN") ? 4 : 1.5; } }
      const gkc = s.glowK ? A[s.glowK === 1 ? "kevin" : s.glowK] : null; if (gkc && gkc.root.visible) { gkc.root.updateMatrixWorld(true); const hp = gkc.root.localToWorld(tmpV.set(0, 1.6, 0.9)); kphL47.position.copy(hp); kphL47.intensity = 3.2; }
      PEEP47.style.display = peepOn ? "block" : "none";
      { let nn = 0, on = 0; NOTES47.forEach(([a, b, n]) => { if (t >= a && t < b) { nn = n; on = a; } });
        if (nn) { NOTE47.style.display = "block"; if (NOTE47.dataset.n !== String(nn)) { NOTE47.dataset.n = String(nn); NOTE47.querySelector(".nr").textContent = "RULE " + nn; NOTE47.querySelector(".nt").textContent = RULES47[nn - 1]; NOTE47.classList.toggle("red", nn === 4); NOTE47.classList.toggle("msg", nn === 7); NOTE47.querySelector(".nh span").textContent = nn === 7 ? "\u25CF MESSAGES" : "\u25CF UNKNOWN NUMBER"; if (nn === 7) NOTE47.querySelector(".nr").textContent = "KEVIN"; }
          const q = clamp((t - on) / 0.28, 0, 1); NOTE47.style.transform = `translateY(${(1 - outBack(q)) * -260}px)`; } else NOTE47.style.display = "none"; }
      PART47.style.display = t > 0.2 && t < 4.4 ? "block" : "none";
      { const q = clamp((t - CHOICE47) / 0.45, 0, 1); CHO47.style.display = q > 0 ? "flex" : "none"; if (q > 0) { CHO47.style.opacity = q; CHO47.querySelector(".cc").style.transform = `scale(${0.7 + 0.3 * outBack(q)})`; } }
      // Tür, Knauf, Klopfen, Schrank
      KHL.door.rotation.y = s.door47 ? (s.door47.length > 2 ? s.door47[0] + (s.door47[1] - s.door47[0]) * smooth((u - s.door47[2]) / s.door47[3]) : s.door47[0]) : 0;
      KHL.doorL.intensity = KHL.door.rotation.y < -0.2 ? 16 : 0; KHL.door.position.z = -5.1; if (KNOCK47.some((k) => t >= k && t < k + 0.14)) KHL.door.position.z = -5.1 + Math.sin(t * 120) * 0.012;
      KHL.knob.rotation.z = c.knob47 ? Math.sin(t * 26) * 0.45 : 0;
      const rat = s.rattle47 !== undefined && u >= s.rattle47; KHL.cKnob.rotation.x = rat ? Math.sin(t * 34) * 0.6 : 0; KHL.cKnobIn.rotation.x = KHL.cKnob.rotation.x; KHL.cKnobIn.position.y = 1.45 + (rat ? Math.sin(t * 34) * 0.01 : 0);
      { const kq = s.kick48 === undefined ? 0 : s.kick48 < 0 ? 1 : smooth((u - s.kick48) / 0.22); KHL.slats.forEach((d, k) => { const sd = k === 0 ? -1 : 1; d.position.set(0.03 - kq * 1.5 + (rat ? Math.sin(t * 47 + k) * 0.008 : 0), 0, sd * (0.5 + kq * 0.7)); d.rotation.set(0, sd * kq * 1.45, sd * kq * 0.12); }); }
      hStreaks48.forEach((st) => { const q = (t * st.userData.sp + st.userData.o) % 1; st.position.y = 4.2 - q * 4.4; });
      KHL.streaks.forEach((st) => { const q = (t * st.userData.sp + st.userData.o) % 1; st.position.y = 3.05 - q * 1.6; });
      podium47.visible = !!s.podium; if (s.podium) podium47.position.set(s.podium[0], 0, s.podium[1]);
      dogHat47.visible = false; if (s.dogHat && D45[s.dogHat].visible) { const hd = D45[s.dogHat].userData.hd; hd.updateMatrixWorld(true); hd.getWorldPosition(tmpV); dogHat47.visible = true; dogHat47.position.set(tmpV.x, tmpV.y + 0.36, tmpV.z); dogHat47.rotation.set(0, Math.sin(t * 2) * 0.1, 0.12); }
      let fk = 0; FLASH47.forEach((f) => { const d = t - f; if (d >= 0 && d < 0.45) fk = Math.max(fk, d < 0.07 || (d > 0.14 && d < 0.2) ? 1 : 0.25 * (1 - d / 0.45)); });
      KHL.flash.intensity = fk * 220; KHL.win.material.color.set(fk > 0.5 ? 0xDDE8FF : 0x15203A); if (fk && cm === "porch") hemi.intensity += fk * 1.6;
      if (fk && cm === "clo") hemi.intensity += fk * 0.5; if (fk && (cm === "cityN" || cm === "hospN")) hemi.intensity += fk * 1.4; if (fk && cm === "hosp47") hL48.intensity += fk * 160;
      GRADE47 = (s.grade || (cm === "clo" ? "saturate(0.7) contrast(1.1) brightness(1.05)" : cm === "khDark" ? "saturate(0.8) contrast(1.05)" : (cm === "porch" || cm === "hospN") ? "saturate(0.85) contrast(1.08)" : cm === "cityN" ? "saturate(0.8) contrast(1.1) brightness(0.92)" : cm === "hosp47" ? "saturate(1.05)" : cm === "kh" ? "saturate(1.08)" : ""))
        + (whip47 > 0.05 ? ` blur(${(whip47 * 7).toFixed(1)}px)` : "") + (t >= CHOICE47 ? ` blur(${(9 * clamp((t - CHOICE47) / 0.45, 0, 1)).toFixed(1)}px) brightness(${(1 - 0.5 * clamp((t - CHOICE47) / 0.45, 0, 1)).toFixed(2)})` : "");
    }
