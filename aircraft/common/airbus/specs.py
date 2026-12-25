"""What each type of the A330, A340 and A380 family (and the A350-1000) is, in numbers.  P = published (DATA.md says where), E = estimate, D = derived from published figures.
Lists over the high-lift settings: 0 clean, 1 CONF 1, 2 CONF 1+F, 3 CONF 2, 4 CONF 3, 5 CONF FULL. Weights kg, speeds kt, lengths m."""
KGL = .785                                                       # kg per litre, as for the A350
_330 = dict(vmo=330, mmo=.86, vd=365, md=.93, vfe=[330, 240, 215, 196, 186, 180], vle=250, mle=.55, ceiling=41450, cruise=.82, clb=(297, .80), des=(294, .81),       # P (VD/MD: E for the A340)
            slat=[0, 16, 16, 20, 23, 23], flap=[0, 0, 8, 14, 22, 32], ail_droop=[0, 0, 5, 10, 10, 10],                              # E: settings from training notes
            elevator=(30, 15), rudder=31.6, stab=(-2, 14), spoiler_ground=50, ail=25, speedbrake=[30, 30, 28, 26, 25, 0],              # P
            alt1=dict(conf=2, from_clean_below_kt=100, max_kt=200), fac=(1.13, 1.23), pads=6, hyd=[0, 2, 2, 1, 0, 1],
            crosswind=40, tailwind=10, cabin=(8.33, [[0, 0], [10000, 500], [20000, 2400], [31000, 5000], [37000, 7200], [41450, 8000]]), nose_wheel=(1.050, .710), tyre_k=2.3e6, tyre=1.400, bogie=(1.981, 1.397), track=10.684)
_340 = dict(_330, crosswind=37.5, clb=(301, .78), des=(299, .81))
_345 = dict(_330, tiller=75, vd=365, md=.93, vfe=[330, 250, 233, 218, 206, 196], slat=[0, 21, 21, 24, 24, 24], flap=[0, 0, 17, 22, 29, 34], nose_wheel=(1.143, .814), cruise=.83, clb=(310, .82), des=(300, .82), crosswind=35, alt1=dict(conf=2, from_clean_below_kt=100, max_kt=226))       # E: flap speeds and angles
# att: pitch attitude on a 3 deg approach at the maximum landing weight, CONF FULL, VLS + 5 kt, and the share of the wing setting in what differs from the A350's lift curve. D: Airbus "Aircraft Data for Visual Aids Calibration" (October 2026) gives the height of the eye over the wheels, hence an attitude;
# it comes out 2.2 deg above the FCOM table of the A350-900 and 1.1 deg above the A340-300 that lifts off at the 10 deg of the BEA report on F-GLZU, so 1.6 deg are taken off everywhere. Good to about 1 deg.
SPEC = {
 "a330-300": dict(_330, att=(4.2, 0), name="Airbus A330-343", title="A330-300 / Trent 772B-60 (MTOW 242 t)", engine="trent-772b", oew=129450, mtow=242000, mlw=187000, mzfw=175000, wing_l=91300, centre_l=41560, trim_l=6230, vapp=(137, 187000), fdl=(4.66, 5.45), pax=300,
                  vmc=(117, 114, 115), cg=(.300, .290), tail_angle=(10.1, 14.2), pr=[(4166, 45500), (8874, 0)]),
 "a330-200": dict(_330, att=(4.2, 0), name="Airbus A330-243", title="A330-200 / Trent 772B-60 (MTOW 242 t)", engine="trent-772b", oew=124000, mtow=242000, mlw=182000, mzfw=170000, wing_l=91300, centre_l=41560, trim_l=6230, vapp=(136, 182000), fdl=(4.715, 5.40), pax=253,
                  vmc=(118, 115, 116), cg=(.300, .290), tail_angle=(11.5, 16.0), pr=[(4634, 45980), (9162, 0)]),
 "a330-900": dict(_330, att=(3.0, 0), name="Airbus A330-941", title="A330-900 / Trent 7000-72 (MTOW 251 t)", engine="trent-7000", oew=135200, mtow=251000, mlw=191000, mzfw=181000, wing_l=91300, centre_l=41560, trim_l=6230, vapp=(141.9, 191000), fdl=(4.735, 5.43), pax=287,
                  vmc=(124, 120, 121), cg=(.300, .290), tail_angle=(10.1, 14.0), pr=[(4798, 45800), (9737, 0)], crosswind=30, tailwind=15),
 "a330-800": dict(_330, att=(3.2, 0), name="Airbus A330-841", title="A330-800 / Trent 7000-72 (MTOW 251 t)", engine="trent-7000", oew=129700, mtow=251000, mlw=186000, mzfw=176000, wing_l=91300, centre_l=41560, trim_l=6230, vapp=(139.8, 186000), fdl=(4.695, 5.47), pax=257,
                  vmc=(124, 120, 121), cg=(.300, .290), tail_angle=(11.5, 15.8), pr=[(5344, 46300), (10014, 0)], crosswind=30, tailwind=15),
 "a340-300": dict(_340, att=(3.7, 0), name="Airbus A340-313", title="A340-300 / CFM56-5C4 (MTOW 276.5 t)", engine="cfm56-5c4", oew=130300, mtow=276500, mlw=192000, mzfw=183000, wing_l=92850, centre_l=42420, trim_l=6230, vapp=(138, 192000), fdl=(4.705, 5.395), pax=277,
                  vmc=(123, 119, 120), cg=(.300, .290), tail_angle=(10.1, 14.2), pr=[(5393, 52740), (8340, 0)], centre_gear=dict(share=(109.46, 41.99, 275.9, .375), axles=1, twin=.965, base=26.372, tyre_k=1.8e6)),
 "a340-200": dict(_340, att=(3.8, 0), name="Airbus A340-213", title="A340-200 / CFM56-5C4 (MTOW 275 t)", engine="cfm56-5c4", oew=125200, mtow=275000, mlw=185000, mzfw=176000, wing_l=92850, centre_l=41468, trim_l=6230, vapp=(136, 185000), fdl=(4.68, 5.405), pax=240,
                  vmc=(127, 122, 124), cg=(.300, .290), tail_angle=(11.2, 15.8), pr=[(6044, 50840), (8599, 0)], centre_gear=dict(share=(109.0, 41.0, 275.9, .377), axles=1, twin=.965, base=24.235, tyre_k=1.8e6)),
 "a340-600": dict(_345, att=(2.7, 0), name="Airbus A340-642", title="A340-600 / Trent 556A2-61 (MTOW 368 t)", engine="trent-556a2", oew=179100, mtow=368000, mlw=259000, mzfw=245000, wing_l=131268, centre_l=55202, trim_l=7886, vapp=(151.3, 259000), fdl=(4.835, 5.41), pax=326,
                  vmc=(125, 121, 122), cg=(.270, .270), tail_angle=(8.9, 12.5), pr=[(5657, 65890), (8750, 0)], centre_gear=dict(share=(118.93, 106.88, 369.2, .3443), axles=2, twin=1.176, base=33.637, tyre_k=2.5e6)),
 "a340-500": dict(_345, att=(2.7, 0), name="Airbus A340-541", title="A340-500 / Trent 556A2-61 (MTOW 372 t)", engine="trent-556a2", oew=175750, mtow=372000, mlw=243000, mzfw=230000, wing_l=131268, centre_l=74943, trim_l=9509, vapp=(145.1, 243000), fdl=(4.75, 5.485), pax=270,
                  vmc=(131, 126, 127), cg=(.280, .280), tail_angle=(9.8, 13.6), pr=[(7058, 53880), (9758, 0)], centre_gear=dict(share=(119.54, 106.76, 373.2, .364), axles=2, twin=1.176, base=28.337, tyre_k=2.5e6)),
 "a380-800": dict(att=(1.2, .35), name="Airbus A380-841", title="A380-800 / Trent 970B-84 (MTOW 575 t)", engine="trent-970b", oew=285100, mtow=575000, mlw=395000, mzfw=369000, wing_l=299848, centre_l=0, trim_l=23698, vapp=(138, 395000), fdl=(6.515, 6.58), pax=525,
                  vmo=340, mmo=.89, vd=375, md=.96, vfe=[340, 263, 222, 220, 196, 182], vle=250, mle=.55, ceiling=43100, cruise=.85, clb=(317, .84), des=(300, .83), slat=[0, 20, 20, 20, 23, 23], flap=[0, 0, 8, 17, 26, 33], ail_droop=[0, 0, 5, 5, 5, 5],
                  elevator=(30, 20), rudder=30, stab=(-2, 10), spoiler_ground=50, ail=30, speedbrake=[40, 38, 32, 28, 20, 0], alt1=dict(conf=2, from_clean_below_kt=100, max_kt=212), fac=(1.13, 1.23), pads=8, hyd=[1, 0, 1, 0, 1, 0, 1, 0],
                  crosswind=35, tiller=70, tailwind=15, cabin=(9.3, [[0, 0], [10000, 500], [20000, 2200], [31000, 4500], [39000, 6800], [43100, 7600]]), nose_wheel=(1.270, 1.050), tyre_k=2.5e6, tyre=1.400, bogie=(1.700, 1.350), track=12.456,
                  vmc=(124.5, 121, 122), cg=(.360, .360), tail_angle=(10.5, 13.0), pr=[(6507, 83860), (9488, 0)], body_gear=dict(share=(107.72, 161.57, 571.0, .41), axles=3, twin=1.530, base=31.881, track=5.264, tyre_k=2.5e6)),
}
