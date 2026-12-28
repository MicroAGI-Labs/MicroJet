// Published figures of a Boeing ("figures" in published.json, from specs.py) flown with the measuring tools of sweep.inc: [what, t, a, b, c, wanted, tolerance, source]; called by type-run
namespace sweep {
static double rollOut(double kg, int notch, double brake) { const Det& d = dets()[(size_t)notch]; const Land o = land({fm("%.1f t", kg / 1000), kg, -1}, d, true, brake, 0); return o.ok ? o.roll : kNan; }
static double liftOff(double kg, int notch) {
    Craft s; s.ground(kg, 100 + notch, -1); s.what = "lift-off"; s.set("controls/parking-brake", 0); s.tla(1); s.run(1); const double vr = s.g("spd/vr"); Pilot p{s}; double th = kNan; bool r = false;
    s.until(90, [&] { if (s.g("vel/cas-kt") < vr && !r) p.centre(90); else { r = true; if (anyMain(s)) th = s.g("att/pitch-deg"); p.centre(90); p.attitude(14.5); } return r && !anyMain(s) && s.g("pos/ra-ft") > 5; }); return th;
}
static double buffetG(double kg, double ft, double M) {                                                    // as in cruise(): pulled slowly until the first shaking
    Craft s; const Wt w{fm("%.1f t", kg / 1000), kg, -1}; start(s, w, ft, casAt(M, ft), dets()[0], false, true); s.manual = false; Fly f(s, true); f.path(-1, 0); s.run(.2); double st = s.g("controls/pitch"), n = kNan;
    s.until(25, [&] { st = std::min(1.0, st + .05 / 120); s.set("controls/pitch", st); f.wings(); if (s.g("air/buffet") <= .02) return false; const double m = s.g("vel/mach"); n = s.g("air/cl") * .7 * isaPressure(ft * kFt) * m * m * (double)g_ty.fdm["aero"]["s"] / (kg * kG); return true; }); return n;
}
static void figures() {
    for (auto& q : g_ty.pub["figures"]) {
        const std::string k = q[0], src = q[7]; const double t = q[1], a = q[2], b = q[3], c = q[4], want = q[5], tl = q[6], kg = t * 1000; const Wt w{fm("%.1f t", t), kg, -1}; double v = kNan; const char* u = "-"; std::string n;
        auto nm = [&](int d) { return dets()[(size_t)d].n; };
        if (k == "vr" || k == "v2") { Craft s; s.ground(kg, 100 + (int)a, -1); s.run(1); v = s.g(k == "vr" ? "spd/vr" : "spd/v2"); u = "kt"; n = (k == "vr" ? "VR, " : "V2, ") + nm((int)a); }
        else if (k == "gradient") { v = secondSegment(kg, a, 100 + (int)b, 0, c); u = "%"; n = "one engine out, gear up, " + nm((int)b) + fm(", %.0f kt, %.0f ft", c, a); }
        else if (k == "fuel" || k == "cruise N1") { const Crz z = cruiseAt(w, a, b); v = !z.ok ? kNan : k == "fuel" ? z.ff / g_ty.ne : z.n1; u = k == "fuel" ? "kg/h" : "%"; n = (k == "fuel" ? "fuel of one engine" : "N1") + fm(", M %.3f, FL%.0f", b, a / 100); }
        else if (k == "climb" || k == "climb N1") { Craft s; start(s, w, a - 1500, b, dets()[0], false); Fly f(s); double x = 0; int m = 0; s.until(200, [&] { const double h = s.g("pos/alt-press-ft"); power(s, CLB); f.speed(b); if (h > a - 200) x += k == "climb" ? excess(s, false) : s.g("eng/1/n1"), m++; return h > a + 200; }); v = m ? x / m : kNan; u = k == "climb" ? "ft/min" : "%"; n = (k == "climb" ? "rate of climb" : "N1 in the climb") + fm(", %.0f kt, %.0f ft", b, a); }
        else if (k == "buffet") { v = buffetG(kg, a, b); u = "g"; n = fm("first buffet, M %.2f, FL%.0f", b, a / 100); }
        else if (k == "drag / lift") { const Det& d = dets()[(size_t)(int)a]; Craft s; start(s, w, 2600, b, d, true); Fly f(s); s.until(60, [&] { f.path(b, -3); return false; }); const auto m = mean(s, 10, [&] { f.path(b, -3); }, {"air/cl", "air/cd"}); v = m[1] / m[0]; n = "drag / lift, gear down, " + d.n; }
        else if (k == "idle") { Craft s; if (b < 1) { s.ground(kg, 100, -1); s.set("controls/brake-left", 1); s.set("controls/brake-right", 1); s.tla(0); s.run(30); } else { const Det& d = dets()[(size_t)(int)c]; start(s, w, a + 700, b, d, true); Fly f(s); s.until(60, [&] { power(s, IDLE); f.speed(b); return s.t > 14 && s.g("pos/alt-press-ft") < a; }); } v = s.g("eng/1/thrust-kn"); u = "kN"; n = b < 1 ? "idle thrust, standing" : fm("idle thrust, gear down, %.0f kt, %.0f ft", b, a); }
        else if (k == "descent") { Craft s; start(s, w, a + 1500, b, dets()[0], false); Fly f(s); double x0 = kNan, x = 0; s.until(1200, [&] { power(s, IDLE); f.speed(b); const double h = s.g("pos/alt-press-ft"); if (h < a) { if (x0 != x0) x0 = 0; x += s.g("vel/tas-kt") / 3600 / 120; } return h < c; }); v = x; u = "nm"; n = fm("idle descent at %.0f kt, distance FL%.0f to %.0f", b, a / 100, c / 100); }
        else if (k == "speedbrake") { Craft s; const Det& d = dets()[(size_t)(int)a]; start(s, w, 10000, b, d, false); Fly f(s); s.set("controls/speedbrake", 1); s.until(12, [&] { power(s, IDLE); f.speed(b); return false; }); v = std::max({s.g("surf/spoiler-l1"), s.g("surf/spoiler-l2"), s.g("surf/spoiler-l3"), s.g("surf/spoiler-l4")}); u = "deg"; n = "speedbrake panels, lever back, " + d.n; }
        else if (k == "roll") { v = rollOut(kg, (int)a, b < 0 ? kPedals : b); u = "m"; const json& ab = g_ty.fdm["systems"]["boeing"]["autobrake"]; n = "landing roll, dry, " + nm((int)a) + (b < 0 ? ", full pedals" : ", autobrake " + ab[(size_t)(int)b].get<std::string>()); }
        else if (k == "lift-off") { v = liftOff(kg, (int)a); u = "deg"; n = "pitch at lift-off, " + nm((int)a); }
        else if (k == "flaps out") { const Det &d0 = dets()[(size_t)(int)a], &d1 = dets()[(size_t)(int)a + 1]; Craft s; start(s, w, 4000, b, d0, false); Fly f(s); s.until(45, [&] { f.path(b, 0); return false; }); s.set("fbw/trim-help", 0); s.set("controls/pitch", 0); const double p0 = s.g("att/pitch-deg"); s.set("controls/flaps", d1.lever); s.until(15, [&] { f.wings(); return false; }); v = s.g("att/pitch-deg") - p0; u = "deg"; n = "pitch 15 s after " + d0.n + " to " + d1.n + ", hands off"; }
        check(w.n + ": " + n, v, want - tl, want + tl, u, src.c_str());
    }
}
}
