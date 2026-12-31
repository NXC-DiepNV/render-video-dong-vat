// Burmese python (Python bivittatus) shedding skin and ambush constriction.
// 12 registered slots (1..12). Uses drawing.hpp helpers; no main().

namespace snake_pack {

static void forest_bg(double camx, double camy, double camz) {
  sv();
  cam(camx, camy, camz);
  // Humid forest canopy backdrop
  rect(-600, -900, 2400, 3800, 0x3f6454);
  rect(-600, -900, 2400, 1450, 0x5c856b, .65);
  // Soft filtered sunbeams swaying gently with T
  for (int i = 0; i < 4; i++) {
    double bx = 120 + i * 280 + 18 * sin(T * .6 + i);
    M(bx - 65, -700); P(bx + 55, -700); P(bx + 210, 1450); P(bx + 40, 1450); Z();
    fill(0xeef5c4, .11);
  }
  // Distant tree trunks
  int trunks[] = {-120, 210, 860, 1180};
  for (int i = 0; i < 4; i++) {
    double tx = trunks[i];
    M(tx, 1400); C(tx - 18, 700, tx + 22, 100, tx - 8, -700);
    stroke(i % 2 ? 0x2f483d : 0x3b5848, 88 - i * 8, .75);
  }
  // Forest floor moss & leaf litter (safe above subtitle band y~1354)
  M(-620, 1060);
  C(-140, 1025, 280, 1040, 580, 1030);
  C(900, 1020, 1260, 1048, 1880, 1030);
  P(1880, 2500); P(-620, 2500); Z();
  out(0x526e44, 0x233322, 6);
  // Fallen leaves & moss patches
  Random rf(73);
  for (int i = 0; i < 46; i++) {
    double lx = rf(-220, 1340), ly = rf(1055, 1740);
    dot(lx, ly, rf(14, 42), rf(5, 13), i % 3 == 0 ? 0x8b6a3b : (i % 2 ? 0x6f8748 : 0x435b38), .7, rf(-.5, .5));
  }
  // Mossy rock on right (used for rubbing snout during shedding)
  M(690, 1045);
  C(725, 920, 865, 895, 985, 945);
  C(1045, 972, 1075, 1015, 1080, 1055); Z();
  out(0x7c8273, 0x2d332a, 5);
  M(735, 950); C(820, 912, 925, 920, 995, 960);
  stroke(0x6e9152, 16, .75);
  // Large root arch on left (ambush shelter)
  M(-240, 820); C(-80, 840, 55, 915, 105, 1055);
  sp(0x28211a, 58); stroke(0x664932, 44);
  rs();
}

// Draw python body along a smooth sinusoidal spine from tail (left) to neck (right)
static void draw_python_body(double x0, double y0, double len, double amp, double freq,
                             double phase, double thick, bool dull_skin, bool coiled) {
  int n = 22;
  double xs[23], ys[23], ws[23];
  for (int i = 0; i <= n; i++) {
    double f = double(i) / n;
    if (coiled) {
      double ang = f * tau * 1.45 + phase;
      double r = mix(115, 38, f);
      xs[i] = x0 + r * cos(ang) * 1.45;
      ys[i] = y0 + r * sin(ang) * .48 - 18 * f;
    } else {
      xs[i] = x0 + len * f;
      ys[i] = y0 + amp * sin(f * freq + phase);
    }
    ws[i] = thick * (.38 + .62 * sin(f * pi * .92));
  }
  // Base body outline
  for (int i = 0; i < n; i++) {
    ln(xs[i], ys[i], xs[i + 1], ys[i + 1], 0x262018, ws[i] * 2 + 10);
  }
  int base_col = dull_skin ? 0xb7b39b : 0xd9b96f;
  int blotch_col = dull_skin ? 0x777465 : 0x5d3d24;
  int rim_col = dull_skin ? 0xd0cebc : 0xf4dfa2;
  for (int i = 0; i < n; i++) {
    ln(xs[i], ys[i], xs[i + 1], ys[i + 1], base_col, ws[i] * 2);
  }
  // Saddle-shaped python blotches
  for (int i = 2; i < n - 1; i += 2) {
    dot(xs[i], ys[i] - ws[i] * .12, ws[i] * .75, ws[i] * .58, rim_col, .85);
    dot(xs[i], ys[i] - ws[i] * .12, ws[i] * .56, ws[i] * .44, blotch_col, .92);
  }
}

static void draw_python_head(double x, double y, double ang, bool cloudy_eye,
                             double tongue, double jaw_open, double scale_f = 1.0) {
  sv();
  tr(x, y);
  rot(ang);
  scale(scale_f);
  // Lower jaw (opens when striking/swallowing)
  sv();
  rot(jaw_open * .42);
  M(-14, 6); C(20, 18, 62, 16, 82, 4); C(64, 24, 18, 28, -14, 16); Z();
  out(0xe5cfa0, 0x262018, 4);
  rs();
  // Upper head (spear-shaped pattern)
  M(-24, -18);
  C(12, -30, 62, -20, 90, -2);
  C(68, 12, 20, 14, -18, 10); Z();
  out(cloudy_eye ? 0xbab69e : 0xdcb96b, 0x262018, 4.5);
  // Dark spear crown marking
  M(-14, -10); P(38, -12); P(68, -3); P(24, 0); Z();
  fill(cloudy_eye ? 0x767465 : 0x5c3c23, .9);
  // Eye (opaque blue-white before shedding, clear amber-gold after)
  oval(36, -8, 11, 10);
  out(cloudy_eye ? 0xa5c3cf : 0xe39f3b, 0x1d1814, 2.8);
  if (cloudy_eye) {
    circ(36, -8, 6.5, 0xd8eaf0, .65);
  } else {
    oval(36, -8, 3.2, 8.2);
    fill(0x141210);
    circ(39, -11, 2.2, 0xfffce8);
  }
  // Nostril & heat-sensing labial pits
  circ(74, -6, 2.2, 0x262018);
  for (int p = 0; p < 3; p++) circ(56 + p * 8, 4, 1.8, 0x3b281a);
  // Forked tongue flicking out
  if (tongue > .02) {
    double tl = 64 * tongue;
    double wag = 10 * sin(T * 36.0) * tongue;
    M(86, 2); C(86 + tl * .55, 2 + wag * .4, 86 + tl * .85, 2 - wag * .5, 86 + tl, 2 + wag * .2);
    stroke(0xb8353a, 3.4);
    ln(86 + tl, 2 + wag * .2, 86 + tl + 18 * tongue, -9 + wag * .4, 0xb8353a, 2.6);
    ln(86 + tl, 2 + wag * .2, 86 + tl + 18 * tongue, 13 + wag * .4, 0xb8353a, 2.6);
  }
  rs();
}

static void draw_shed_sleeve(double x0, double y0, double len, double phase) {
  // Translucent inside-out shed skin left behind on mossy rock
  int n = 14;
  for (int i = 0; i < n; i++) {
    double f1 = double(i) / n, f2 = double(i + 1) / n;
    double x1 = x0 + len * f1, y1 = y0 + 18 * sin(f1 * 5.2 + phase);
    double x2 = x0 + len * f2, y2 = y0 + 18 * sin(f2 * 5.2 + phase);
    ln(x1, y1, x2, y2, 0xd9e1d8, 28, .48);
    ln(x1, y1, x2, y2, 0xf2f6ef, 18, .42);
  }
}

static void draw_mouse(double x, double y) {
  sv(); tr(x, y);
  // Tail
  M(24, 6); C(48, 8, 66, -4, 78, 4); stroke(0xb4847a, 3.5);
  // Body
  oval(0, 0, 28, 17); out(0x8e7c6d, 0x352c25, 3);
  // Ear & eye
  circ(-16, -12, 9, 0x9b8677); circ(-16, -12, 5, 0xc79a92);
  circ(-20, -3, 3, 0x1a1614);
  circ(-28, 2, 3, 0xd49690);
  rs();
}

static void draw_snake_diagram(const char* kind) {
  sv();
  rect(86, 330, 908, 760, 0xf5f4e4, .95);
  M(86, 330); P(994, 330); P(994, 1090); P(86, 1090); Z();
  stroke(0x2d4033, 6);

  if (kind[0] == 's') {
    // Slot 3: Epidermal shedding layers + lymphatic fluid separation
    double lift = step(.22, .82);
    // Dermis & new bright scales underneath
    rect(160, 740, 760, 210, 0xd9b96f);
    for (int i = 0; i < 8; i++) {
      oval(210 + i * 92, 740, 46, 22);
      out(0xe3c67d, 0x4b341f, 3);
    }
    // Lymphatic fluid glow separating old skin
    rect(160, 680 - 50 * lift, 760, 65 + 50 * lift, 0x8ad0db, .42 + .3 * lift);
    // Translucent old epidermal layer lifting upward
    sv(); tr(0, -68 * lift);
    M(160, 690);
    for (int i = 0; i <= 8; i++) {
      double px = 160 + i * 95;
      P(px, 675 + 14 * sin(i * 1.4));
    }
    P(920, 645); P(160, 645); Z();
    out(0xd9dfd4, 0x626c60, 4, .82);
    rs();
  } else if (kind[0] == 'j') {
    // Slot 8: Tongue flicking scent particles to Jacobson's organ (vomeronasal)
    double flick = sin(step(.05, .95) * pi);
    sv(); tr(230, 710);
    // Head cross-section
    M(-20, -135); C(190, -155, 450, -90, 560, -10);
    P(560, 35); C(430, 90, 170, 120, -20, 110); Z();
    out(0xe5d3a4, 0x3b3123, 5);
    // Brain + olfactory bulb
    oval(115, -55, 76, 44); out(0xe8a89a, 0x6b3a34, 3.5);
    // Jacobson's organ pocket in roof of mouth
    oval(335, -36, 42, 24); out(0x6bb0a6, 0x26544e, 3.5);
    // Nerve pathway to brain
    M(295, -42); C(240, -62, 210, -60, 185, -55);
    stroke(0xf0b840, 7);
    // Forked tongue moving between outside air and Jacobson's organ
    double tx = mix(560, 345, flick);
    double ty = mix(22, -16, flick);
    M(260, 50); C(370, 46, 430, ty + 18, tx, ty);
    stroke(0xc23b40, 10);
    // Scent particles
    for (int p = 0; p < 5; p++) {
      double px = mix(610 - p * 18, 340, flick);
      double py = mix(10 + 18 * sin(p * 2.0 + T * 4), -34, flick);
      circ(px, py, 8, 0x4ca6c8, .85);
    }
    rs();
  } else {
    // Slot 11: Kinetic skull & elastic ligament stretching lower jaw to swallow prey
    double stretch = step(.18, .82);
    sv(); tr(270, 710);
    // Upper skull
    M(0, -110); C(180, -125, 380, -80, 490, -20);
    C(370, -15, 190, -25, 0, -20); Z();
    out(0xf2ecd8, 0x4c4435, 4.5);
    // Quadrate bone pivoting downward
    double drop = 115 * stretch;
    ln(85, -40, 105, 30 + drop * .6, 0x7e6d54, 12);
    // Independent lower jaw halves swinging wide
    M(105, 30 + drop * .6); P(475, 45 + drop);
    stroke(0xf2ecd8, 22);
    M(105, 30 + drop * .6); P(475, 45 + drop);
    stroke(0x4c4435, 4);
    // Elastic chin ligament stretching (teal highlight)
    M(450, 42 + drop); C(485, 25 + drop * .5, 485, 10, 465, -8);
    stroke(0x52a69c, 8, .9);
    // Prey passing through widened jaw
    double px = mix(460, 220, stretch);
    oval(px, 12 + drop * .35, 96, 56);
    out(0x9a8472, 0x3b2f26, 4);
    rs();
  }
  rs();
}

}  // namespace snake_pack

void draw() {
  using namespace snake_pack;
  int s = max(1, min(12, sc));
  double z_from[] = {.78, 1.15, .86, .95, .82, .94, 1.16, .86, .80, .95, .86, .82};
  double z_to[]   = {.86, 1.24, .90, 1.04, .88, 1.00, 1.24, .90, .86, 1.04, .90, .78};
  double cx = 540 + 16 * sin(.18 * T);
  double cy = 875;
  double cz = mix(z_from[s - 1], z_to[s - 1], e(U));

  if (s == 1) {
    // Wide: slithering across forest floor toward rock
    forest_bg(cx, cy, cz);
    sv(); cam(cx, cy, cz);
    double x0 = mix(110, 260, step(0, 1));
    draw_python_body(x0, 995, 440, 28, 7.5, -T * 3.8, 28, false, false);
    draw_python_head(x0 + 440, 995 + 28 * sin(7.5 - T * 3.8), .05, false, .35 * g(fmod(T, 2.4), 1.1, .22), 0);
    rs();
  } else if (s == 2) {
    // Detail: cloudy blue-white eye before shedding
    forest_bg(680, 945, cz);
    sv(); cam(680, 945, cz);
    draw_python_body(240, 995, 410, 18, 6.0, .4, 30, true, false);
    draw_python_head(650, 990, -.04, true, 0, 0, 1.28);
    rs();
  } else if (s == 3) {
    // Diagram: epidermal layer separation
    forest_bg(540, 880, .82);
    draw_snake_diagram("skin");
  } else if (s == 4) {
    // Medium: rubbing snout against mossy rock
    forest_bg(650, 955, cz);
    sv(); cam(650, 955, cz);
    double rub = 18 * sin(T * 7.5);
    draw_python_body(210, 995, 455, 22, 6.5, .5, 28, true, false);
    draw_python_head(665 + rub, 972 + .35 * rub, -.12, true, 0, .06);
    rs();
  } else if (s == 5) {
    // Wide: peeling inside-out skin sleeve left behind on rock as python glides right
    forest_bg(cx, cy, cz);
    sv(); cam(cx, cy, cz);
    double move = step(.08, .92);
    draw_shed_sleeve(140, 998, 120 + 220 * move, .8);
    double x0 = mix(240, 410, move);
    draw_python_body(x0, 995, 430, 26, 7.2, -T * 3.4, 28, false, false);
    draw_python_head(x0 + 430, 995 + 26 * sin(7.2 - T * 3.4), -.04, false, 0, 0);
    rs();
  } else if (s == 6) {
    // Medium: bright fresh scales and clear eye
    forest_bg(cx, cy, cz);
    sv(); cam(cx, cy, cz);
    draw_shed_sleeve(720, 1005, 220, .8);
    double x0 = mix(220, 180, step(0, 1));
    draw_python_body(x0, 995, 430, 26, 7.0, -T * 2.8, 29, false, false);
    draw_python_head(x0 + 430, 995 + 26 * sin(7.0 - T * 2.8), -.05, false, .5 * g(fmod(T, 2.0), .8, .2), 0);
    rs();
  } else if (s == 7) {
    // Detail: tongue flicking to sample scent molecules
    forest_bg(680, 945, cz);
    sv(); cam(680, 945, cz);
    draw_python_body(240, 995, 405, 16, 5.5, .2, 30, false, false);
    double flick = g(fmod(T * 1.4, 1.5), .55, .22) + g(fmod(T * 1.4, 1.5), 1.05, .18);
    draw_python_head(645, 985, -.05, false, sat(flick), .04, 1.3);
    rs();
  } else if (s == 8) {
    // Diagram: Jacobson's organ scent pathway
    forest_bg(540, 880, .82);
    draw_snake_diagram("jacobson");
  } else if (s == 9) {
    // Wide: S-coil ambush by root, mouse enters from right
    forest_bg(cx, cy, cz);
    sv(); cam(cx, cy, cz);
    draw_python_body(260, 995, 260, 34, 8.0, .4, 29, false, true);
    draw_python_head(415, 962, -.08, false, .45 * g(fmod(T, 1.8), .6, .18), 0);
    draw_mouse(mix(980, 740, step(.1, .9)), 1005 - 5 * abs(sin(T * 11)));
    rs();
  } else if (s == 10) {
    // Medium: strike and constrict
    forest_bg(600, 955, cz);
    sv(); cam(600, 955, cz);
    double strike = step(.14, .44);
    double coil = step(.44, .90);
    double mx = mix(740, 640, coil);
    draw_mouse(mx, 1002);
    draw_python_body(mix(360, 620, coil), 995, 320, 30, 8.0, T * 2.0, 29, false, coil > .35);
    draw_python_head(mix(440, 670, strike), mix(960, 988, strike), .08 * strike, false, 0, .55 * strike * (1 - coil));
    rs();
  } else if (s == 11) {
    // Diagram: flexible lower jaw & elastic ligament
    forest_bg(540, 880, .82);
    draw_snake_diagram("jaw");
  } else {
    // Slot 12 (Wide): resting quietly by root arch, closing the forest loop
    forest_bg(cx, cy, cz);
    sv(); cam(cx, cy, cz);
    draw_python_body(290, 998, 280, 24, 6.5, .2, 31, false, true);
    draw_python_head(425, 976, .04 * sin(T), false, 0, 0);
    rs();
  }
}
