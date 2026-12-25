// Random autopilot flights: --fuzz <flights> [first seed] [-v]. Every flight has a random weight, height, speed and wind; every 15 to 90 s something is done on the panel (targets, modes, flaps, speedbrakes, gear). The rules below must hold all the time.
#include <random>
static int fuzz(int N, int seed0) {
    std::map<std::string, std::vector<std::string>> bad; double hours = 0; int nact = 0;
    for (int sd = seed0; sd < seed0 + N; sd++) {
        std::mt19937 rg((unsigned)sd * 7919u + 13u); auto U = [&](double a, double b) { return a + (b - a) * (double)(rg() >> 5) / 134217728.0; }; auto P = [&](double p) { return U(0, 1) < p; };
        Sim s(0, U(-20, 25)); const double w = U(150000, 275000), top = clamp(43000 - (w - 150000) * .075, 20000, 41000) - (g_ty.a350 || g_ty.ne == 4 && g_ty.mtow > 5e5 ? 0 : 3000), a0 = std::round(U(3000, top) / 100) * 100; const bool calm = P(.7); const double wd = U(0, 360), wk = P(.25) ? 0 : U(0, 110); double wn = wk, turbT = calm ? 0 : U(.05, .35);
        s.wind(wd, wn * clamp(a0 / 30000, .25, 1)); s.air(w, a0, a0 > 27000 ? 255 : U(230, 290), U(0, 360)); { s.run(.2); const double v = s.g("spd/vls") + 15; if (v > s.g("spd/vmax") - 15) continue;   /* too heavy for this height */ if (v > s.g("vel/cas-kt")) s.air(w, a0, std::max(v, 246.0), U(0, 360)); } s.turb = turbT; g_scen = "fuzz " + std::to_string(sd); g_expect = true; s.run(6); if (s.g("ap/ap1") < .5) s.press("ap1"); s.run(.1); if (s.g("ap/athr") < .5) s.press("athr"); s.tla(.7); s.run(5);
        std::vector<std::string> log; auto say = [&](const char* f, double v = 0) { char c[160]; std::snprintf(c, sizeof c, f, v); char d[190]; std::snprintf(d, sizeof d, "%.0f s %s", s.t, c); log.push_back(d); nact++; if (g_verbose) { s.trace("fz"); std::printf("        >>> %s\n", d); } };
        double next = s.t + 15, last = s.t, tA = 0; std::map<std::string, double> on; std::string vm, vmP; bool dead = false; int modes = 0; double mT = 0, altMx = 0; double sb = 0, sbT = 0, sbL = -99, eP = 0, eR = 0, vsLp = 0, vsV = 0; bool over = false; double seg = 0;
        auto rule = [&](const char* name, bool broken, double hold, double dt) { double& c = on[name]; c = broken ? c + dt : 0; if (broken && c > hold) { c = -1e9; char h[420]; std::snprintf(h, sizeof h, "seed %d t %.0f: alt %.0f/%.0f cas %.0f tgt %.0f vls %.0f vmax %.0f vs %.0f/%.0f roll %.0f fl %.0f sb %.1f thr %.2f %s|%s|%s", sd, s.t, s.g("pos/alt-ind-ft"), s.g("ap/target-alt-ft"), s.g("vel/cas-kt"), s.g("spd/target-kt"), s.g("spd/vls"), s.g("spd/vmax"), s.g("vel/vs-fpm"), s.g("ap/target-vs-fpm"), s.g("att/roll-deg"), s.g("controls/flaps"), s.g("controls/speedbrake"), s.g("ap/lever-match"), s.b.str("ap/fma/thrust").c_str(), s.b.str("ap/fma/vert").c_str(), s.b.str("ap/fma/lat").c_str()); std::string q = h; for (size_t k = log.size() > 4 ? log.size() - 4 : 0; k < log.size(); k++) q += "\n            " + log[k]; bad[name].push_back(q); if (g_verbose) { s.trace("BAD"); std::printf("   *** %s\n", name); } } };
        Every ev{.1}, tr{5}; const double T = U(500, 1100);
        while (s.t < T && !dead) {
            s.tick(); if (!ev(s.t)) continue; const double dt = .1;
            const double cas = s.g("vel/cas-kt"), vls = s.g("spd/vls"), vmax = s.g("spd/vmax"), alt = s.g("pos/alt-ind-ft"), tg = s.g("ap/target-alt-ft"), vs = s.g("vel/vs-fpm"), sT = s.g("spd/target-kt"), th = s.g("ap/lever-match"), fl = s.g("controls/flaps"); wn += clamp(wk * (.6 + .4 * std::sin(s.t / 160 + sd)) - wn, -.03, .03); s.wind(wd, wn * clamp(alt / 30000, .25, 1));
            vm = s.b.str("ap/fma/vert"); if (vm != vmP) { modes++; vmP = vm; mT = s.t; } const double age = s.t - last, mode = s.t - mT; const bool sel = s.g("ap/target-vs-fpm") != 0; if (mode < 20 || age < 20) vsV = 0; vsLp += (vs - vsLp) * dt / 4; vsV += ((vs - vsLp) * (vs - vsLp) - vsV) * dt / 15; const double q = calm ? 1 : 1 + 6 * turbT;
            if (g_verbose && (tr(s.t) || (std::getenv("FZ_FROM") && s.t > std::atof(std::getenv("FZ_FROM")) && s.t < std::atof(std::getenv("FZ_FROM")) + 30 && std::fmod(s.t, 1) < .1))) { s.trace(""); if (std::getenv("FZ_FROM")) std::printf("          vls %.1f vmax %.1f aprot %.2f sb %.1f thr %.2f\n", vls, vmax, s.g("fbw/alpha-prot-deg"), s.g("surf/spoiler-l3"), th); }
            // ---- the rules
            if (s.g("ap/ap1") < .5) { rule("autopilot drops out", true, -1, dt); break; }
            rule("autothrust drops out", s.g("ap/athr") < .5, 1, dt); rule("angle-of-attack protection", s.g("fbw/high-aoa-prot") > .5, .3, dt); rule("damage", s.g("dmg/any") > .5, 0, dt); rule("stall or overspeed warning", s.g("warn/stall") > .5 || s.g("warn/overspeed") > .5, calm ? .3 : 2.5, dt);
            rule("slower than VLS - 8 kt", cas < vls - 8 * q && sb < .1, 4, dt); rule("faster than VMAX + 5 kt", cas > vmax + 5 * q, 4, dt); rule("load factor", std::fabs(s.g("acc/nz") - 1 / std::cos(s.g("att/roll-deg") * kRad)) > .3 * q, .3, dt); rule("bank", std::fabs(s.g("att/roll-deg")) > 32 + 3 * (q - 1), .5, dt);
            const bool inEnv = cas > vls + 4 && cas < vmax - 4;
            if (vm == "ALT" && mode > 15) rule("altitude hold off by > 60 ft", std::fabs(alt - s.g("ap/target-alt-ft")) > 60 * q && std::fabs(alt - tg) < 500, 5, dt);
            if (vm == "ALT" && mode > 15) rule("altitude hold wanders (vertical speed)", std::sqrt(vsV) > 80 * q, 10, dt);
            if (sb > 0) sbL = s.t; rule("target altitude passed by > 120 ft", (over = s.t - sbL > 30 && s.t - last > 25 && std::fabs(alt - tg) > 120 * q && std::fabs(alt - tg) < 900 && (alt - tg) * vs > 0 && (vm == "ALT*" || vm == "ALT")), 1, dt);
            if (vm.rfind("V/S", 0) == 0 && age > 45 && mode > 45 && inEnv && std::fabs(cas - sT) < 15) rule("vertical speed off by > 200 ft/min", std::fabs(vsLp - s.g("ap/target-vs-fpm")) > 200 * q && s.g("ap/trk-fpa") < .5, 10, dt);
            { const double e = std::fabs(cas - sT); eR += ((e - eP) / dt - eR) * dt / 5; eP = e; } const bool lim = eR < -.03 || (cas > sT && th < .03) || (cas < sT && th > .66); const std::string tm = s.b.str("ap/fma/thrust");
            if ((tm == "SPEED" || tm == "MACH") && age > 60 && mode > 40) rule("speed off target by > 6 kt (thrust mode)", std::fabs(cas - sT) > 6 * q && !lim, 15, dt);
            if ((vm == "OP CLB" || vm == "CLB" || vm == "OP DES" || vm == "DES") && age > 90 && mode > 60) rule("speed off target by > 8 kt (climb or descent)", std::fabs(cas - sT) > 8 * q && std::fabs(vs) > 400 && eR > -.03, 20, dt);
            if (vm == "OP CLB" || vm == "CLB") rule("sinking in climb mode", s.t - sbL > 30 && vs < -250 * q && cas > vls + 3 && mode > 25, 5, dt); if (vm == "OP DES" || vm == "DES") rule("climbing in descent mode", vs > 250 * q && cas < vmax - 3 && mode > 25, 5, dt);
            if (s.t - seg > 60) { rule("mode changes to and fro", modes > 9, -1, dt); modes = 0; seg = s.t; }
            if (s.b.str("ap/fma/lat").rfind("HDG", 0) == 0 && age > 200) rule("heading off by > 2 deg", std::fabs(wrap180(s.g("att/hdg-mag-deg") - s.g("ap/target-hdg-deg"))) > 2 * q && s.g("ap/trk-fpa") < .5, 10, dt);
            rule("on the ground", s.g("pos/ra-ft") < 300, 0, dt); if (s.g("pos/ra-ft") < 300) break;
            // ---- the pilot
            if (sb > 0 && s.t > sbT) { sb = 0; s.set("controls/speedbrake", 0); say("speedbrakes in"); }
            if (s.t < next) continue; next = s.t + U(15, 90) + (P(.3) ? 100 : 0); last = s.t; altMx = 0; const double r = U(0, 1);
            if (r < .30) { double a = std::round(U(2000, top) / 100) * 100; if (P(.35)) a = std::round(clamp(alt + U(-3000, 3000), 2000, top) / 100) * 100; if (fl > .5) a = std::min(a, 15000.0); s.set("ap/target-alt-ft", a); const double k = U(0, 1); if (k < .5) { s.press("alt-pull"); say("altitude %.0f pulled", a); } else if (k < .7) { s.press("alt-push"); say("altitude %.0f pushed", a); } else { double v = std::round(U(3, a > alt ? 25 : 40)) * 100 * (a > alt ? 1 : -1); s.set("ap/target-vs-fpm", v); s.set("ap/target-fpa-deg", std::round(v / 60 * kFt / std::max(s.g("vel/tas-kt") * kKt, 60.0) * kDeg * 10) / 10); s.press("vs-pull"); say("altitude %.0f and", a); say("  vertical speed %.0f", v); } }
            else if (r < .52) { if (P(.75)) { double v = std::round(U(vls - 15, std::min(vmax + 5, 345.0))); s.press("spd-pull"); s.run(.05); s.set("ap/target-spd-kt", v); s.set("ap/target-mach", std::round(U(.6, .88) * 100) / 100); say("speed %.0f selected", v); } else { s.press("spd-push"); say("speed managed"); } }
            else if (r < .66) { double h = std::round(U(1, 360)); s.set("ap/target-hdg-deg", h); s.press("hdg-pull"); say("heading %.0f", h); }
            else if (r < .74) { sb = P(.5) ? 1 : .5; sbT = s.t + U(20, 120); s.set("controls/speedbrake", sb); say("speedbrakes %.1f", sb); }
            else if (r < .88) { if (alt < 18000) { if (fl < 4 && (fl < .5 || P(.6))) { if (cas < s.g("spd/vfe-next") - 4) { s.set("controls/flaps", fl + 1); say("flaps %.0f", fl + 1); } else { double v = std::round(std::max(vls + 3, s.g("spd/vfe-next") - 12)); s.press("spd-pull"); s.run(.05); s.set("ap/target-spd-kt", v); say("speed %.0f for the next flaps", v); } } else if (fl > .5) { double need = fl > 2.5 ? s.g("spd/f-speed") : fl > 1.5 ? s.g("spd/f-speed") : s.g("spd/s-speed"); if (cas > need - 3) { s.set("controls/flaps", fl - 1); say("flaps back to %.0f", fl - 1); } else { s.press("spd-pull"); s.run(.05); s.set("ap/target-spd-kt", std::round(need + 8)); say("speed %.0f to bring the flaps in", need + 8); } } } }
            else if (r < .92) { if (cas < 235 && alt < 18000) { double x = s.g("controls/gear") > .5 ? 0 : 1; s.set("controls/gear", x); say("gear %.0f", x); } }
            else if (r < .95) { s.press("vs-push"); say("vertical speed zero pushed"); }
            else if (r < .97) { s.press("spd-mach"); say("SPD/MACH"); }
            else if (r < .985) { s.press("exped"); say("EXPED"); }
            else { double x = s.g("ap/trk-fpa") > .5 ? 0 : 1; s.set("ap/trk-fpa", x); say("TRK/FPA %.0f", x); }
        }
        hours += s.t / 3600;
    }
    std::printf("%d random flights, %.0f hours, %d actions\n", N, hours, nact); int k = 0; for (auto& [n, v] : bad) { std::printf("== %s: %zu\n", n.c_str(), v.size()); for (size_t j = 0; j < v.size() && j < 4; j++) std::printf("   %s\n", v[j].c_str()); k += (int)v.size(); }
    std::printf("%d rules broken\n", k); return k > 0;
}
