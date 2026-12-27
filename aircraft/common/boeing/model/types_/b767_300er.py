"""767-300ER: what the exterior needs besides ../../shape.py.  M = measured on Boeing's drawing (trace/b767-300er.json, z = drawing height - 4.808; front view - 4.52), A = airport manual D6-58328, E = estimate from the usual layout of the type."""
import numpy as np
TYPENAME = "767-300ER"
# ---- body (M): doors name: (x centre, width, z sill, z top, kind "A" passenger/service door | "I" overwing exit); version with two doors and two overwing exits on each side, as drawn
DOORS = {n + s: v for n, v in (("1", (5.744, 1.067, -.329, 1.549, "A")), ("2", (22.867, .508, .082, 1.047, "I")), ("3", (23.984, .508, .082, 1.047, "I")), ("4", (42.427, 1.067, -.316, 1.562, "A"))) for s in "LR"}
CARGO = {"Fwd": (12.346, 1.759, -2.314, -.514), "Aft": (37.311, 1.797, -2.348, -.366), "Bulk": (40.634, .965, -2.207, -.942)}                      # x centre, width, z0, z1;  Bulk: on the left
CARGO_L = ("Bulk",)
_l = [7.268, 7.827, 8.386, 8.945, 9.504, 10.062, 10.621, 11.180, 11.739, 12.298, 12.856, 13.415, 13.974, 15.092, 15.650, 16.209, 16.768, 17.606, 18.165, 19.283, 20.400, 20.962, 21.520, 22.079, 24.695, 25.252, 25.810, 26.369, 26.928, 27.487, 28.046, 28.604, 29.163, 29.722, 30.281, 30.840, 31.399, 31.957, 32.516, 33.075, 33.634, 34.192, 34.751, 35.310, 35.869, 36.428, 36.986, 37.545, 38.104, 38.663, 39.222, 39.780, 40.339]
WIN = {s: [(x, .685) for x in _l] for s in "LR"}; WIN_W, WIN_H, WIN_R = .254, .356, .105
# cockpit panes as corners in space (M: plan and side view together); the glass is flat
PANES = [[(1.265, .096, .798), (1.642, .089, 1.180), (2.094, .711, 1.229), (1.777, .890, .796)],
         [(1.838, .993, .777), (2.184, .807, 1.244), (2.566, 1.141, 1.253), (2.361, 1.428, .641)],
         [(2.482, 1.497, .617), (2.671, 1.229, 1.236), (3.010, 1.454, 1.200), (3.010, 1.696, .693)]]
PANE_R = [[.03, .03, .05, .03], [.03, .04, .05, .04], [.04, .05, .05, .04]]
PANE_SOFT = (.012, .17); PANE_EDGE = True; PANE_REACH = (.40, .52)                                      # rounding between the flat panes and the body
RADOME = 1.025; NOSE_KNOTS = [0, .05, .2, .5, .9, 1.25, 1.55, 1.9, 2.4, 3.1, 4.1, 5.3, 6.6, 7.8, 9.0]
FZ_NOSE = [(0, .42), (.8, .395), (1.5, .365), (2.0, .37), (2.5, .418), (3.0, .465), (3.6, .495), (4.5, .52), (5.6, .535)]                                             # height of the widest place over the nose (share of the height)
NT = 9.0; XTT = 40.6; XTB = 37.4; XTH = 39.9; TAIL_N = (10, 11, 11)                                         # the body is constant between these stations (nose; tail: top, bottom, sides)
# end of the body: cut square, the APU blows out to the rear (M: side view; breadth of the last metres after the plan view, which shows a longer tail, drawn together to the length of the side view)
TAIL_LINES = dict(keel=[(52.94, .074), (53.324, .250), (53.664, .529)], half=[(51.0, 1.150), (51.5, 1.035), (52.0, .895), (52.45, .750), (52.95, .560), (53.40, .325), (53.664, .170)], crown=[(51.665, 1.583), (52.4, 1.385), (53.155, 1.158), (53.448, 1.015), (53.664, .886)])
TAIL_END = [(53.65, .50), (53.65, .61), (53.65, .70), (53.65, .80), (53.65, .92)]; TAIL_BAND = [(52.72, .0), (52.72, .35), (52.72, .65), (52.72, 1.0), (52.72, 1.32)]
APU_IN = (48.60, .80, 1.55, 1.85, "R")                                                                       # air inlet door of the APU beside the fin (E)
# ---- wing-to-body fairing (M): cross-section as half outline (y, z) from the keel up, front edge in the side view (z, x); rear edge E (not drawn)
FAIR = dict(kind="section", x0=17.10, x1=33.40, top=-.309, sec=[(0, -2.712), (.35, -2.705), (.80, -2.674), (1.20, -2.622), (1.50, -2.575), (1.842, -2.511), (2.0, -2.460), (2.20, -2.366), (2.384, -2.235), (2.463, -2.141), (2.50, -2.02), (2.52, -1.75), (2.535, -1.40), (2.54, -1.0), (2.54, -.60), (2.53, -.31), (2.515, 0.)],
            front=[(-2.71, 20.3), (-2.60, 19.75), (-2.48, 19.25), (-2.365, 18.70), (-2.318, 18.46), (-2.234, 18.156), (-2.126, 17.868), (-1.990, 17.597), (-1.826, 17.342), (-1.738, 17.246), (-1.635, 17.172), (-1.520, 17.127), (-1.402, 17.112), (-1.286, 17.127), (-1.179, 17.172), (-1.086, 17.246), (-1.014, 17.342), (-.749, 17.888), (-.556, 18.46), (-.437, 19.013), (-.364, 19.577), (-.325, 20.135)],
            rear=[(-2.71, 28.8), (-2.60, 30.3), (-2.48, 31.5), (-2.34, 32.45), (-2.18, 33.0), (-2.0, 33.30), (-1.82, 33.38), (-1.64, 33.30), (-1.46, 33.05), (-1.26, 32.6), (-1.06, 32.0), (-.86, 31.3), (-.66, 30.6), (-.48, 29.9), (-.33, 29.2)], run=(2.0, 3.0))
BF = dict(x0=17.10, x1=33.40)
# ---- landing gear (M, A: axles, tyres, track, wheelbase, struts; E: hinge points and doors, chosen so that the wheels lie in the wells).
# FDM: struts fully extended, the axle heights are gear.*.axle_extended of fdm/fdm.json (the only leg lengths of the model: after a change there set them here and build again); bogie_axle: distance of neighbouring axles
FDM = dict(nose=dict(axle_extended=[4.55, 0., -4.608], tyre_radius=.470, tyre_w=.356, rim=.203, twin_spacing=.64), main=dict(axle_extended=[27.31, 4.65, -4.505], tyre_radius=.584, tyre_w=.457, rim=.280, twin_spacing=1.14, bogie_axle=1.42, axles=2))
GEAR = dict(main=dict(hinge=(27.12, 4.76, -1.02), up=(27.36, None, None), tilt=10.7, r=.180, flight_tilt=-16., well_tilt=-8., trunnion=(-.76, .48), slg=((27.18, 4.60, -3.50), (-.80, 0., .15), .048), ram=(27.55, 3.30, -1.10),
                      braces=[dict(n="Fwd", U=(25.85, 3.16, -1.62), s=1.86, dx=-.09, f=.50, bend=(0, -1, .1)), dict(n="Aft", U=(27.90, 3.22, -1.35), s=1.80, dx=.10, f=.50, bend=(0, -1, .1))]),
            nose=dict(hinge=(4.52, 0., -2.00), ang=113., roof=-.42))
MB = (25.92, 28.92, .12, 2.19)                                                                         # belly door over the wheels (E): x0, x1, hinge line, outer edge
LEGDOOR = [(26.66, 2.19), (26.62, 2.9), (26.54, 4.20), (27.83, 4.20), (27.90, 2.9), (27.95, 2.19)]                 # piece of the lower skin carried by the leg, seen from below (x, y);  HINGED: the part outboard of it, hinged on the wing;  STRUTDOOR: over the front brace (E)
HINGED = [(26.54, 4.20), (26.57, 5.06), (27.72, 5.06), (27.83, 4.20)]; STRUTDOOR = [(25.88, 2.72), (25.88, 3.62), (26.56, 3.62), (26.62, 2.72)]; SLOT_TOP = -1.80; SLOT_EDGE = (-1.74, -1.53)
WELL = dict(slot=(26.62, 27.95), bay=(25.82, 29.02, -.685, .08))                                       # slot: range in x used by the paint;  bay: x0, x1, ceiling, keel beam
NB = (1.42, 4.86, .50); NB_F, NB_A = (1.42, 3.52, .50), (3.52, 4.86, .50)                             # nose wheel bay (E): front doors close again, rear doors stay open
# ---- wing details
TWIST = [[0, .10, .35, .70, 1.], [2.6, 2.2, .9, -.3, -1.4]]; CAMBER = [[0, .10, .28, .5, .8, 1., 1.0], [.006, .010, .016, .018, .018, .014, .004]]; RF = (.34, .24)
TRACKS = [6.237, 11.534, 15.729]; TRX = [30.08, 31.474, 32.886]; TRF = [26.74, 28.71, 30.68]; TRACK_W = [.39, .51, .46]; TRACK_D = [.34, .32, .28]; TRACK_FLAP = [0, 1, 1]          # M: places, lengths, widths
GSLOT = (26.58, 27.97, 5.06); TRACK_L = [3.0, 3.1, 3.0]
AFT_LAP, AFT_NOSE = .12, .16; SLAT_DEG = (20., 30.); SLAT_ARC, SLAT_IN = 1.0, 40.; KRU = (.10, 1.02, 118., None)
AIL_TAB, AIL_TAB_GEAR = .30, -.55
# flap movement over the needle reading (E: shape of the tracks; the angles of the surfaces are not published)
FLAP_RUN = dict(deg=[0, 1, 5, 15, 20, 25, 30], turn=[0, .8, 4.5, 14, 19, 24, 29.5], aft=[0, .11, .26, .39, .43, .46, .48], down=[0, .012, .045, .11, .14, .17, .20], tab_turn=[0, .4, 4, 11, 14, 17, 21], tab_aft=[0, .02, .06, .11, .125, .14, .15], tab_down=[0, 0, .005, .014, .019, .026, .032], pod=(.45, .7))
# ---- engine CF6-80C2B6F (the drawing shows the PW4000): the cowl of the 747-400's CF6-80C2 (types_/b747_400.py, measured there); pylon M
NAC = dict(rev="cascade", mixed=False, nb=38, rf=1.181, fan=1.36, tip=.80, span=True, st=[1.02, 2.38, 4.23, 4.23], xb=.12, dy=.0, dz=.0, pitch=1.0, toe=1.8, throat=dict(top=1.115, bot=1.110, out=1.115, **{"in": 1.112}), sweep=0., lipl=.40, pyn=-.05, pyr=.55,
           top=[(0, 1.195), (.02, 1.232), (.05, 1.258), (.1, 1.283), (.2, 1.311), (.3, 1.329), (.5, 1.351), (.8, 1.367), (1.2, 1.375), (1.7, 1.373), (2.2, 1.356), (2.6, 1.330), (3.0, 1.293), (3.4, 1.247), (3.8, 1.193), (4.1, 1.147), (4.23, 1.126)],
           bot=[(0, 1.180), (.02, 1.214), (.05, 1.238), (.1, 1.262), (.2, 1.291), (.3, 1.311), (.5, 1.338), (.8, 1.360), (1.2, 1.375), (1.7, 1.378), (2.2, 1.362), (2.6, 1.334), (3.0, 1.294), (3.4, 1.245), (3.8, 1.187), (4.0, 1.155), (4.11, 1.136)],
           out=[(0, 1.190), (.02, 1.224), (.05, 1.249), (.1, 1.273), (.2, 1.301), (.3, 1.320), (.5, 1.343), (.8, 1.359), (1.2, 1.366), (1.7, 1.364), (2.2, 1.348), (2.6, 1.323), (3.0, 1.287), (3.4, 1.241), (3.8, 1.187), (4.05, 1.148), (4.17, 1.130)],
           core=[(4.23, .935), (4.70, .865), (5.20, .770), (5.70, .660), (6.05, .582), (6.29, .530)], plug=[(5.75, .400), (6.29, .345), (6.70, .220), (7.10, .095), (7.36, .030)],
           chine=[1], chine_a=48, chine_x=1.05, chine_l=.95, chine_h=1.0, rails=[(0, 2.9, 4.34, .05, .50), (180, 2.8, 4.30, .06, .32)],
           pyl=.33, pyl_y=0., pyt=[(1.20, 1.355), (1.45, 1.52), (1.75, 1.63), (2.1, 1.715), (2.5, 1.765), (3.0, 1.785), (3.7, 1.79), (4.6, 1.75)], pyb=[(6.29, .36), (6.8, .28), (7.36, .25), (7.75, .28), (8.1, .42), (8.76, .80), (9.4, 1.12)],
           hw=[(1.20, .05), (1.30, .13), (1.55, .21), (2.0, .28), (2.6, .32), (3.4, .33), (4.5, .33), (5.6, .33), (6.8, .30), (7.6, .24), (8.6, .13), (9.6, .05)])
NAC["in"] = [(x, r + .004) for x, r in NAC["out"]]
ELEV_TAB_GEAR = -.75
# ---- small hardware: E unless noted
SPOTS = dict(
    VHF=[(13.6, 0), (34.6, 180), (14.4, 180)], SMALL=[(8.9, 0, .13), (39.0, 0, .20), (9.4, 180, .12), (10.3, 180, .11), (11.2, 180, .11)], GPS=[(17.4, -3), (18.0, 3)], TCAS=[(8.1, 0), (12.2, 180)], ADF=[20.4, 21.9], MARK=(36.2, 180), RA=[13.3, 13.8, 14.3],
    PITOT=[(2.55, -.52, -1), (2.55, -.84, -1), (2.55, -.52, 1), (2.55, -.84, 1)], AOA=[(3.10, -.30, -1), (3.10, -.30, 1)], TAT=[(3.70, .42, -1)], FEEL=None,
    STAT=[(9.2, -1.32, 1), (9.2, -1.48, 1), (9.2, -1.64, 1)], BEACON=[(19.8, 0), (22.0, 180)], SCAN=[(18.6, .02)], NOSE_VG=[],
    DRAIN=[(14.6, .19), (41.4, .19)], SKID=(47.36, .62, .17, .30), PACK=(19.9, 1.05, .32, 1.45, .24), RETR=None, WING_VG=None,
    LAND=(2.74, 3.20, -.080, .070), NAV=(22.55, 22.92, 23.42), TAIL_LIGHT=(None, (53.20, 0.)),
    SERV=[(6.95, -1.35, 1, .60, .52, "EXTERNAL POWER 115V 400HZ"), (44.6, -.55, 1, .32, .28, "POTABLE WATER"), (45.9, -.95, 1, .50, .42, "WASTE"), (8.2, 1.05, 1, .24, .22, "OXYGEN"), (17.0, -2.10, 1, .24, .22, "HIGH PRESSURE AIR"), (16.4, -1.30, 1, .36, .34, "GROUND AIR"), (39.2, -1.65, 1, .32, .28, "PRESSURE RELIEF")],
    WGRAV=None, FUELC=(28.4, 12.6), VENT=(32.8, 20.8), OUTFLOW=(43.9, -1.30, -1), JOINTS=[4.55, 10.05, 15.90, 24.40, 31.60, 36.10, 41.55, 46.20])
SPAR_F, SPAR_R, SKIN_J, WINGLET = [.16, .155, .155, .165, .18], [.26, .22, .18, .15], (7.92,), False
TYRE = "H46x18.0-20  32PR  235MPH"                                                                     # main tyre (A)
LAND_OUT = .075                                                                                        # landing lights in the wing root aim that far outboard (E), so that the beam passes the body
TIP_Y = (23.411, -.025)                                                                                # drawn 47.62 m from tip to tip, published 47.57 m
PAINT = dict(title=(0, 1.52), start=18.3, reg=(37.4, 1.45), type=(33.2, 1.45), scale=1.02, fin=.60, nac_x=1.75, tip=.10, nose_y=.50)
FIN_T = [(2.6, .680), (4., .606), (6., .498), (8., .390), (10., .280), (10.8, .238), (11.2, .222)]                    # height, thickness of the fin (M: front view)
LINING = (1.25, 4.10, -.25); DOOR_WIN = (.17, .28, .60)                                                  # dark lining behind the flight deck: x0, x1, floor;  door window: width, height, centre above the axis
