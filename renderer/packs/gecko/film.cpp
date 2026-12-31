// Leopard gecko (Eublepharis macularius) caudal autotomy, CPG thrashing and cartilage regeneration.
// 12 registered slots (1..12). Uses drawing.hpp helpers; no main().

namespace gecko_pack {

static void rock_bg(double camx, double camy, double camz) {
  sv();
  cam(camx, camy, camz);
  // Warm dusk desert sky bands
  rect(-600, -900, 2400, 3800, 0xf6c98e);
  rect(-600, -900, 2400, 1280, 0xe8a472, .58);
  rect(-600, -900, 2400, 760, 0x9c7288, .42);
  // Low dusk sun
  circ(800, 340, 148, 0xffe09c, .55);
  circ(800, 340, 108, 0xfff0be, .92);
  // Distant sandstone mesas
  int mesa_cols[] = {0xc28973, 0xa86f5e, 0x87584c};
  for (int m = 0; m < 3; m++) {
    M(-650, 1450);
    double base = 690 + m * 135;
    for (int x = -650; x <= 1900; x += 28) {
      double ridge = 56 * sin(x * .0045 + m * 1.9) + 22 * cos(x * .014 + m * 3.1);
      P(x, base + ridge);
    }
    P(1900, 2400);
    P(-650, 2400);
    Z();
    fill(mesa_cols[m]);
  }
  // Dry grass tufts swaying gently with T
  Random rg(41);
  for (int i = 0; i < 14; i++) {
    double gx = rg(-120, 1260), gy = rg(980, 1260);
    double sway = 10 * sin(T * 1.7 + i * .9);
    for (int b = -2; b <= 2; b++) {
      M(gx + b * 5, gy);
      C(gx + b * 10 + sway * .5, gy - 36, gx + b * 16 + sway, gy - 72, gx + b * 22 + sway, gy - 92);
      stroke(i % 2 ? 0x9b8447 : 0x7c6f3b, 3.2, .72);
    }
  }
  // Main sandstone ledge where the gecko moves (safe above subtitle band y~1354)
  M(-620, 1075);
  C(-160, 1040, 220, 1020, 560, 1030);
  C(860, 1040, 1200, 1005, 1860, 1060);
  P(1860, 2500);
  P(-620, 2500);
  Z();
  out(0xd4a46a, 0x4b3326, 6);
  // Ledge highlight & stratified cracks
  M(-580, 1082);
  C(-140, 1052, 230, 1032, 560, 1042);
  C(860, 1050, 1200, 1018, 1820, 1072);
  stroke(0xf0cd93, 14, .52);
  Random rr(107);
  for (int k = 0; k < 34; k++) {
    double px = rr(-240, 1380), py = rr(1065, 1780);
    dot(px, py, rr(14, 72), rr(5, 16), k % 2 ? 0xb5814d : 0x8f603a, .45, rr(-.2, .2));
  }
  // Left rock crevice shelter
  M(-240, 740);
  C(-100, 750, 25, 820, 48, 1045);
  P(-260, 1065);
  Z();
  out(0x7c553e, 0x3b261c, 5);
  M(-180, 880);
  C(-90, 885, -18, 935, -4, 1042);
  P(-190, 1050);
  Z();
  fill(0x2a1d19, .92);
  rs();
}

static void draw_leg(double x, double y, double ang, double flip) {
  sv();
  tr(x, y);
  rot(ang);
  M(0, 0);
  P(22 * flip, 28);
  P(42 * flip, 48);
  sp(0x3a281c, 18);
  stroke(0xe4b963, 11);
  // Toes
  for (int t = -1; t <= 1; t++) {
    ln(42 * flip, 48, (54 + t * 6) * flip, 55 + abs(t) * 2, 0x3a281c, 4.5);
  }
  rs();
}

// Draw detached or attached tail segment starting at (0,0) extending right (+x)
static void draw_tail_body(double len, double bend, double wag, bool regrown) {
  int segs = 12;
  double xs[13], ys[13], ws[13];
  double px = 0, py = 0;
  for (int i = 0; i <= segs; i++) {
    double f = double(i) / segs;
    double a = bend * f + wag * sin(f * 3.8 + T * 14.0) * f;
    if (i > 0) {
      px += (len / segs) * cos(a);
      py += (len / segs) * sin(a);
    }
    xs[i] = px;
    ys[i] = py;
    // Leopard gecko has a plump segmented tail; regenerated tail is shorter, smoother, bulbous
    ws[i] = regrown ? (20 * sin(f * pi) + 12 * (1 - f)) : (24 * sin(f * pi * .88) + 11 * (1 - f * .7));
  }
  // Upper contour
  M(xs[0], ys[0] - ws[0] * .75);
  for (int i = 1; i <= segs; i++) P(xs[i], ys[i] - ws[i] * .75);
  for (int i = segs; i >= 0; i--) P(xs[i], ys[i] + ws[i] * .75);
  Z();
  out(regrown ? 0xcfa46e : 0xe8bc62, 0x3a281c, 4.5);
  // Leopard spots or smooth regrown speckles
  for (int i = 1; i < segs; i++) {
    if (regrown) {
      dot(xs[i], ys[i] + ((i % 2) ? 4 : -4), 4.5, 3.5, 0x6c4c34, .65);
    } else {
      if (i % 2 == 1) dot(xs[i], ys[i], ws[i] * .45, ws[i] * .55, 0x452d20, .86);
      dot(xs[i] + 5, ys[i] - ws[i] * .3, 5.5, 4.2, 0x382218, .82);
    }
  }
}

// Draw gecko body facing left (head at -x, tail root at +x)
static void draw_gecko(double x, double y, double dir, double head_ang, double walk_phase,
                       bool has_tail, double tail_bend, double tail_wag, bool regrown_tail,
                       bool healed_stump) {
  sv();
  tr(x, y);
  scl(dir, 1);
  double breath = 1.0 + .028 * sin(T * 3.4);
  // Back legs
  draw_leg(-75, 10, .18 * sin(walk_phase), -1);
  draw_leg(78, 12, -.18 * sin(walk_phase), 1);
  // Tail if attached
  if (has_tail) {
    sv();
    tr(118, 2);
    draw_tail_body(regrown_tail ? 132 : 210, tail_bend, tail_wag, regrown_tail);
    rs();
  } else {
    // Stump at fracture site
    oval(120, 2, 11, 14);
    out(healed_stump ? 0xc29558 : 0xb84a45, 0x3a281c, 3.5);
  }
  // Torso
  sv();
  scl(1, breath);
  M(-128, -4);
  C(-85, -42, 45, -44, 120, -14);
  C(128, -4, 128, 12, 118, 18);
  C(48, 36, -78, 34, -126, 12);
  Z();
  out(0xebb958, 0x3a281c, 5);
  // Belly pale stripe
  M(-110, 12);
  C(-40, 28, 55, 28, 108, 14);
  stroke(0xf8e2a6, 9, .8);
  // Characteristic dark leopard spots on back
  double spx[] = {-88, -56, -24, 8, 42, 74, 96, -40, 22, 62};
  double spy[] = {-12, -20, -10, -22, -14, -18, -6, 2, -2, 3};
  for (int i = 0; i < 10; i++) {
    dot(spx[i], spy[i], 9.5 + (i % 3) * 2.5, 6.5 + (i % 2) * 2, 0x3e281d, .86, .2 * (i % 3 - 1));
  }
  rs();
  // Front legs
  draw_leg(-68, 14, -.18 * sin(walk_phase), -1);
  draw_leg(72, 14, .18 * sin(walk_phase), 1);
  // Head (facing left)
  sv();
  tr(-130, -6);
  rot(head_ang);
  M(10, -22);
  C(-26, -34, -76, -22, -96, 2);
  C(-80, 20, -22, 24, 14, 14);
  Z();
  out(0xf0c264, 0x3a281c, 4.8);
  // Head spots
  dot(-22, -14, 7, 5, 0x452b1f, .82);
  dot(-48, -8, 6, 4.5, 0x452b1f, .82);
  // Eye with eyelid
  oval(-40, -12, 13, 12);
  out(0xd6a64c, 0x261a14, 3);
  oval(-41, -12, 4.2, 9.5);
  fill(0x181312);
  circ(-44, -15, 2.5, 0xfff8e2);
  if (fmod(T + .6, 4.8) < .12) ln(-53, -12, -27, -12, 0xd4a44d, 9);
  // Smile line & nostril
  M(-92, 4);
  C(-68, 10, -40, 10, -18, 6);
  stroke(0x4a3122, 2.6, .8);
  circ(-80, -3, 2.4, 0x4a3122);
  rs();
  rs();
}

static void draw_predator_claw(double x, double y, double reach) {
  sv();
  tr(x, y);
  rot(-.28 + .22 * reach);
  // Shadow of swooping bird/predator talon
  M(260, -280);
  C(160, -160, 75, -75, 10, -10);
  sp(0x281c18, 48);
  stroke(0x523b31, 36);
  for (int i = -1; i <= 1; i++) {
    M(12, -8 + i * 10);
    C(-22, 12 + i * 14, -46, 36 + i * 12, -56, 56 + i * 8);
    sp(0x1d1411, 14);
    stroke(0x8c735a, 7);
  }
  rs();
}

static void draw_diagram_panel(const char* kind) {
  // Clean educational inset centered above subtitle safe zone (y=360..1120)
  sv();
  rect(86, 330, 908, 760, 0xfff6e0, .94);
  M(86, 330); P(994, 330); P(994, 1090); P(86, 1090); Z();
  stroke(0x4a3425, 6);

  if (kind[0] == 'f') {
    // Slot 4: Fracture plane + blood vessel sphincter constriction
    double split = step(.28, .78);
    double gap = 115 * split;
    // Left half (body side vertebra + constricted artery)
    sv(); tr(480 - gap * .45, 710);
    M(-320, -145); P(0, -145); P(0, 145); P(-320, 145); Z();
    out(0xe8bd66, 0x452f21, 5);
    // Bone vertebra block
    rect(-290, -58, 280, 116, 0xf2ead3);
    M(-290, -58); P(-10, -58); P(-10, 58); P(-290, 58); Z();
    stroke(0x5f4e3c, 4);
    // Blood vessel with sphincter clamping shut
    double pinch = 1.0 - .82 * split;
    M(-290, 86); C(-140, 86, -65, 86, -12, 86);
    stroke(0xc8473e, 18 * pinch + 3);
    // Sphincter ring
    oval(-24, 86, 10, 22 - 10 * split);
    out(0x8e2c26, 0x3b1815, 3);
    rs();

    // Right half (detaching tail vertebra)
    sv(); tr(480 + gap * .65, 710);
    M(0, -140); P(310, -110); P(310, 110); P(0, 140); Z();
    out(0xe4b65c, 0x452f21, 5);
    rect(12, -55, 270, 110, 0xf2ead3);
    M(12, -55); P(282, -55); P(282, 55); P(12, 55); Z();
    stroke(0x5f4e3c, 4);
    M(14, 86); P(280, 80);
    stroke(0xc8473e, 12, 1.0 - .5 * split);
    rs();

    // Highlight dashed fracture plane
    for (int y = 510; y <= 910; y += 28) {
      ln(480 + gap * .1, y, 480 + gap * .1, y + 14, 0xd45b2c, 6);
    }
  } else if (kind[0] == 'n') {
    // Slot 7: Detached tail spinal cord CPG alternating pulses
    double cyc = fmod(T * 2.2, 1.0);
    double bend = .36 * sin(T * 8.5);
    sv(); tr(230, 710);
    // Tail cross-section outline
    M(0, -120); C(210, -110 + 90 * bend, 450, -75 - 110 * bend, 640, -15 + 80 * bend);
    C(450, 75 - 110 * bend, 210, 110 + 90 * bend, 0, 120); Z();
    out(0xebd08c, 0x452f21, 5);
    // Local spinal cord tube
    M(24, 0); C(210, 75 * bend, 440, -90 * bend, 595, 55 * bend);
    stroke(0x3a6a7d, 22);
    // Alternating muscle contraction glow (top vs bottom)
    double top_act = sat(sin(T * 8.5));
    double bot_act = sat(-sin(T * 8.5));
    oval(270, -56 + 40 * bend, 150, 28, .12 * bend);
    fill(0xe05d3a, .25 + .6 * top_act);
    oval(270, 56 + 40 * bend, 150, 28, .12 * bend);
    fill(0xe05d3a, .25 + .6 * bot_act);
    // Travelling nerve impulse sparks along CPG
    for (int p = 0; p < 3; p++) {
      double f = fmod(cyc + p * .33, 1.0);
      double sx = 40 + 520 * f;
      double sy = 55 * bend * sin(f * pi * 1.5);
      circ(sx, sy, 16, 0xffd24c, .92);
      circ(sx, sy, 8, 0xfffce0, 1.0);
    }
    rs();
  } else {
    // Slot 11: Regeneration — continuous cartilage tube replacing segmented vertebrae
    double grow = step(.15, .88);
    sv(); tr(200, 710);
    // Original bony stump (left)
    M(0, -120); P(240, -110); P(240, 110); P(0, 120); Z();
    out(0xe8bc62, 0x452f21, 5);
    for (int b = 0; b < 3; b++) {
      rect(24 + b * 70, -48, 56, 96, 0xf2ead3);
      M(24 + b * 70, -48); P(80 + b * 70, -48); P(80 + b * 70, 48); P(24 + b * 70, 48); Z();
      stroke(0x5f4e3c, 3.5);
    }
    // Regrowing tail bud + continuous cartilage rod (right)
    double len = 90 + 340 * grow;
    M(240, -102);
    C(240 + len * .6, -86, 240 + len, -44, 240 + len, 0);
    C(240 + len, 44, 240 + len * .6, 86, 240, 102); Z();
    out(0xcfa46e, 0x452f21, 5);
    // Smooth unsegmented cartilage tube (teal-blue)
    M(242, -34);
    C(240 + len * .65, -28, 240 + len * .88, -14, 240 + len * .9, 0);
    C(240 + len * .88, 14, 240 + len * .65, 28, 242, 34); Z();
    out(0x7db3b0, 0x2c5c5a, 4);
    rs();
  }
  rs();
}

}  // namespace gecko_pack

void draw() {
  using namespace gecko_pack;
  int s = max(1, min(12, sc));
  double z_from[] = {.78, .92, .80, .86, .95, 1.05, .88, .78, 1.18, 1.20, .88, .82};
  double z_to[]   = {.88, 1.04, .92, .90, .90, 1.08, .92, .82, 1.24, 1.24, .92, .78};
  double cx = 540 + 18 * sin(.2 * T);
  double cy = 875;
  double cz = mix(z_from[s - 1], z_to[s - 1], e(U));

  if (s == 1) {
    // Wide: basking on sandstone ledge
    rock_bg(cx, cy, cz);
    sv(); cam(cx, cy, cz);
    double gx = mix(640, 520, step(0, 1));
    draw_gecko(gx, 982, 1, .06 * sin(T * 1.4), T * 3.2, true, .06, .03, false, false);
    rs();
  } else if (s == 2) {
    // Medium: alert posture, tail arched
    rock_bg(cx, cy, cz);
    sv(); cam(cx, cy, cz);
    // Passing predator shadow
    oval(mix(1240, 180, step(.05, .85)), 1030, 190, 42);
    fill(0x2d1e18, .28);
    draw_gecko(520, 982, 1, -.22 * step(.15, .6), 0, true, -.28 * step(.2, .7), .06, false, false);
    rs();
  } else if (s == 3) {
    // Wide: predator strikes toward the tail
    rock_bg(cx, cy, cz);
    sv(); cam(cx, cy, cz);
    double strike = step(.22, .72);
    draw_gecko(500, 982, 1, -.28, 0, true, -.18, .08, false, false);
    draw_predator_claw(mix(1060, 720, strike), mix(520, 935, strike), strike);
    rs();
  } else if (s == 4) {
    // Diagram: vertebral fracture plane & sphincter
    rock_bg(540, 880, .82);
    draw_diagram_panel("fracture");
  } else if (s == 5) {
    // Medium: tail detaches, gecko dashes left
    rock_bg(cx, cy, cz);
    sv(); cam(cx, cy, cz);
    double dash = step(.18, .92);
    draw_gecko(mix(500, 85, dash), 982, 1, -.08, T * 18, false, 0, 0, false, false);
    // Detached tail remains and begins thrashing
    sv();
    tr(620 + 25 * sin(T * 10) * dash, 984 - 18 * abs(sin(T * 9)) * dash);
    rot(.22 * sin(T * 12) * dash);
    draw_tail_body(210, .1, .35 * dash, false);
    rs();
    rs();
  } else if (s == 6) {
    // Medium: detached tail thrashing & flipping ~3cm off rock
    rock_bg(660, 930, cz);
    sv(); cam(660, 930, cz);
    double hop = abs(sin(T * 6.8));
    double tx = 650 + 55 * sin(T * 4.2);
    double ty = 982 - 78 * hop;
    dot(tx + 90, 1020, 110, 16, 0x3b261b, .28 * (1 - .4 * hop));
    sv(); tr(tx, ty); rot(.48 * sin(T * 9.5));
    draw_tail_body(210, .25 * sin(T * 6), .42, false);
    rs();
    rs();
  } else if (s == 7) {
    // Diagram: spinal cord CPG alternating pulses
    rock_bg(540, 880, .82);
    draw_diagram_panel("nerve");
  } else if (s == 8) {
    // Wide: predator focused on jumping tail while gecko hides in left crevice
    rock_bg(cx, cy, cz);
    sv(); cam(cx, cy, cz);
    double hide = step(.1, .75);
    draw_gecko(mix(200, -10, hide), 988, 1, .12, T * 10, false, 0, 0, false, true);
    // Jumping tail on right + predator talon chasing it
    double hop = abs(sin(T * 6.2));
    sv(); tr(690 + 38 * sin(T * 4.5), 982 - 64 * hop); rot(.38 * sin(T * 8.5));
    draw_tail_body(210, .2, .35, false);
    rs();
    draw_predator_claw(790 + 24 * sin(T * 3.5), 885 - 20 * hop, .85);
    rs();
  } else if (s == 9) {
    // Detail: detached tail slows down and stops as ATP depletes
    rock_bg(720, 960, cz);
    sv(); cam(720, 960, cz);
    double decay = 1.0 - step(.12, .88);
    sv(); tr(640, 992 - 18 * decay * abs(sin(T * 5)));
    rot(.16 * decay * sin(T * 6));
    draw_tail_body(210, .08 * decay, .28 * decay, false);
    rs();
    rs();
  } else if (s == 10) {
    // Detail: healed stump on gecko near crevice
    rock_bg(450, 955, cz);
    sv(); cam(450, 955, cz);
    draw_gecko(340, 982, 1, .05 * sin(T), 0, false, 0, 0, false, true);
    // Subtle sealing highlight ring on stump
    circ(460, 984, 16 + 4 * sin(T * 3), 0xf6d88b, .28);
    rs();
  } else if (s == 11) {
    // Diagram: cartilage tube regeneration
    rock_bg(540, 880, .82);
    draw_diagram_panel("regen");
  } else {
    // Slot 12 (Wide): gecko returns to dusk ledge with shorter smooth regrown tail
    rock_bg(cx, cy, cz);
    sv(); cam(cx, cy, cz);
    double gx = mix(320, 520, step(.05, .95));
    draw_gecko(gx, 982, -1, .04 * sin(T * 1.3), T * 3.0, true, .04, .02, true, true);
    rs();
  }
}
