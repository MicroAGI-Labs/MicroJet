"""747-400: what the exterior needs besides ../../shape.py.  M = measured on Boeing's drawing (trace/b747-400.json, z = drawing height - 6.314 in the side view), A = airport manual D6-58326-1, S = body station of the usual descriptions (x = station * .0254 - 2.29), E = estimate from the usual layout of the type."""
import numpy as np
TYPENAME = "747-400"
# ---- body (M): doors name: (x centre, width, z sill, z top, kind "A" passenger/service door);  U: upper deck
DOORS = {n + s: (x, 1.067, -.983, .896, "A") for n, x in (("1", 9.497), ("2", 18.793), ("3", 30.604), ("4", 40.77), ("5", 55.141)) for s in "LR"}
DOORS.update({"U" + s: (15.24, 1.067, 1.788, 3.668, "A") for s in "LR"})
CARGO = {"Fwd": (13.338, 2.642, -3.189, -1.564), "Aft": (45.087, 2.642, -2.947, -1.322), "Bulk": (48.692, 1.219, -2.701, -1.276)}                       # right side: x centre, width, z0, z1
_l = [1.344, 2.017, 2.519, 3.025, 3.551, 4.057, 4.572, 5.07, 5.559, 6.09, 6.612, 7.106, 7.604, 8.118, 10.727, 11.204, 11.73, 12.232, 12.751, 13.253, 13.771, 14.245, 14.763, 15.281, 15.8, 16.294, 16.82, 17.306, 19.869, 20.342, 20.857, 21.408, 21.893, 22.391, 22.914, 23.408, 23.922, 24.44, 24.942, 25.452, 26.444, 27.501, 28.497, 28.999, 32.297, 32.86, 33.428, 33.983, 34.542, 35.08, 35.54, 36.08, 36.59, 37.07, 37.58, 38.09, 38.60, 39.11, 39.62,
      42.12, 42.63, 43.14, 43.66, 44.18, 44.70, 45.219, 45.733, 46.207, 46.741, 47.223, 47.745, 48.786, 49.268, 49.79, 50.272, 50.798, 51.313, 51.823, 52.312, 52.839, 53.317, 53.839]                                           # behind the outer engine of the drawing the pitch of the row is carried on
_u = [9.706, 10.2, 10.727, 11.212, 11.718, 12.249, 12.755, 13.237, 13.796, 14.265, 16.31, 16.82, 17.314, 17.824, 18.347, 18.845, 19.371, 19.865, 20.355, 20.885, 21.387]
WIN = {s: [(x, -.045) for x in _l] + [(x, 2.636) for x in _u] for s in "LR"}; WIN_W, WIN_H, WIN_R = .275, .385, .110
# cockpit (M): curved windshield and two side windows on each side, glass that follows the smooth nose.  PANE_CURVES: corners, front pane in the plan view (x, y), side panes in the side view (x, z);  PANES: corners in space for the wipers
PANE_CURVES = [("plan", [(4.356, .025), (4.446, .419), (4.80, .74), (5.10, .950), (5.489, .772), (5.13, .42), (4.993, .025)]),
               ("side", [(5.173, 2.651), (5.745, 2.594), (5.764, 3.096), (5.552, 3.096)]), ("side", [(5.806, 2.588), (6.262, 2.542), (6.262, 3.096), (5.832, 3.096)])]
PANE_R = [[.05, .30, .30, .06, .06, .25, .04], .055, .055]; PANE_X = (3.9, 6.7)
PANES = [[(4.36, .03, 2.575), (4.99, .03, 3.096), (5.49, .772, 3.096), (5.10, .95, 2.66)], [(5.173, .973, 2.651), (5.552, .772, 3.096), (5.764, .882, 3.096), (5.745, 1.24, 2.594)]]
RADOME = 1.10; NOSE_J = (8.90, 3.0, 2.3, 9.9); TBELLY = (62.4, 64.4, 66.4); NOSE_KNOTS = [0, .05, .2, .5, .9, 1.3, 1.8, 2.5, 3.3, 4.1, 4.7, 5.3, 6.0, 7.0, 8.4, 10.0, 11.8, 13.9]
HALF_TIP = [(0, 0), (.01, .100), (.02, .143), (.04, .204), (.07, .270), (.1, .322), (.15, .393), (.2, .453), (.3, .565), (.4, .676)]                  # the plan view comes to a sharper point than the side view (E)
NT = 13.9; NT_CROWN = 13.9; XTT = 57.6; XTB = 44.2; XTH = 47.6; TAIL_N = (12, 12, 12)                                 # the main body is constant between these stations (nose; tail: top, bottom, sides)
# upper deck (M): height of its crown, crown line down to the main body (its rear end smoothed), radius of the upper circle over x (front view: 2.45 at the largest section; nose: from the corners of the windows)
CROWN_N = 4.36; HUMP = [(18.4, 4.36), (19.0, 4.358), (19.6, 4.352), (20.5, 4.34), (21.5, 4.322), (22.6, 4.282), (23.6, 4.227), (24.6, 4.155), (25.6, 4.064), (26.6, 3.956), (27.4, 3.857), (28.0, 3.772), (28.6, 3.68), (29.2, 3.60), (29.8, 3.545), (30.4, 3.51), (31.2, 3.495)]
DECK = [(0, .25), (1., .80), (2.5, .95), (4.0, 1.0), (5.0, 1.05), (5.7, 1.13), (6.3, 1.29), (7.5, 1.58), (9.0, 1.90), (10.5, 2.17), (12., 2.36), (13.5, 2.45), (28., 2.45), (31.2, 2.7)]
# end of the body (M): narrow blunt end; the APU blows out of the oval opening
TAIL_LINES = dict(keel=[(67.40, 1.152), (67.66, 1.185), (67.96, 1.30), (68.23, 1.56), (68.47, 1.93), (68.66, 2.28)], half=[(67.5, .484), (68.0, .37), (68.3, .30), (68.66, .20)], crown=[(67.4, 3.712), (67.67, 3.69), (67.98, 3.60), (68.16, 3.49), (68.3, 3.36), (68.45, 3.18), (68.66, 2.90)])
TAIL_END = [(68.47, 1.5), (68.46, 2.2), (68.44, 2.6), (68.41, 3.0), (68.39, 3.5)]; TAIL_BAND = [(68.10, 1.0), (68.10, 2.0), (68.08, 2.8), (68.05, 3.9)]
APU_IN = (64.4, .62, 1.62, 1.90, "R")                                                                 # air inlet door of the APU (E)
# ---- wing-to-body fairing (M: front view, side view): cross-section as half outline (y, z) from the keel up, front and rear edge in the side view (z, x)
FAIR = dict(kind="section", x0=16.74, x1=40.86, top=-.27, sec=[(0, -3.755), (1.0, -3.755), (1.89, -3.752), (2.03, -3.742), (2.15, -3.732), (2.27, -3.71), (2.42, -3.66), (2.57, -3.615), (2.72, -3.53), (2.85, -3.43), (2.97, -3.31), (3.08, -3.19), (3.20, -3.05), (3.31, -2.88), (3.38, -2.68), (3.42, -2.4), (3.42, -2.0), (3.40, -1.5), (3.36, -1.0), (3.30, -.5), (3.20, 0.)],
            front=[(-3.75, 18.87), (-3.70, 18.58), (-3.64, 18.23), (-3.58, 17.94), (-3.49, 17.63), (-3.39, 17.32), (-3.31, 17.11), (-3.2, 16.93), (-3.06, 16.81), (-2.84, 16.74), (-2.63, 16.81), (-2.5, 16.91), (-2.37, 17.06), (-2.23, 17.25), (-1.96, 17.73), (-1.83, 17.97), (-1.66, 18.27), (-1.51, 18.6), (-1.32, 18.98), (-1.0, 19.41), (-.83, 19.66), (-.64, 19.98), (-.49, 20.32), (-.36, 20.68), (-.27, 21.5)],
            rear=[(-3.75, 38.6), (-3.65, 39.0), (-3.54, 39.43), (-3.45, 39.87), (-3.3, 40.27), (-3.18, 40.53), (-3.06, 40.69), (-2.92, 40.79), (-2.75, 40.86), (-2.6, 40.86), (-2.42, 40.80), (-2.27, 40.68), (-2.1, 40.48), (-1.99, 40.32), (-1.91, 40.17), (-1.82, 39.88), (-1.6, 39.3), (-1.3, 38.6), (-1.0, 38.0), (-.6, 37.3), (-.27, 36.8)], run=(2.6, 3.6))
BF = dict(x0=16.74, x1=40.86)
# ---- landing gear (M, A: axles, tyres, track, wheelbase; S: ends of the bays; E: hinge points, chosen so that the wheels lie in the wells).
# FDM: struts fully extended, the axle heights are gear.*.axle_extended of fdm/fdm.json (the only leg lengths of the model: after a change there set them here and build again); bogie_axle: distance of neighbouring axles
_t = dict(tyre_radius=.6225, tyre_w=.483, rim=.262, twin_spacing=1.118, bogie_axle=1.47, axles=2)
FDM = dict(nose=dict(axle_extended=[7.75, 0., -5.798], tyre_radius=.6225, tyre_w=.432, rim=.262, twin_spacing=.914), main=dict(axle_extended=[31.82, 5.50, -5.653], **_t), body=dict(axle_extended=[34.89, 1.92, -5.653], **_t))
# main: wing gear, folds inboard into the bay ahead of the body gear, the bogie turned by about the angle at which it hangs in the air (flight_tilt; well_tilt: in the bay);  body: folds forward
GEAR = dict(main=dict(hinge=(31.62, 5.28, -1.62), up=(30.43, None, None), tilt=10., r=.215, flight_tilt=53., well_tilt=52., door_act=(.08, .25), trunnion=(-.75, .50), slg=((31.62, 5.36, -3.75), (-.62, 0., .17), .050), ram=(31.95, 3.75, -1.53),
                      braces=[dict(n="Fwd", U=(30.28, 3.35, -2.05), s=2.10, dx=-.10, f=.50, bend=(0, -.55, .83)), dict(n="Aft", U=(32.35, 3.42, -1.85), s=2.02, dx=.11, f=.50, bend=(0, -.6, .8))]),
            body=dict(hinge=(34.89, 1.92, -2.55), pivot=(36.03, 1.92, -2.60), ang=77.5, r=.215, flight_tilt=7., well_tilt=-10., slg=((34.62, 1.92, -4.05), (-.62, 0., .17), .050), drag=dict(U=(33.75, 1.92, -1.12), s=1.30, f=.47, bend=(-.6, 0., -.75)), ram=(34.10, 1.36, -1.20), horn=(-.25, -.56, .22)),
            nose=dict(hinge=(7.72, 0., -2.74), ang=104., roof=-1.20))
MB = (29.26, 31.705, .085, 3.14)                                                                        # belly door over the wheels of the wing gear: x0, x1, hinge line, outer edge (E)
LEGDOOR = [(30.73, 3.14), (30.73, 3.5), (30.74, 5.05), (32.36, 5.05), (32.50, 3.5), (32.56, 3.14)]                  # piece of the lower skin carried by the leg, seen from below (x, y);  HINGED: the part outboard of it, hinged on the wing;  STRUTDOOR: over the front brace (E)
HINGED = [(30.74, 5.05), (30.78, 5.86), (32.20, 5.86), (32.36, 5.05)]; STRUTDOOR = [(30.05, 3.50), (30.05, 4.50), (30.71, 4.50), (30.73, 3.50)]; SLOT_TOP = -2.62; SLOT_EDGE = (-2.72, -2.55)
WELL = dict(slot=(30.82, 32.56), bay=(29.14, 31.735, -1.27, .05))                                      # slot: range in x used by the paint;  bay: x0, x1, ceiling, keel beam
BB = dict(x0=31.745, x1=36.22, y0=.62, y1=2.80, ys=1.86, roof=-.825, xd=34.52)                                    # bay of the body gear: x0, x1, y0, y1, ceiling;  ys: joint of the inner and outer doors;  xd: the front doors reach from x0 to here and close again, the ones behind stay open (S, E)
NB = (3.92, 8.25, .74); NB_F, NB_A = (3.92, 6.68, .74), (6.68, 8.25, .74)                             # nose wheel bay (E): front doors close again, rear doors stay open
# ---- wing details
TWIST = [[0, .10, .35, .70, 1.], [2.4, 2.0, .8, -.4, -1.6]]; CAMBER = [[0, .10, .28, .5, .8, 1., 1.0], [.006, .010, .014, .016, .016, .013, .004]]; RF = (.45, .24)
TRACKS = [6.05, 9.00, 14.87, 18.86]; TRX = [38.40, 39.40, 41.30, 43.80]; TRF = [32.3, 33.4, 36.0, 38.6]; TRACK_W = [.68, .66, .62, .58]; TRACK_D = [.50, .56, .56, .50]; TRACK_FLAP = [0, 0, 1, 1]          # M (front view: places, widths; plan: rear ends)
GSLOT = (30.05, 32.6, 5.90); TRACK_L = [3.0, 3.2, 3.1, 3.0]
AFT_LAP, AFT_NOSE = .13, .18; VANE = dict(rear=.36, h=.50, gap=.014)                                      # VANE: front element of the triple slotted flaps: its rear edge as share of the way from the front of the opening to the aft element, height as share of the wing's thickness, distance of the main element
SLAT_DEG = (12., 25.); SLAT_ARC, SLAT_IN = 1.0, 40.; KRU = (.29, 1.00, 124., 140.); KRU_AT = [(0., 12.)] * 8 + [(12., 25.)] * 5       # KRU: front and rear edge in the lower skin (share of the drawn line), turn when out, turn of the bull nose;  KRU_AT: slat reading over which each panel moves: flaps 1 the inner two groups, flaps 5 the outer one
AIL_TAB, AIL_TAB_GEAR = .30, -.55
# flap movement over the needle reading (E: shape of the tracks; the angles of the surfaces are not published)
FLAP_RUN = dict(deg=[0, 1, 5, 10, 20, 25, 30], turn=[0, .5, 3.5, 8, 17, 21.5, 26], aft=[0, .07, .21, .29, .37, .40, .42], down=[0, .010, .028, .045, .080, .100, .120], tab_turn=[0, .3, 4, 8, 15, 18, 21], tab_aft=[0, .02, .055, .08, .11, .12, .13], tab_down=[0, 0, .003, .007, .012, .015, .018],
                vane_turn=[0, 0, -2, -4, -8, -10, -12], vane_aft=[0, 0, -.04, -.075, -.13, -.15, -.16], vane_down=[0, 0, -.02, -.05, -.10, -.12, -.13], pod=(.45, .7))
# ---- engine CF6-80C2B1F (the drawing shows the PW4000: pylons M, place of the lip from ../../shape.py; lines of the nacelle after the published lengths and diameters in ../engines, E)
NAC = dict(rev="cascade", mixed=False, nb=38, rf=1.181, fan=1.36, tip=.80, span=True, st=[1.02, 2.38, 4.23, 4.23], xb=.12, dy=.0, dz=.0, pitch=1.0, toe=1.8, throat=dict(top=1.115, bot=1.110, out=1.115, **{"in": 1.112}), sweep=0., lipl=.40, pyn=-.05, pyr=.55,
           top=[(0, 1.195), (.02, 1.232), (.05, 1.258), (.1, 1.283), (.2, 1.311), (.3, 1.329), (.5, 1.351), (.8, 1.367), (1.2, 1.375), (1.7, 1.373), (2.2, 1.356), (2.6, 1.330), (3.0, 1.293), (3.4, 1.247), (3.8, 1.193), (4.1, 1.147), (4.23, 1.126)],
           bot=[(0, 1.180), (.02, 1.214), (.05, 1.238), (.1, 1.262), (.2, 1.291), (.3, 1.311), (.5, 1.338), (.8, 1.360), (1.2, 1.375), (1.7, 1.378), (2.2, 1.362), (2.6, 1.334), (3.0, 1.294), (3.4, 1.245), (3.8, 1.187), (4.0, 1.155), (4.11, 1.136)],
           out=[(0, 1.190), (.02, 1.224), (.05, 1.249), (.1, 1.273), (.2, 1.301), (.3, 1.320), (.5, 1.343), (.8, 1.359), (1.2, 1.366), (1.7, 1.364), (2.2, 1.348), (2.6, 1.323), (3.0, 1.287), (3.4, 1.241), (3.8, 1.187), (4.05, 1.148), (4.17, 1.130)],
           core=[(4.23, .935), (4.70, .865), (5.20, .770), (5.70, .660), (6.05, .582), (6.29, .530)], plug=[(5.75, .400), (6.29, .345), (6.70, .220), (7.10, .095), (7.36, .030)],
           chine=[1], chine_a=48, chine_x=1.05, chine_l=.95, chine_h=1.0, rails=[(0, 2.9, 4.34, .05, .74), (180, 2.8, 4.30, .06, .32)],
           pyl=.43, pyl_y=0., pyt=[(1.45, 1.345), (1.75, 1.43), (2.1, 1.50), (2.6, 1.585), (3.2, 1.68), (4.2, 1.80), (5.4, 1.96)], pyb=[(6.29, .43), (6.9, .37), (7.55, .37), (7.85, .52), (8.15, .66), (8.6, .82), (9.2, 1.02), (9.8, 1.22)],
           hw=[(1.45, .05), (1.55, .14), (1.8, .24), (2.2, .32), (2.8, .39), (3.5, .43), (4.5, .435), (5.6, .43), (6.8, .39), (7.8, .32), (9.0, .20), (10.0, .06)])
NAC["in"] = [(x, r + .004) for x, r in NAC["out"]]
ELEV_TAB_GEAR = -.75
# ---- small hardware: E unless noted
SPOTS = dict(
    VHF=[(23.4, 0), (43.6, 180), (15.2, 180)], SMALL=[(12.3, 0, .13), (52.0, 0, .20), (10.2, 180, .12), (11.3, 180, .11), (12.4, 180, .11)], GPS=[(20.2, -3), (20.8, 3)], TCAS=[(11.2, 0), (13.6, 180)], ADF=[33.6, 35.4], MARK=(45.6, 180), RA=[14.0, 14.5, 15.8, 16.3], SATCOM=[(38.6, 0, 1.50, .36, .24)],
    PITOT=[(3.05, -.72, -1), (3.05, -1.02, -1), (3.05, -.72, 1), (3.05, -1.02, 1)], AOA=[(3.75, -.62, -1), (3.75, -.62, 1)], TAT=[(4.2, .62, -1)], FEEL=.95,
    STAT=[(11.4, -1.55, 1), (11.4, -1.71, 1), (11.4, -1.87, 1)], BEACON=[(16.3, 0), (27.4, 180)], SCAN=[(19.7, .52)], NOSE_VG=[],
    DRAIN=[(17.0, .22), (52.4, .22)], SKID=None, PACK=(18.75, 1.15, .36, 1.70, .28), RETR=None, WING_VG=None,
    LAND=(3.86, 4.44, -.070, .066), NAV=(29.85, 30.30, 30.95), TAIL_LIGHT=(None, (67.75, 0.)),
    SERV=[(8.95, -1.05, 1, .60, .52, "EXTERNAL POWER 115V 400HZ"), (54.6, .45, 1, .32, .28, "POTABLE WATER"), (57.4, -.62, 1, .52, .42, "WASTE"), (12.0, 1.05, 1, .24, .22, "OXYGEN"), (28.3, .98, 1, .24, .22, "HIGH PRESSURE AIR"), (27.2, -.45, 1, .36, .34, "GROUND AIR"), (43.6, -1.45, 1, .32, .28, "PRESSURE RELIEF")],
    WGRAV=None, FUELC=(35.2, 16.6), VENT=(46.2, 28.6), OUTFLOW=(56.4, -.95, -1), JOINTS=[7.87, 10.92, 16.54, 23.11, 29.24, 35.31, 41.94, 47.52, 53.11, 57.66, 60.81, 64.2])
SPAR_F, SPAR_R, SKIN_J, WINGLET = [.13, .15, .16, .165, .18], [.30, .26, .22, .17], (11.95, 21.2), True
TYRE = "H49x19.0-22  32PR  235MPH"                                                                     # main tyre (A)
LAND_OUT = .085                                                                                        # landing lights in the wing root aim that far outboard (E), so that the beam passes the body
PAINT = dict(title=(0, 1.22), start=31.0, reg=(57.6, 1.55), type=(46.9, 1.45), scale=1.45, fin=.60, nac_x=1.75, tip=.10, nose_y=.70)
TIP_Y = (31.62, -.066)                                                                                    # winglet: drawn 65.06 m from tip to tip, published 64.92 m (at the greatest weight on the ground)
FIN_FIX = dict(fillet=[(3.49, 53.07), (3.62, 53.78), (3.82, 54.56), (4.10, 55.23), (4.46, 55.83), (4.95, 56.44), (5.657, 57.296)])                          # fillet ahead of the fin (z, x), read again on the drawing
HORN_R = (12.55, 12.603, 0.)                                                                               # the rudder ends below a fixed tip cap (no balance horn)
FIN_T = [(4.5, 1.308), (6.74, 1.034), (8.97, .774), (11.19, .530), (13.2, .325)]                         # height, thickness of the fin (M: front view)
LINING = (3.95, 7.4, 1.70); DOOR_WIN = (.17, .30, .60)                                                  # dark lining behind the flight deck: x0, x1, floor;  door window: width, height, centre above the axis
