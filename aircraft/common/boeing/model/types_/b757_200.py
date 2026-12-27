"""757-200: what the exterior needs besides ../../shape.py.  M = measured on Boeing's drawing (trace/b757-200.json, z = drawing height - 4.187; front view - 4.357), A = airport manual D6-58327, E = estimate from the usual layout of the type."""
import numpy as np
TYPENAME = "757-200"
# ---- body (M): doors name: (x centre, width, z sill, z top, kind "A" passenger/service door | "I" overwing exit); version with three doors and two overwing exits on each side, as drawn
DOORS = {"1L": (5.054, .838, -.473, 1.356, "A"), "1R": (4.770, .762, -.473, 1.180, "A"), "2L": (13.995, .838, -.473, 1.356, "A"), "2R": (13.995, .838, -.473, 1.356, "A"),
         "3L": (20.650, .508, -.099, .866, "I"), "3R": (20.650, .508, -.099, .866, "I"), "4L": (21.564, .508, -.099, .866, "I"), "4R": (21.564, .508, -.099, .866, "I"), "5L": (38.227, .754, -.458, 1.363, "A"), "5R": (38.227, .754, -.458, 1.363, "A")}
CARGO = {"Fwd": (10.947, 1.397, -1.871, -.792), "Aft": (31.775, 1.397, -2.128, -.848), "Bulk": (35.748, 1.218, -1.904, -.977)}                       # right side: x centre, width, z0, z1
_l = [6.291, 6.863, 7.403, 7.911, 8.419, 8.927, 9.435, 9.943, 10.451, 10.959, 11.467, 11.975, 12.483, 15.023, 15.531, 16.039, 16.547, 17.055, 18.071, 19.087, 19.595, 20.089, 22.135, 22.643, 23.151, 23.659, 24.167, 24.675, 25.183, 25.640, 26.199, 26.707, 27.215, 27.723, 28.231, 28.739, 29.247, 29.755, 30.263, 30.771, 31.279, 31.787, 32.295, 32.780, 33.311, 33.819, 34.327, 34.835, 35.343, 35.851, 36.359, 36.867]
WIN = {s: [(x, .468) for x in _l] for s in "LR"}; WIN_W, WIN_H, WIN_R = .254, .356, .105
# cockpit panes as corners in space (M: plan, side and front view together); the glass is flat
PANES = [[(1.150, .056, .125), (1.585, .056, .628), (2.055, .720, .690), (1.715, .925, .148)],
         [(1.768, .975, .145), (2.145, .790, .712), (2.513, 1.115, .700), (2.255, 1.350, -.012)],
         [(2.335, 1.390, -.008), (2.580, 1.170, .688), (3.008, 1.395, .622), (3.008, 1.575, .170)]]
PANE_R = [[.03, .03, .05, .03], [.03, .04, .05, .04], [.04, .05, .05, .04]]
PANE_SOFT = (.012, .17)                                                                                # rounding between the flat panes and the body
PANE_EDGE = True; PANE_REACH = (.40, .52); RADOME = 1.02; NOSE_KNOTS = [0, .05, .2, .5, .9, 1.15, 1.40, 1.70, 2.1, 2.7, 3.5, 4.5, 5.6, 6.6, 7.6]
HALF_TIP = [(0, 0), (.01, .088), (.02, .124), (.04, .175), (.07, .231), (.1, .280), (.15, .343), (.2, .397), (.3, .487), (.4, .566)]                  # as round as the side view (the plan view comes to a point there)
FZ_NOSE = [(0, .40), (.8, .37), (1.5, .355), (1.9, .375), (2.3, .42), (2.65, .465), (3.0, .492), (4.0, .518), (5.4, .532)]                       # height of the widest place over the nose (share of the height; fitted to the corners of the windows)
NT = 7.6; XTT = 35.4; XTB = 32.0; XTH = 35.9; TAIL_N = (9, 10, 9)                                         # the body is constant between these stations (nose; tail: top, bottom, sides)
KEEL_FWD = -2.007; KEEL_LINE = [(7.6, -2.007), (12., -2.007), (14., -2.010), (17., -2.039), (20., -2.092), (22., -2.133), (24., -2.175), (26., -2.212), (28., -2.241), (30., -2.257), (32., -2.260)]        # M: the lower lobe gets deeper from the wing towards the rear
# end of the body: cut square, the APU blows out to the rear (M: side view; breadth of the last metre E: the plan view shows a longer tail than the side view)
TAIL_LINES = dict(keel=[(45.926, .017), (46.506, .240), (46.95, .425)], half=[(45.0, .905), (45.6, .800), (46.1, .605), (46.5, .420), (46.95, .170)], crown=[(46.0, 1.050), (46.5, .904), (46.95, .760)])
TAIL_END = [(46.935, .39), (46.935, .50), (46.935, .59), (46.935, .68), (46.935, .79)]; TAIL_BAND = [(46.10, .0), (46.10, .30), (46.10, .55), (46.10, .80), (46.10, 1.08)]
APU_IN = (41.90, .76, 1.225, 1.485, "R")                                                                 # air inlet door of the APU beside the fin (M: side view)
# ---- wing-to-body fairing (M): cross-section as half outline (y, z) from the keel up, front and rear edge in the side view (z, x)
FAIR = dict(kind="section", x0=14.95, x1=30.36, top=-.30, sec=[(0, -2.424), (.527, -2.423), (.772, -2.418), (.955, -2.406), (1.11, -2.389), (1.268, -2.360), (1.445, -2.303), (1.61, -2.208), (1.692, -2.116), (1.769, -1.977), (1.81, -1.849), (1.835, -1.65), (1.87, -1.30), (1.90, -1.0), (1.915, -.70), (1.905, -.34), (1.88, 0.)],
            front=[(-2.42, 20.5), (-2.39, 19.7), (-2.356, 18.01), (-2.297, 17.22), (-2.205, 16.60), (-2.106, 16.04), (-2.007, 15.54), (-1.861, 15.25), (-1.677, 15.04), (-1.504, 14.971), (-1.359, 15.01), (-1.211, 15.12), (-1.026, 15.35), (-.858, 15.61), (-.732, 15.86), (-.586, 16.32), (-.461, 16.85), (-.374, 17.49), (-.334, 18.3)],
            rear=[(-2.42, 24.4), (-2.36, 26.6), (-2.259, 28.69), (-2.164, 29.17), (-2.029, 29.67), (-1.895, 30.07), (-1.769, 30.29), (-1.613, 30.346), (-1.469, 30.256), (-1.290, 29.90), (-1.139, 29.49), (-.984, 29.0), (-.804, 28.47), (-.655, 28.03), (-.524, 27.74), (-.426, 27.34), (-.334, 26.5)], run=(1.9, 2.8))
BF = dict(x0=14.95, x1=30.36)
# ---- landing gear (M, A: axles, tyres, track, wheelbase, struts, leg slot and belly door (plan view); E: hinge points, chosen so that the wheels lie in the wells).
# FDM: struts fully extended, the axle heights are gear.*.axle_extended of fdm/fdm.json (the only leg lengths of the model: after a change there set them here and build again); bogie_axle: distance of neighbouring axles
FDM = dict(nose=dict(axle_extended=[5.89, 0., -4.158], tyre_radius=.3935, tyre_w=.330, rim=.165, twin_spacing=.61), main=dict(axle_extended=[24.18, 3.66, -4.175], tyre_radius=.508, tyre_w=.368, rim=.250, twin_spacing=.86, bogie_axle=1.14, axles=2))
GEAR = dict(main=dict(hinge=(24.05, 4.02, -.95), up=(24.36, None, None), tilt=11., r=.155, flight_tilt=10., well_tilt=-4., trunnion=(-.72, .44), slg=((24.14, 3.77, -3.22), (-.72, 0., .13), .042), ram=(24.45, 2.62, -1.06),
                      braces=[dict(n="Fwd", U=(22.95, 2.55, -1.34), s=1.62, dx=-.08, f=.50, bend=(0, -1, .1)), dict(n="Aft", U=(24.74, 2.58, -1.20), s=1.56, dx=.09, f=.50, bend=(0, -1, .1))]),
            nose=dict(hinge=(5.86, 0., -1.72), ang=98., roof=-.815, roof_aft=(4.75, -.62)))
MB = (22.96, 25.76, .15, 1.71)                                                                         # belly door over the wheels (M): x0, x1, hinge line, outer edge
LEGDOOR = [(23.62, 1.71), (23.58, 2.3), (23.50, 3.42), (24.60, 3.42), (24.66, 2.3), (24.70, 1.71)]                 # piece of the lower skin carried by the leg, seen from below (x, y);  HINGED: the part outboard of it, hinged on the wing;  STRUTDOOR: over the front brace (E)
HINGED = [(23.50, 3.42), (23.53, 4.26), (24.50, 4.26), (24.60, 3.42)]; STRUTDOOR = [(22.98, 2.10), (22.98, 2.92), (23.53, 2.92), (23.58, 2.10)]; SLOT_TOP = -1.60; SLOT_EDGE = (-1.53, -1.37)
WELL = dict(slot=(23.58, 24.70), bay=(22.86, 25.86, -.655, .11))                                       # slot: range in x used by the paint;  bay: x0, x1, ceiling, keel beam
NB = (2.68, 5.98, .49); NB_F, NB_A = (2.68, 4.72, .49), (4.72, 5.98, .49)                             # nose wheel bay (M: side view): front doors close again, rear doors stay open
# ---- wing details
TWIST = [[0, .10, .35, .70, 1.], [2.6, 2.2, .9, -.2, -1.2]]; CAMBER = [[0, .10, .28, .5, .8, 1., 1.0], [.006, .010, .016, .018, .018, .014, .004]]; RF = (.30, .22)
TRACKS = [3.72, 5.90, 9.18, 12.50]; TRX = [26.24, 27.30, 27.66, 28.57]; TRF = [24.80, 22.42, 22.72, 24.56]; TRACK_W = [.46, .36, .34, .32]; TRACK_D = [.30, .40, .36, .32]; TRACK_FLAP = [0, 0, 1, 1]          # M (the drawing takes the innermost fairing forward across the slot of the leg to 21.70; here it begins behind the slot)
GSLOT = (23.54, 24.72, 4.26); TRACK_L = [3.0, 3.2, 3.1, 3.0]
AFT_LAP, AFT_NOSE = .11, .15; SLAT_DEG = (20., 30.); SLAT_ARC, SLAT_IN = 1.0, 40.; KRU = (.10, 1.02, 118., None)
AIL_TAB, AIL_TAB_GEAR = .30, -.55
# flap movement over the needle reading (E: shape of the tracks; the angles of the surfaces are not published)
FLAP_RUN = dict(deg=[0, 1, 5, 15, 20, 25, 30], turn=[0, .8, 4.5, 14, 19, 24, 29.5], aft=[0, .10, .23, .35, .39, .42, .44], down=[0, .012, .042, .10, .13, .16, .19], tab_turn=[0, .4, 4, 11, 14, 17, 21], tab_aft=[0, .02, .06, .11, .125, .14, .15], tab_down=[0, 0, .005, .014, .019, .026, .032], pod=(.45, .7))
# ---- engine RB211-535E4: long cowl with one common nozzle (the drawing shows the PW2037: pylon M; place and length ../../shape.py; lines of the cowl after width, height, length and fan diameter, E).
# st: joints inlet / fan cowl / sleeve, end of the cowl;  fix: the sleeve of the reverser ends at st[2], the nozzle behind it stays where it is
_f = lambda h, m, xm, tail: [(round(x, 3), round(h + (m - h) * v, 4)) for x, v in [(xm * a, b) for a, b in ((0, 0), (.01, .118), (.025, .183), (.05, .272), (.10, .392), (.20, .551), (.30, .667), (.45, .796), (.60, .889), (.80, .969), (1., 1.))]] + tail
NAC = dict(rev="cascade", mixed=True, fix=True, nb=22, rf=.941, fan=1.28, tip=.74, st=[1.00, 2.20, 3.92, 5.56], xb=.12, dy=-.09, dz=-.03, pitch=1.0, toe=1.6, throat=dict(top=.872, bot=.868, out=.870, **{"in": .870}), sweep=.55, lipl=.33, pyn=-.04, pyr=.60,
           top=_f(.955, 1.285, 1.70, [(2.2, 1.274), (2.7, 1.236), (3.2, 1.175), (3.7, 1.097), (4.2, 1.008), (4.7, .915), (5.2, .824), (5.56, .765)]),
           bot=_f(.950, 1.330, 1.70, [(2.2, 1.315), (2.7, 1.265), (3.2, 1.191), (3.7, 1.102), (4.2, 1.005), (4.7, .908), (5.1, .832), (5.44, .765)]),
           out=_f(.950, 1.230, 1.65, [(2.2, 1.218), (2.7, 1.184), (3.2, 1.130), (3.7, 1.062), (4.2, .983), (4.7, .899), (5.15, .823), (5.50, .765)]),
           core=[(3.45, .690), (3.90, .610), (4.30, .520)], plug=[(3.95, .30), (4.35, .27), (4.80, .16), (5.05, .07)],
           chine=[], rails=[(0, 2.75, 3.98, .04, .52), (180, 2.65, 3.90, .05, .26)],
           pyl=.345, pyl_y=.06, pyt=[(.78, 1.20), (1.0, 1.31), (1.3, 1.41), (1.6, 1.48), (2.0, 1.525), (2.8, 1.545), (3.6, 1.545)], pyb=[(5.56, .80), (5.9, .70), (6.4, .74), (6.9, .90), (7.4, 1.08), (8.0, 1.28)],
           hw=[(.78, .05), (.86, .13), (1.05, .20), (1.4, .27), (1.9, .32), (2.8, .345), (4.5, .35), (5.5, .33), (6.3, .26), (7.2, .15), (8.1, .05)])
NAC["in"] = NAC["out"]
ELEV_TAB_GEAR = -.75
# ---- small hardware: E unless noted
SPOTS = dict(
    VHF=[(12.6, 0), (30.4, 180), (12.0, 180)], SMALL=[(8.0, 0, .13), (33.2, 0, .20), (8.4, 180, .12), (9.2, 180, .11), (9.9, 180, .11)], GPS=[(16.2, -3), (16.8, 3)], TCAS=[(7.2, 0), (10.8, 180)], ADF=[18.2, 19.6], MARK=(33.0, 180), RA=[12.6, 13.1, 13.6],
    PITOT=[(2.20, -.62, -1), (2.20, -.92, -1), (2.20, -.62, 1), (2.20, -.92, 1)], AOA=[(2.75, -.42, -1), (2.75, -.42, 1)], TAT=[(3.35, .02, -1)], FEEL=None,
    STAT=[(8.1, -.92, 1), (8.1, -1.08, 1), (8.1, -1.24, 1)], BEACON=[(17.6, 0), (19.0, 180)], SCAN=[(15.6, -.05)], NOSE_VG=[],
    DRAIN=[(12.5, .17), (36.9, .17)], SKID=(39.2, .70, .17, .10), PACK=(17.95, .95, .27, 1.20, .20), RETR=None, WING_VG=None,
    LAND=(2.06, 2.42, -.080, .070), NAV=(18.02, 18.32, 18.70), TAIL_LIGHT=(None, (46.55, 0.)),
    SERV=[(6.55, -.95, 1, .60, .52, "EXTERNAL POWER 115V 400HZ"), (37.3, -.92, 1, .32, .28, "POTABLE WATER"), (38.9, -.78, 1, .50, .40, "WASTE"), (7.6, .85, 1, .24, .22, "OXYGEN"), (15.05, -1.86, 1, .24, .22, "HIGH PRESSURE AIR"), (14.6, -.72, 1, .36, .34, "GROUND AIR"), (33.6, -1.25, 1, .30, .26, "PRESSURE RELIEF")],
    WGRAV=None, FUELC=(24.9, 11.0), VENT=(27.6, 16.4), OUTFLOW=(37.6, -1.15, -1), JOINTS=[3.75, 8.22, 11.63, 16.2, 21.1, 26.4, 31.0, 35.0, 39.65])
PACK_MAT = "gear_dark"                                                                                # belly is black
SPAR_F, SPAR_R, SKIN_J, WINGLET = [.17, .16, .16, .165, .18], [.24, .21, .18, .15], (6.48,), False
TYRE = "H40x14.5-19  24PR  225MPH"                                                                       # main tyre (A)
LAND_OUT = .075                                                                                        # landing lights in the wing root aim that far outboard (E), so that the beam passes the body
PAINT = dict(title=(0, 1.10), start=6.45, reg=(35.0, -.68), type=(33.4, 1.05), scale=.86, fin=.60, nac_x=1.60, tip=.10, nose_y=.45)
FIN_T = [(1.6, .640), (3., .570), (5., .470), (7., .370), (8.5, .296), (9.05, .268)]                    # height, thickness of the fin (M: front view)
HORN_R = (8.99, 9.075, 0.); TIP_E = 7.49                                                                 # the rudder ends below a fixed tip cap (E); joint of the tailplane tip (M)
LINING = (1.10, 3.95, -.80); DOOR_WIN = (.17, .28, .60)                                                  # dark lining behind the flight deck: x0, x1, floor;  door window: width, height, centre above the axis
