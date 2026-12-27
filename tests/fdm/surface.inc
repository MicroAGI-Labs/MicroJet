// ------------------------------------------------------------------ the ground under the wheels: unevenness, centre-line lights, standing water, grass
static void uneven(Sim& s, double k, bool lights = false, double off = 0.6) {
    s.env.rough = k; s.env.strip = [&s, lights, off](double la, double lo, StripSample& q) { double n, e; geo::offset(s.rw.lat, s.rw.lon, la, lo, n, e); const double c = s.rw.course * kRad; q.s = n * std::cos(c) + e * std::sin(c); q.y = -n * std::sin(c) + e * std::cos(c); q.trackDeg = s.rw.course; q.len = s.rw.len; q.off = off; q.lights = lights; return std::fabs(q.y) < 30 && q.s > 0 && q.s < q.len; }; s.m->setEnvironment(s.env);
}
struct Ride { double rms = 0, peak = 0, cg = 0, a = 0, noseMin = 1e9, noseUp = 0; };
static Ride ride(double k, bool lights = false, double off = 0.6, double v0 = 80, double v1 = 120) {
    Sim s; s.ground(g_ty.a350 ? 250000 : 0.9 * g_ty.mtow, 2); uneven(s, k, lights, off); s.set("controls/parking-brake", 0); s.tla(1); Pilot p{s}; Ride r; double lp = 1, lc = 1, n = 0;
    s.until(90, [&] { p.centre(90); const double kt = s.g("vel/gs-kt"), a = s.g("acc/nz-cockpit"), c = s.g("acc/nz"); lp += (a - lp) / 120 * 2; lc += (c - lc) / 120 * 2; if (kt > v0) { n++; if (std::getenv("FDMT_TRACE") && (int)n % 12 == 0) std::fprintf(stderr, "%6.2f kt %.2f nz-c %.4f nz %.4f pitch %.4f q %.4f nose %.0f el %.3f\n", s.g("sim/time-s"), kt, a, c, s.g("att/pitch-deg"), s.g("att/q-dps"), s.g("gear/nose/load-n"), s.g("controls/pitch"));  r.rms += sq(a - lp); r.cg += sq(c - lc); r.peak = std::max(r.peak, std::fabs(a - 1)); r.noseMin = std::min(r.noseMin, s.g("gear/nose/load-n")); r.noseUp += s.g("gear/nose/load-n") < 1; } return kt > v1; });
    if (std::getenv("FDMT_TRACE")) std::fprintf(stderr, "ride k=%g lights=%d off=%g rms=%g\n", k, lights, off, std::sqrt(r.rms / std::max(n, 1.0)));
    r.rms = std::sqrt(r.rms / std::max(n, 1.0)); r.cg = std::sqrt(r.cg / std::max(n, 1.0)); r.noseUp *= 100 / std::max(n, 1.0); return r;
}
static double stopFrom(double kt, double wet, double water, double* pl = nullptr) {
    Sim s; s.set("env/runway-wet", wet); s.set("env/water-mm", water); s.ground(g_ty.a350 ? 200000 : 0.7 * g_ty.mtow, 2); s.set("env/runway-wet", wet); s.set("env/water-mm", water); s.set("controls/spoilers-armed", 1); s.set("controls/parking-brake", 0); s.tla(1); Pilot p{s}; s.until(90, [&] { p.centre(90); return s.g("vel/gs-kt") > kt; }); s.tla(0); double a0, a, y; s.along(a0, y);
    s.until(120, [&] { p.centre(90); s.set("controls/brake-left", 1); s.set("controls/brake-right", 1); if (pl) *pl = std::max(*pl, s.g("gear/hydroplaning")); return s.g("vel/gs-kt") < 5; }); s.along(a, y); if (std::getenv("FDMT_TRACE")) std::fprintf(stderr, "stop from %g kt wet %g water %g: %.0f m, mean %.3f g\n", kt, wet, water, a - a0, kt * .5144 * kt * .5144 / 2 / (a - a0) / 9.81); return a - a0;
}
static void tySurface() {
    const Ride z = ride(0), r = ride(1), w = ride(3), l = ride(1e-9, true, 0.45), m = ride(1e-9, true, 1.6);
    check("smooth ground, 80-120 kt: cockpit vertical shake, rms", z.rms, 0, 0.012, "g", "nothing to shake it");
    check("good runway, 80-120 kt: cockpit vertical shake, rms", r.rms, 0.015, 0.07, "g", "felt, far from uncomfortable (E)"); check("  peak", r.peak, 0.03, 0.25, "g", "NASA: at most 0.4 g in the cockpit"); check("  at the centre of gravity, rms", r.cg, 0.004, 0.05, "g", "less than in the cockpit"); check("  cockpit / centre of gravity", r.rms / std::max(r.cg, 1e-6), 1.1, 8, "-", "the nose leg and the bending body carry it forward");
    check("very uneven runway (3 x): peak in the cockpit", w.peak, 0.12, 0.8, "g", "beyond the 0.4 g limit in places"); check("  the nose wheels keep on the ground on a good one", r.noseMin, 1, 1e9, "N", ""); check("  on the uneven one they leave it for", w.noseUp, 0, 2, "% of the run", "a light nose near VR may hop over a crest");
    const auto added = [&](double v) { return std::sqrt(std::max(0.0, v * v - z.rms * z.rms)); };  // a light nose leg may reach its upper stop in the run: that is there without the lights as well
    check("nose wheels on the centre-line lights: shake added, rms", added(l.rms), 0.0008, 0.03, "g", "a light knock every 15 m (E)"); check("  a metre beside them: none", added(m.rms), 0, 0.0006, "g", "");
    double p1 = 0, p2 = 0, p3 = 0; const double d = stopFrom(120, 0, 0), e = stopFrom(120, 1, 0, &p1), f = stopFrom(120, 1, 4, &p2), g = stopFrom(60, 1, 4, &p3);
    check("stopping from 120 kt, wet / dry", e / d, 1.08, 2.6, "-", "1.2 to 2; less where the dry stop is limited by brake torque, not by the tyres (A380: 0.20 g)"); check("  4 mm of standing water / wet", f / e, 1.05, 2.5, "-", "code 2, medium to poor"); check("  tyres ride on the water, 120 kt", p2, 0.3, 1, "0..1", "NASA: from 9 x root of the tyre pressure, about 138 kt"); check("  at 60 kt they do not", p3, 0, 0.12, "0..1", ""); check("  nor without standing water", p1, 0, 0, "0..1", ""); (void)g;
}
