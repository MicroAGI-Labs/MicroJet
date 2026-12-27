"""787-9: what the exterior needs besides ../../shape.py.  M = measured on Boeing's drawing (trace/b787-9.json, z = drawing height - 5.472), A = airport manual D6-58333, E = estimate from the usual layout of the type."""
import numpy as np
TYPENAME = "787-9"; COMPOSITE = True                                                                          # composite barrels: no lap joints and rivet rows along the body
# ---- body (M): doors name: (x centre, width, z sill, z top, kind "A" passenger/service door)
DOORS = {n + s: (x, 1.067, -.361, 1.518, "A") for n, x in (("1", 6.305), ("2", 18.342), ("3", 35.41), ("4", 49.634)) for s in "LR"}
CARGO = {"Fwd": (11.004, 2.693, -2.32, -.618), "Aft": (43.296, 2.692, -2.32, -.618), "Bulk": (47.741, 1.016, -2.303, -1.048)}                      # right side: x centre, width, z0, z1
_l = [8.26, 8.87, 9.479, 10.089, 10.698, 11.308, 11.918, 12.527, 13.137, 13.747, 14.356, 14.966, 15.575, 16.185, 16.78, 19.828, 20.437, 21.047, 21.656, 22.266, 22.876, 23.485, 24.095, 24.704, 25.314, 25.924, 26.533, 27.143, 27.752, 28.362, 28.972, 29.581, 30.191, 30.8, 31.41, 32.02, 32.629, 33.239, 33.848,
      36.896, 37.505, 38.114, 38.724, 39.334, 39.943, 40.553, 41.162, 41.772, 42.382, 42.991, 43.601, 44.21, 44.82, 46.09, 46.75, 47.398, 48.02]
WIN = {s: [(x, .763) for x in _l] for s in "LR"}; WIN_W, WIN_H, WIN_R = .273, .468, .115
# cockpit: four panes that follow the smooth nose.  PANE_CURVES: outlines on the drawing (M), front pane in the plan view (x, y), side pane in the side view (x, z);  PANES: corners of the same panes for the wipers
PANE_CURVES = [("plan", [(1.611, .477), (1.712, .611), (1.84, .746), (1.96, .848), (2.044, .894), (2.119, .905), (2.248, .896), (2.581, .862), (2.614, .852), (2.629, .837), (2.627, .812), (2.609, .78), (2.426, .574), (2.301, .405), (2.138, .13), (2.084, .085), (2.026, .076), (1.579, .076), (1.524, .083), (1.492, .099), (1.47, .15), (1.483, .231), (1.532, .342)]),
               ("side", [(2.98, 1.071), (3.248, 1.028), (3.288, 1.014), (3.313, .994), (3.334, .946), (3.41, .636), (3.409, .593), (3.384, .56), (3.122, .43), (2.991, .393), (2.336, .45), (2.276, .462), (2.246, .48), (2.239, .499), (2.244, .522), (2.294, .59), (2.752, 1.029), (2.799, 1.06), (2.844, 1.076)])]
PANES = [[(1.48, .08, .45), (2.10, .08, 1.10), (2.62, .845, 1.10), (2.04, .893, .45)], [(2.24, 1.25, .48), (2.80, 1.10, 1.06), (3.33, 1.45, 1.0), (3.40, 1.70, .60)]]
RADOME = 1.12; NOSE_KNOTS = [0, .05, .2, .5, .9, 1.2, 1.5, 1.9, 2.4, 3.1, 4.1, 5.3, 6.6, 8.0, 9.2, 10.3]
NOSE_J = (6.95, 1.95, 1.72, 7.75); TBELLY = (55.2, 56.9, 58.6)                                                 # joints and panels of the nose, access doors below the tail (E)
NT = 10.4; NT_CROWN = 12.0; KEEL_SKIP = (3.9, 6.9); XTT = 45.9; XTB = 45.2; XTH = 45.4; TAIL_N = (10, 11, 11)                                         # the body is constant between these stations (nose; tail: top, bottom, sides)
# end of the body: cut square, the APU blows out to the rear; the last 1.6 m are bare titanium (M)
TAIL_LINES = dict(keel=[(61.0, .231), (62.0, .540)], half=[(61.0, .478), (62.0, .235)], crown=[(60.4, 1.385), (61.2, 1.203), (62.0, 1.005)])
TAIL_END = [(61.985, .50), (61.985, .62), (61.985, .78), (61.985, .92), (61.985, 1.04)]; TAIL_BAND = [(60.42, .0), (60.42, .35), (60.42, .70), (60.42, 1.05), (60.42, 1.42)]
APU_IN = (58.65, .66, 1.36, 1.62, "R")                                                                       # air inlet door of the APU, top right beside the fin (M: plan)
# ---- wing-to-body fairing (M): cross-section as half outline (y, z) from the keel up, front and rear edge in the side view (z, x)
FAIR = dict(kind="section", x0=19.20, x1=38.06, top=-.20, sec=[(0, -3.152), (.9, -3.152), (1.62, -3.148), (1.828, -3.13), (2.098, -3.085), (2.39, -2.99), (2.552, -2.89), (2.669, -2.79), (2.77, -2.68), (2.90, -2.54), (3.05, -2.37), (3.16, -2.18), (3.20, -1.98), (3.195, -1.70), (3.165, -1.30), (3.11, -.90), (3.03, -.50), (2.92, -.10), (2.78, .30)],
            front=[(-3.15, 21.3), (-2.98, 20.6), (-2.8, 20.019), (-2.6, 19.50), (-2.4, 19.29), (-2.2, 19.218), (-2.0, 19.248), (-1.8, 19.341), (-1.6, 19.484), (-1.4, 19.672), (-1.2, 19.908), (-1.0, 20.194), (-.8, 20.524), (-.6, 20.894), (-.4, 21.304), (-.2, 21.775)],
            rear=[(-3.15, 35.6), (-3.0, 36.55), (-2.8, 37.65), (-2.6, 38.02), (-2.4, 38.03), (-2.2, 37.909), (-2.0, 37.732), (-1.8, 37.516), (-1.6, 37.265), (-1.4, 36.979), (-1.2, 36.649), (-1.0, 36.273), (-.8, 35.85), (-.6, 35.384), (-.4, 34.862), (-.2, 34.36)], run=(2.2, 3.2))
BF = dict(x0=19.20, x1=38.06)
# ---- landing gear (M, A: axles, tyres, track, wheelbase, braces, doors; E: hinge points, chosen so that the wheels lie in the wells).
# FDM: struts fully extended, the axle heights are gear.*.axle_extended of fdm/fdm.json (the only leg lengths of the model: after a change there set them here and build again); bogie_axle: distance of neighbouring axles
FDM = dict(nose=dict(axle_extended=[5.41, 0., -4.893], tyre_radius=.508, tyre_w=.406, rim=.205, twin_spacing=.737), main=dict(axle_extended=[31.24, 4.90, -4.964], tyre_radius=.686, tyre_w=.533, rim=.290, twin_spacing=1.524, bogie_axle=1.51, axles=2))
GEAR = dict(main=dict(hinge=(30.98, 4.88, -1.15), up=(31.22, None, None), tilt=10.9, r=.200, flight_tilt=10., well_tilt=-4., trunnion=(-.80, .52), slg=((30.98, 4.88, -3.74), (-.95, 0., .17), .055), ram=(31.60, 3.35, -1.24),
                      braces=[dict(n="Fwd", U=(29.45, 3.16, -1.78), s=2.05, dx=-.10, f=.50, bend=(0, -.55, .83)), dict(n="Aft", U=(31.78, 3.22, -1.50), s=1.98, dx=.11, f=.50, bend=(0, -.6, .8))]),
            nose=dict(hinge=(5.42, 0., -2.40), ang=103., roof=-1.10))
MB = (29.60, 32.92, .085, 2.42)                                                                        # belly door over the wheels: x0, x1, hinge line, outer edge (E)
LEGDOOR = [(30.36, 2.42), (30.31, 3.2), (30.20, 4.55), (31.78, 4.55), (31.94, 3.2), (32.00, 2.42)]                 # piece of the lower skin carried by the leg, seen from below (x, y);  HINGED: the part outboard of it, hinged on the wing;  STRUTDOOR: over the front brace
HINGED = [(30.20, 4.55), (30.24, 5.36), (31.56, 5.36), (31.78, 4.55)]; STRUTDOOR = [(29.45, 3.02), (29.45, 4.05), (30.24, 4.05), (30.31, 3.02)]; SLOT_TOP = -1.95; SLOT_EDGE = (-1.91, -1.61)
WELL = dict(slot=(30.30, 32.00), bay=(29.50, 33.02, -.68, .05))                                       # slot: range in x used by the paint;  bay: x0, x1, ceiling, keel beam
NB = (2.30, 5.548, .62); NB_F, NB_A = (2.30, 4.223, .62), (4.223, 5.548, .62)                         # nose wheel bay (M): front doors close again, rear doors stay open
# ---- wing details
TWIST = [[0, .10, .35, .70, 1.], [2.4, 2.0, .8, -.3, -1.5]]; CAMBER = [[0, .10, .28, .5, .8, 1., 1.0], [.006, .010, .016, .018, .018, .014, .004]]; RF = (.34, .22)
TRACKS = [8.80, 14.65, 19.00]; TRX = [34.73, 36.73, 38.50]; TRF = [31.0, 32.6, 34.78]; TRACK_W = [.43, .55, .54]; TRACK_D = [.42, .36, .30]; TRACK_FLAP = [0, 1, 1]          # M: places, lengths, widths
OVALS = [(10.70, 31.90, 33.57, .30, .20), (12.05, 32.25, 33.75, .30, .19)]                                   # small fairings over the hinges of the flaperon (M): y, x0, x1, width, depth
GSLOT = (29.45, 32.0, 5.36); TRACK_L = [3.0, 3.2, 3.1]
AFT_LAP, AFT_NOSE = .12, .16; SLAT_DEG = (21., 32.); SLAT_ARC, SLAT_IN = 1.0, 40.; KRU = (.10, 1.02, 118., None)                        # KRU: one plain panel between the inner slat and the pylon, without a bull nose
AIL_TAB, AIL_TAB_GEAR = .30, -.55
# flap movement over the needle reading (E: simple hinge below the wing, one slot; the angles are the names of the notches, not published)
FLAP_RUN = dict(deg=[0, 1, 5, 15, 20, 25, 30], turn=[0, 1, 5, 15, 20, 25, 30], aft=[0, .02, .08, .19, .245, .29, .33], down=[0, .004, .020, .062, .085, .11, .135], tab_turn=[0, 0, 0, 0, 0, 0, 0], tab_aft=[0, 0, 0, 0, 0, 0, 0], tab_down=[0, 0, 0, 0, 0, 0, 0], pod=(.45, .7))
# ---- engine GEnx-1B (M: side and plan view, brought to an axis that falls 1.1 deg and runs outboard .7 deg; E: fan position, spinner, duct).  chev: teeth of the fan nozzle, their depth (M)
NAC = dict(rev="cascade", mixed=False, nb=18, rf=1.411, fan=1.40, tip=.62, st=[1.28, 2.86, 5.76, 5.76], xb=.20, dy=.0, dz=.0, pitch=1.1, toe=.7, chev=(18, .33), throat=dict(top=1.352, bot=1.350, out=1.352, **{"in": 1.352}), sweep=1.05, lipl=.46, pyn=-.05, pyr=.55,
           top=[(0, 1.515), (.02, 1.546), (.05, 1.576), (.1, 1.614), (.15, 1.645), (.2, 1.672), (.3, 1.714), (.4, 1.749), (.6, 1.806), (.8, 1.851), (1.1, 1.905), (1.5, 1.959), (2, 2.0), (2.5, 2.009), (3, 1.980), (3.5, 1.916), (4, 1.852), (4.5, 1.791), (5, 1.707), (5.2, 1.661), (5.4, 1.608), (5.6, 1.545), (5.76, 1.496)],
           bot=[(0, 1.505), (.03, 1.566), (.1, 1.640), (.2, 1.694), (.4, 1.753), (.6, 1.794), (.9, 1.833), (1.3, 1.862), (1.8, 1.875), (2.3, 1.864), (2.8, 1.832), (3.3, 1.782), (3.8, 1.733), (4.3, 1.678), (4.8, 1.595), (5, 1.548), (5.2, 1.494), (5.4, 1.432), (5.56, 1.384)],
           out=[(0, 1.51), (.02, 1.548), (.05, 1.577), (.1, 1.605), (.2, 1.645), (.3, 1.677), (.5, 1.725), (.7, 1.760), (1, 1.799), (1.4, 1.832), (1.9, 1.852), (2.4, 1.845), (2.9, 1.816), (3.4, 1.770), (3.9, 1.715), (4.4, 1.637), (4.9, 1.537), (5.1, 1.495), (5.3, 1.455), (5.5, 1.414), (5.66, 1.375)],
           core=[(5.43, .905), (5.80, .810), (6.0, .755), (6.2, .695), (6.31, .660)], plug=[(5.85, .545), (6.4, .494), (7.0, .31), (7.6, .127), (7.86, .045)],
           chine=[1], chine_a=54, chine_x=1.08, chine_l=1.42, chine_h=1.15, rails=[(0, 4.0, 5.30, .05, .74), (180, 3.9, 5.30, .06, .36)],
           pyl=.50, pyl_y=-.17, pyt=[(1.93, 1.96), (2.2, 2.02), (2.5, 2.064), (3.0, 2.11), (3.5, 2.094), (4.0, 2.06), (5.0, 1.983), (5.7, 1.930)], pyb=[(6.31, .72), (6.6, .56), (7.2, .44), (8.0, .42), (8.8, .50), (9.4, .78), (9.9, 1.05), (10.4, 1.30)],
           hw=[(1.93, .05), (2.0, .13), (2.2, .22), (2.5, .30), (3.0, .39), (3.5, .44), (4.5, .485), (5.4, .50), (6.3, .49), (7.3, .42), (8.5, .29), (9.6, .15), (10.6, .05)])
NAC["in"] = [(0, 1.545), (.02, 1.605), (.05, 1.660), (.1, 1.706), (.2, 1.754), (.3, 1.788), (.5, 1.838), (.7, 1.875), (1, 1.913), (1.4, 1.945), (1.9, 1.961), (2.4, 1.953), (2.9, 1.919), (3.4, 1.867), (3.9, 1.805), (4.4, 1.723), (4.9, 1.621), (5.3, 1.521), (5.66, 1.430)]
ELEV_TAB_GEAR = -.75
# ---- small hardware: E unless noted
SPOTS = dict(
    VHF=[(12.4, 0), (41.3, 180), (14.6, 180)], SMALL=[(8.4, 0, .13), (46.8, 0, .18), (9.2, 180, .12), (10.2, 180, .11), (11.2, 180, .11)], GPS=[(17.4, -3), (18.0, 3)], TCAS=[(7.5, 0), (12.0, 180)], ADF=[], MARK=(40.4, 180), RA=[12.9, 13.4, 13.9], SATCOM=[(26.4, 0, 1.30, .36, .13), (32.8, 0, 2.6, 1.05, .20)],
    PITOT=[(2.75, -.52, -1), (2.75, -.85, -1), (2.75, -.52, 1)], AOA=[(3.25, -.02, -1), (3.25, -.02, 1)], TAT=[(3.55, .16, -1)], FEEL=None,
    STAT=[(8.6, -1.12, 1), (8.6, -1.28, 1), (8.6, -1.44, 1)], BEACON=[(23.5, 0), (26.4, 180)], SCAN=[(20.75, .30)], NOSE_VG=[],
    DRAIN=[(15.4, .19), (46.6, .19)], SKID=(49.3, .95, .22, .05), PACK=(21.05, 1.08, .33, 1.50, .26), RETR=None, WING_VG=(12.0, 24.0, 9, .22),
    LAND=(3.02, 3.50, -.075, .070), NAV=(27.10, 27.55, 28.20), TAIL_LIGHT=(None, (60.15, 0.)),
    SERV=[(6.95, -1.05, 1, .60, .52, "EXTERNAL POWER 115V 400HZ"), (8.35, -1.05, 1, .60, .52, "EXTERNAL POWER 115V 400HZ"), (48.9, .35, 1, .32, .28, "POTABLE WATER"), (50.2, -.62, 1, .50, .42, "WASTE"), (9.6, .85, 1, .24, .22, "OXYGEN"), (19.6, .95, 1, .24, .22, "HIGH PRESSURE AIR"), (18.6, -.45, 1, .36, .34, "GROUND AIR"), (44.9, -1.35, 1, .32, .28, "PRESSURE RELIEF")],
    WGRAV=None, FUELC=(29.6, 13.2), VENT=(38.0, 25.2), OUTFLOW=(45.9, -1.42, -1), JOINTS=[12.90, 19.05, 35.95, 45.60, 53.30])
SPAR_F, SPAR_R, SKIN_J, WINGLET = [.13, .15, .155, .165, .18], [.28, .23, .19, .15], (), True
TYRE = "50x20.0R22  34PR  235MPH"                                                                      # main tyre (A)
LAND_OUT = .075                                                                                        # landing lights in the wing root aim that far outboard (E), so that the beam passes the body
PAINT = dict(title=(0, 1.72), start=7.75, reg=(38.35, 1.62), type=(44.0, 1.62), scale=1.12, fin=.60, nac_x=2.05, tip=.10, nose_y=.52)
FIN_T = [(3.0, .668), (3.4, .648), (4., .616), (5., .562), (6., .506), (7., .452), (8., .398), (9., .342), (10., .288), (11., .228), (11.4, .116)]          # height, thickness of the fin (M: front view)
LINING = (1.40, 4.20, -.60); DOOR_WIN = (.20, .36, .62)                                                  # dark lining behind the flight deck: x0, x1, floor;  door window: width, height, centre above the axis
