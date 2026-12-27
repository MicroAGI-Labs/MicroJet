// Replay of flight recorder data: the recorded stick, pedals and levers go into the model, its answer is written next to the recording (tools/replay.py draws and scores it).
// --replay <recording.json> [mass kg]   prints one line of values per 0.1 s
namespace fdm { extern double g_elevTest; }
struct Raw { bool k; Raw() : k(g_ty.raw) { g_ty.raw = true; } ~Raw() { g_ty.raw = k; } };                      // weights and speeds as written, not translated from the A350's
using ReplayRow = std::array<double, 18>;
static const char* kReplayCols[18] = {"t", "cas", "ra", "nz", "n1", "pitch", "q", "elev", "roll", "p", "rudder", "beta", "drift", "vs", "ail", "sp6", "wow", "gust"};
static std::vector<ReplayRow> replayRun(const nlohmann::json& j, double gwOver) {
    Raw raw;                                                                                      // the recorded weight and speeds, not converted from the A350-900
    const double dt = j["dt"], gw = gwOver > 0 ? gwOver : j["gw"].get<double>(), crs = j["course"], cas0 = j["cas0"], h0 = j["h0"], n1To = j["n1_drive_to"], t0 = j.value("start_s", 0.0), gam = j.value("gamma0", -3.0), assist = j.value("height_assist", 0.0), vw = j.value("vertical_wind", 0.0); const nlohmann::json &in = j["in"], &rec = j["rec"];
    auto at = [&](const nlohmann::json& o, const char* k, double t, double d) { if (!o.contains(k)) return d; const auto& v = o[k]; const double x = clamp(t / dt, 0, (double)v.size() - 1.001); const size_t i = (size_t)x; return lerp(v[i].get<double>(), v[i + 1].get<double>(), x - (double)i); };
    double h = h0 + 40 * cas0 * 1.0 * 1.688 * std::sin(-gam * kRad); std::vector<ReplayRow> rows;
    for (int pass = 0; pass < 4; pass++) {
        Sim s(j["elev_m"], j["isa"]); s.rw.course = crs; s.rw.slope = 0; const double xw = j["xwind_kt"], hw = j["hwind_kt"]; double gust = 0;   // xwind > 0 from the right
        auto wind = [&](double ra) { const double k = clamp(0.8 + 0.2 * std::log(std::max(ra, 5.0) / 10) / std::log(10.0), 0.7, 1.0), c = crs * kRad, x = xw * k * kKt, y = (hw * k + gust) * kKt; s.wE = -y * std::sin(c) - x * std::cos(c); s.wN = -y * std::cos(c) + x * std::sin(c); };
        wind(500); s.air(gw, (double)j["elev_m"] / kFt + h + 20, cas0, crs, j["flaps"], true); s.set("controls/spoilers-armed", j.value("spoilers_armed", 0)); s.press("athr-disconnect"); s.press("ap-disconnect"); double tla = 0.4, iv = 0, g3 = gam; rows.clear(); double hAt0 = 0, li = 0;
        double lat0 = s.g("pos/lat-deg"), lon0 = s.g("pos/lon-deg"); (void)lat0; (void)lon0; const double pre = 40; Every ev{0.1};
        while (s.t - pre + t0 < (double)in["pitch"].size() * dt - dt) {
            const double t = s.t - pre < 0 ? s.t - pre : s.t - pre + t0, ra = s.g("pos/ra-ft"); wind(ra);
            if (t < 0) {
                const double cas = s.g("vel/cas-kt"), e = cas0 - cas; iv = clamp(iv + e * 0.012 / 120, -0.4, 0.4); tla = clamp(0.36 + 0.05 * e + iv - 0.10 * s.g("vel/accel-kt-per-s"), 0.0, 0.7);
                s.set("controls/pitch", clamp(0.10 * (g3 - s.g("att/fpa-deg")) - 0.05 * s.g("att/q-dps"), -0.3, 0.3)); s.set("controls/roll", clamp(-0.04 * s.g("att/roll-deg") - 0.02 * wrap180(s.g("att/track-true-deg") - crs), -0.3, 0.3)); if (s.t < 8) s.set("controls/pitch", clamp(0.10 * (g3 * s.t / 8 - s.g("att/fpa-deg")) - 0.05 * s.g("att/q-dps"), -0.3, 0.3));
            } else {
                if (vw > 0) { const double er = at(rec, "ra", t, 0) - ra, ev = (at(rec, "ra", t + 0.5, 0) - at(rec, "ra", t - 0.5, 0)) - s.g("vel/vs-fpm") / 60; s.wU = seek(s.wU, ra < 3 ? 0 : clamp(0.3 * (er + 2 * ev) * vw, -2.0, 2.0), 3.0, 1 / 120.0); }     // the vertical wind that explains the recorded height
                if (hAt0 == 0) hAt0 = ra; gust = clamp(gust + clamp(3.0 * (at(rec, "cas", t + 0.2, 0) - s.g("vel/cas-kt")), -6.0, 6.0) / 120, -20.0, 20.0);   // the headwind that explains the recorded airspeed
                s.set("controls/pitch", clamp(at(in, "pitch", t, 0) + clamp(assist * (at(rec, "ra", t, 0) - ra - 1.5 * (s.g("vel/vs-fpm") / 60 - (at(rec, "ra", t + 0.3, 0) - at(rec, "ra", t - 0.3, 0)) / 0.6)), -0.12, 0.12), -1, 1)); s.set("controls/roll", at(in, "roll", t, 0)); s.set("controls/yaw", at(in, "yaw", t, 0));
                if (t < n1To) tla = clamp(tla + (at(rec, "n1", t + 0.8, 45) - s.g("eng/1/n1")) * 0.03 / 120, 0.0, 0.7); else tla = at(in, "tla", t, 0);
            }
            if (in.contains("elev") && t >= j.value("elev_from_s", 0.0)) fdm::g_elevTest = at(in, "elev", t, 0) - at(in, "elev", j.value("elev_from_s", 0.0), 0); else fdm::g_elevTest = 99;
            if (const double lk = j.value("pitch_lock", 0.0); lk > 0 && fdm::g_elevTest < 90) { const double pe = at(rec, "pitch", t, 0) - s.g("att/pitch-deg"), qe = (at(rec, "pitch", t + 0.3, 0) - at(rec, "pitch", t - 0.3, 0)) / 0.6 - s.g("att/q-dps"); li = clamp(li - lk * 1.5 * pe / 120, -30.0, 30.0); fdm::g_elevTest += clamp(-lk * (3.0 * pe + 2.0 * qe) + li, -30.0, 30.0); }     // held at the recorded attitude: the difference of the elevators is the error of the pitching moment
      // the recorded elevator instead of the stick: tests the airframe alone
            s.tla(tla); s.tick(); if (g_verbose && std::fmod(s.t, 5) < .0085) std::fprintf(stderr, "   t %.0f cas %.1f fpa %.2f pitch %.2f alpha %.2f cl %.3f gw %.1f stab %.2f elev %.1f conf %.2f ra %.0f nz %.3f tas %.1f gs %.1f sp %.1f %.1f gear %.2f slat %.1f flap %.1f\n", t, s.g("vel/cas-kt"), s.g("att/fpa-deg"), s.g("att/pitch-deg"), s.g("air/alpha-deg"), s.g("air/cl"), s.g("mass/gross-kg") / 1000, s.g("surf/stab"), s.g("surf/elevator-l"), s.g("surf/conf"), ra, s.g("acc/nz"), s.g("vel/tas-kt"), s.g("vel/gs-kt"), s.g("surf/spoiler-l1"), s.g("surf/spoiler-l6"), s.g("surf/gear-nose"), s.g("surf/slat"), s.g("surf/flap"));
            if (t >= 0 && ev(t)) { const double drift = wrap180(s.g("att/track-true-deg") - s.g("att/hdg-true-deg")); rows.push_back({t, s.g("vel/cas-kt"), s.g("pos/ra-ft"), s.g("acc/nz"), s.g("eng/1/n1"), s.g("att/pitch-deg"), s.g("att/q-dps"), s.g("surf/elevator-l"), s.g("att/roll-deg"), s.g("att/p-dps"), s.g("surf/rudder"), s.g("air/beta-deg"), drift, s.g("vel/vs-fpm"), s.g("surf/aileron-l-in"), s.g("surf/spoiler-l6"), s.g("gear/nose/wow") + 2 * s.g("gear/left/wow") + 4 * s.g("gear/right/wow"), gust}); }
        }
        fdm::g_elevTest = 99;
        if (std::fabs(hAt0 - h0) < 1) break; h += h0 - hAt0;
    }
    return rows;
}
static int replay(const char* file, double gwOver) {
    nlohmann::json j; { std::ifstream f(file); if (!f) { std::printf("no %s\n", file); return 1; } f >> j; } g_expect = true;
    for (int k = 0; k < 18; k++) std::printf("%s%c", kReplayCols[k], k < 17 ? ' ' : '\n');
    for (auto& r : replayRun(j, gwOver)) for (int k = 0; k < 18; k++) std::printf("%.3f%c", r[(size_t)k], k < 17 ? ' ' : '\n');
    return 0;
}
// steady flight by hand on a given path: attitude and fan speed
static std::array<double, 3> steady(double gw, double altFt, double cas0, int flaps, bool gear, double gam, double isa = 0) {
    Sim s(0, isa); s.air(gw, altFt, cas0, 90, flaps, gear); s.set("controls/spoilers-armed", 0); s.press("athr-disconnect"); s.press("ap-disconnect"); double iv = 0, tla = 0.4, p = 0, n = 0, a = 0; int k = 0; const double T = 45;
    while (s.t < T) {
        const double cas = s.g("vel/cas-kt"), e = cas0 - cas; iv = clamp(iv + e * 0.012 / 120, -0.4, 0.4); tla = clamp(0.36 + 0.05 * e + iv - 0.10 * s.g("vel/accel-kt-per-s"), 0.0, 0.7);
        s.set("controls/pitch", clamp(0.10 * (gam * std::min(1.0, s.t / 8) - s.g("att/fpa-deg")) - 0.05 * s.g("att/q-dps"), -0.3, 0.3)); s.set("controls/roll", clamp(-0.04 * s.g("att/roll-deg"), -0.3, 0.3)); s.tla(tla); s.tick();
        if (g_verbose && std::fmod(s.t, 5) < .0085) std::printf("   %.0f s cas %.1f fpa %.2f pitch %.2f alpha %.2f cl %.3f gw %.1f stab %.2f elev %.1f stick %.2f conf %.2f ra %.0f cg %.1f nz %.3f\n", s.t, cas, s.g("att/fpa-deg"), s.g("att/pitch-deg"), s.g("air/alpha-deg"), s.g("air/cl"), s.g("mass/gross-kg") / 1000, s.g("surf/stab"), s.g("surf/elevator-l"), s.g("controls/pitch"), s.g("surf/conf"), s.g("pos/ra-ft"), s.g("mass/cg-mac"), s.g("acc/nz"));
        if (s.t > T - 15) { p += s.g("att/pitch-deg"); n += s.g("eng/1/n1"); a += s.g("air/alpha-deg"); k++; }
    }
    return {p / k, n / k, a / k};
}
static int pitchN1(double t = 0, double kt = 0) {                                                        // fdm_test --pitch-n1 [<t> <kt>]: one weight and speed on a 3 deg path at 1000 ft, CONF FULL, and clean cruise at FL350
    if (t > 0) { const auto r = steady(t * 1000, 1000, kt, 4, true, -3); std::printf("%.0f t %.0f kt CONF FULL 3 deg path: pitch %.2f deg, N1 %.1f %%\n", t, kt, r[0], r[1]); return 0; }
    const double gw[4] = {150, 170, 190, 210}, v[4] = {126, 126, 134, 141}; std::printf("CONF FULL, gear down\n");
    for (double gam : {-3.0, 0.0}) for (double h : {1000.0, 9000.0}) { std::printf("path %4.1f  %5.0f ft: ", gam, h); for (int i = 0; i < 4; i++) { const auto r = steady(gw[i] * 1000, h, v[i], 4, true, gam); std::printf("  %4.1f deg %4.1f %%", r[0], r[1]); } std::printf("\n"); }
    return 0;
}
// the "check" entries of a recording: quantity, from, to (s), largest rms difference
static void scRecorded() {
    const std::string dir0 = g_dir; const Ty ty0 = g_ty;
    for (const char* n : {"jnb", "lhr", "tpe"}) {
        nlohmann::json j; { std::ifstream f(std::string("tests/fdm/recorded/") + n + ".json"); if (!f) { check(std::string("recording ") + n, 0, 1, 1, "bool", "file missing"); continue; } f >> j; }
        g_dir = "aircraft/" + j["aircraft"].get<std::string>(); g_ty = Ty(); g_ty.load(g_dir);               // each recording in its own aircraft
        const auto rows = replayRun(j, 0); const double dt = j["dt"]; const std::string ref = j["source"];
        for (auto& c : j["check"]) {
            const std::string q = c[0]; const double a = c[1], b = c[2], lim = c[3]; int k = 0; while (k < 18 && q != kReplayCols[k]) k++; const auto& v = j["rec"][q]; double e = 0; int m = 0;
            for (auto& r : rows) if (r[0] >= a && r[0] <= b) { const double x = clamp(r[0] / dt, 0, (double)v.size() - 1.001); const size_t i = (size_t)x; const double d = r[(size_t)k] - lerp(v[i].get<double>(), v[i + 1].get<double>(), x - (double)i); e += d * d; m++; }
            char t[120]; std::snprintf(t, sizeof t, "%s: %s, %.0f to %.0f s, rms difference", n, q.c_str(), a, b); check(t, m ? std::sqrt(e / m) : 1e9, 0, lim, "", ref.c_str());
        }
    }
    g_dir = dir0; g_ty = ty0;
    const char* fc = "Airbus FCOM pitch / N1 table, CONF FULL, gear down (BEA report on F-HTYO, p. 30)"; const double gw[4] = {150, 170, 190, 210}, v[4] = {126, 126, 134, 141}, th[4] = {2, 4, 4, 4}, n[2][4] = {{44, 45, 47, 49}, {49, 50, 53, 55}};
    for (int h = 0; h < 2; h++) for (int i = h ? 2 : 0; i < 4; i += h ? 2 : 1) { const auto r = steady(gw[i] * 1000, h ? 9000 : 1000, v[i], 4, true, -3); char t[90]; std::snprintf(t, sizeof t, "3 deg approach, %.0f t, %s ft: pitch", gw[i], h ? "9,000" : "1,000"); check(t, r[0], th[i] - 1, th[i] + 1, "deg", fc); std::snprintf(t, sizeof t, "3 deg approach, %.0f t, %s ft: N1", gw[i], h ? "9,000" : "1,000"); check(t, r[1], n[h][i] - 1.5, n[h][i] + 1.5, "%", fc); }
    {   // speedbrakes: BEA report on F-HREV, figure 2
        const char* bea = "flight recorder of F-HREV (BEA2020-0065, figure 2)"; Sim s; s.air(190000, 5000, 220, 90); s.press("ap1"); s.run(6); const double v0 = s.g("spd/vls"); s.set("controls/speedbrake", 1); s.run(4); const double h = s.g("surf/spoiler-l6"); s.run(8); check("speedbrake lever full, clean: panel after 4 s", h, 17, 23, "deg", bea); check("  panel fully out", s.g("surf/spoiler-l6"), 39, 41, "deg", bea); check("  VLS rises by", 100 * (s.g("spd/vls") / v0 - 1), 11, 15, "%", bea);
    }
}
