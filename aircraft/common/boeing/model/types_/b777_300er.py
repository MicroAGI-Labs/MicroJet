"""777-300ER: what the exterior needs besides ../../shape.py.  M = measured on Boeing's drawing (trace/b777-300er.json, z = drawing height - 6.616), A = airport manual D6-58329-2, G = accident report with the truck angles (data/b777-300er.json), E = estimate from the usual layout of the type."""
import numpy as np
TYPENAME = "777-300ER"
# ---- body (M): doors name: (x centre, width, z sill, z top, kind "A" passenger/service door | "I" overwing exit)
DOORS = {n + s: (x, 1.067, -.524, 1.355, "A") for n, x in (("1", 6.743), ("2", 17.069), ("3", 32.957), ("4", 46.457), ("5", 59.665)) for s in "LR"}
CARGO = {"Fwd": (11.799, 2.693, -2.666, -.687), "Aft": (51.384, 1.797, -2.667, -.685), "Bulk": (56.452, .915, -2.507, -1.313)}                       # right side: x centre, width, z0, z1
_l = [8.153, 8.687, 9.22, 9.754, 10.287, 10.82, 11.354, 11.887, 12.421, 12.954, 13.487, 14.021, 14.554, 15.621, 18.339, 19.406, 19.939, 20.472, 21.006, 21.539, 22.073, 22.606, 23.139, 23.673, 24.206, 24.74, 25.273, 26.34, 26.873, 27.407, 27.94, 29.007, 29.54, 30.074, 30.607, 31.14, 31.674, 34.874, 35.408, 35.941, 36.474, 37.008, 37.541, 38.075, 38.608, 39.141, 39.675, 40.208, 40.742, 41.275, 41.808, 42.342, 42.875, 43.409, 43.942, 44.475, 45.009,
      48.184, 48.717, 49.251, 49.784, 50.317, 50.851, 51.384, 51.918, 52.451, 52.984, 53.518, 54.051, 54.585, 55.118, 55.651, 56.185, 56.718, 57.252, 57.785, 58.318]
WIN = {s: [(x, .497) for x in _l] for s in "LR"}; WIN_W, WIN_H, WIN_R = .273, .390, .125
# cockpit panes as corners in space (M: plan and side view together); the glass is flat
PANES = [[(1.244, .073, .573), (1.636, .074, .988), (2.083, .715, 1.043), (1.736, .875, .573)],
         [(1.831, .988, .569), (2.170, .797, 1.043), (2.542, 1.126, 1.052), (2.313, 1.414, .436)],
         [(2.460, 1.489, .400), (2.657, 1.212, 1.052), (2.980, 1.439, 1.001), (2.988, 1.682, .512)]]
PANE_R = [[.03, .03, .05, .03], [.03, .04, .05, .04], [.04, .05, .05, .04]]
PANE_SOFT = (.022, .40)                                                                                # rounding between the flat panes and the body
RADOME = 1.02; NOSE_J = (6.9, 2.05, 1.72, 7.85); TBELLY = (65.6, 67.2, 68.8); NOSE_KNOTS = [0, .05, .2, .5, .9, 1.15, 1.40, 1.75, 2.2, 2.9, 3.9, 5.2, 6.6, 8.2, 9.3, 10.3]
NT = 10.3; XTT = 56.6; XTB = 54.4; XTH = 54.2; TAIL_N = (10, 11, 11)                                                        # the body is constant between these stations (nose; tail: top, bottom, sides)
# end of the body: upright blade with the APU exhaust in its left side (M)
TAIL_KIND = "blade"; TAIL_LINES = dict(keel=[(71.4, .091), (71.95, .213), (72.4, .345), (72.85, .50), (73.05, .585)], half=[(72.4, .215), (72.8, .105), (73.05, .055)], crown=[(71.4, 2.034), (72.2, 1.945), (72.6, 1.875), (73.05, 1.85)])
APU_EX = (72.24, 1.082, .282, .19, "L"); APU_IN = (64.55, .54, -1.27, -1.0, "R")                     # APU exhaust: x, z, half axes of the ellipse, side;  its air inlet door (M)
# ---- wing-to-body fairing (M): cross-section as half outline (y, z) from the keel up, front and rear edge in the side view (z, x)
FAIR = dict(kind="section", x0=24.80, x1=45.10, top=-.40, sec=[(0, -3.306), (1.0, -3.306), (1.90, -3.300), (2.068, -3.28), (2.395, -3.20), (2.633, -3.10), (2.798, -3.0), (2.915, -2.9), (3.0, -2.8), (3.09, -2.7), (3.21, -2.6), (3.29, -2.48), (3.31, -2.3), (3.27, -1.9), (3.21, -1.4), (3.14, -.9), (3.05, -.4), (2.9, .2)],
            front=[(-3.30, 26.9), (-3.10, 26.3), (-3.0, 25.95), (-2.8, 25.42), (-2.6, 25.147), (-2.4, 24.955), (-2.2, 24.847), (-2.0, 24.823), (-1.8, 24.861), (-1.6, 24.952), (-1.4, 25.115), (-1.2, 25.36), (-1.0, 25.68), (-.8, 26.1), (-.6, 26.7), (-.4, 27.6)],
            rear=[(-3.30, 44.0), (-3.10, 44.4), (-3.0, 44.6), (-2.8, 44.93), (-2.6, 45.027), (-2.4, 44.968), (-2.2, 44.78), (-2.0, 44.526), (-1.8, 44.234), (-1.6, 43.906), (-1.4, 43.508), (-1.2, 42.989), (-1.0, 42.36), (-.8, 41.718), (-.6, 41.25), (-.4, 40.8)], run=(2.3, 3.4))
BF = dict(x0=24.80, x1=45.10)
# ---- landing gear (M, A: axles, tyres, track, wheelbase, struts; G: truck angles; E: hinge points, chosen so that the wheels lie in the wells).
# FDM: struts fully extended, the axle heights are gear.*.axle_extended of fdm/fdm.json (the only leg lengths of the model: after a change there set them here and build again); bogie_axle: distance of neighbouring axles
FDM = dict(nose=dict(axle_extended=[5.89, 0., -5.527], tyre_radius=.546, tyre_w=.445, rim=.222, twin_spacing=.782), main=dict(axle_extended=[37.11, 5.485, -5.703], tyre_radius=.6605, tyre_w=.533, rim=.285, twin_spacing=1.397, bogie_axle=1.463, axles=3))
GEAR = dict(main=dict(hinge=(36.65, 5.45, -1.45), up=(37.11, None, None), tilt=8.5, r=.235, flight_tilt=13., well_tilt=-5., door_act=(.15, .42), trunnion=(-.85, .55), slg=((36.65, 5.45, -4.09), (-1.45, 0., .23), .070), ram=(37.35, 3.70, -1.34),
                      braces=[dict(n="Fwd", U=(35.02, 3.36, -1.98), s=2.42, dx=-.12, f=.50, bend=(0, -.55, .83)), dict(n="Aft", U=(37.70, 3.48, -1.72), s=2.36, dx=.12, f=.50, bend=(0, -.78, .62))]),
            nose=dict(hinge=(5.85, 0., -2.50), ang=109.6, roof=-.86))
MB = (34.82, 39.42, .085, 2.52)                                                                        # belly door over the wheels: x0, x1, hinge line, outer edge (E)
LEGDOOR = [(36.02, 2.52), (35.98, 3.4), (35.90, 5.05), (37.62, 5.05), (37.84, 3.4), (37.92, 2.52)]                 # piece of the lower skin carried by the leg, seen from below (x, y);  HINGED: the part outboard of it, hinged on the wing;  STRUTDOOR: over the front brace (E: size after photographs)
HINGED = [(35.90, 5.05), (35.94, 5.78), (37.40, 5.78), (37.62, 5.05)]; STRUTDOOR = [(35.12, 3.20), (35.12, 4.45), (35.94, 4.45), (35.98, 3.20)]; SLOT_TOP = -2.25; SLOT_EDGE = (-2.24, -1.95)
WELL = dict(slot=(35.98, 37.92), bay=(34.72, 39.52, -.60, .05))                                       # slot: range in x used by the paint;  bay: x0, x1, ceiling, keel beam
NB = (2.27, 6.06, .74); NB_F, NB_A = (2.27, 4.52, .74), (4.52, 6.06, .74)                             # nose wheel bay (M: x): front doors close again, rear doors stay open
# ---- wing details
TWIST = [[0, .10, .35, .70, 1.], [2.6, 2.2, .9, -.3, -1.4]]; CAMBER = [[0, .10, .28, .5, .8, 1., 1.0], [.006, .010, .016, .018, .018, .014, .004]]; RF = (.34, .22)
TRACKS = [8.50, 13.97, 19.45]; TRX = [40.65, 42.36, 44.21]; TRF = [35.86, 37.50, 40.25]; TRACK_W = [.52, .56, .56]; TRACK_D = [.56, .48, .40]; TRACK_FLAP = [0, 1, 1]          # M
GSLOT = (35.10, 37.95, 5.80); TRACK_L = [3.0, 3.2, 3.1]
AFT_LAP, AFT_NOSE = .12, .16; SLAT_DEG = (21., 32.); SLAT_ARC, SLAT_IN = 1.0, 40.; KRU = (.10, 1.02, 118., None)                        # KRU: one plain panel between the inner slat and the pylon, without a bull nose
AIL_TAB, AIL_TAB_GEAR = .30, -.55
# flap movement over the needle reading (E: shape of the tracks; the angles are the names of the notches, not published)
FLAP_RUN = dict(deg=[0, 1, 5, 15, 20, 25, 30], turn=[0, 1, 5, 15, 20, 25, 31], aft=[0, .10, .24, .36, .40, .43, .45], down=[0, .012, .045, .11, .14, .17, .20], tab_turn=[0, .3, 4, 11, 14, 17, 21], tab_aft=[0, .02, .06, .11, .125, .14, .15], tab_down=[0, 0, .005, .014, .019, .026, .032], pod=(.45, .7))
# ---- engine GE90-115B (M: side and plan view, brought to an axis that falls .9 deg and runs outboard 1.6 deg; the nozzle is taken as round where the drawing hides it; E: fan position, spinner, duct)
NAC = dict(rev="cascade", mixed=False, nb=22, rf=1.628, fan=1.62, tip=.72, st=[1.46, 3.30, 5.44, 5.44], xb=.13, dy=.006, dz=.0, pitch=.9, toe=1.6, throat=dict(top=1.555, bot=1.55, out=1.555, **{"in": 1.55}), sweep=1.25, lipl=.52, pyn=-.05, pyr=.55,
           top=[(0, 1.75), (.02, 1.804), (.05, 1.846), (.1, 1.884), (.2, 1.932), (.3, 1.969), (.4, 2.0), (.6, 2.052), (.8, 2.094), (1.1, 2.139), (1.5, 2.182), (2, 2.205), (2.5, 2.196), (3, 2.154), (3.5, 2.098), (4, 2.028), (4.5, 1.951), (5, 1.864), (5.2, 1.822), (5.44, 1.768)],
           bot=[(0, 1.695), (.02, 1.738), (.07, 1.791), (.17, 1.840), (.27, 1.872), (.47, 1.915), (.67, 1.945), (.97, 1.978), (1.37, 2.004), (1.87, 2.019), (2.37, 2.012), (2.87, 1.987), (3.37, 1.945), (3.87, 1.894), (4.37, 1.839), (4.87, 1.790), (5.07, 1.772), (5.31, 1.750)],
           out=[(0, 1.74), (.01, 1.778), (.035, 1.822), (.085, 1.864), (.135, 1.884), (.235, 1.919), (.335, 1.945), (.535, 1.987), (.735, 2.020), (1.035, 2.056), (1.435, 2.089), (1.935, 2.110), (2.435, 2.108), (2.935, 2.081), (3.435, 2.032), (3.935, 1.970), (4.435, 1.900), (4.935, 1.819), (5.135, 1.788), (5.375, 1.752)],
           core=[(5.44, 1.115), (5.80, 1.03), (6.30, .905), (6.60, .826), (6.80, .773), (7.02, .716)], plug=[(6.45, .56), (7.02, .505), (7.6, .33), (8.2, .14), (8.47, .06)],
           chine=[1], chine_a=36, chine_x=1.98, chine_l=.79, chine_h=1.30, rails=[(0, 4.15, 5.58, .05, .82), (180, 4.05, 5.52, .06, .40)],
           pyl=.47, pyl_y=-.035, pyt=[(2.20, 2.16), (2.6, 2.24), (3.0, 2.29), (3.5, 2.27), (4.0, 2.23), (4.5, 2.195), (5.4, 2.12), (5.76, 2.105)], pyb=[(6.6, .80), (7.0, .60), (7.67, .47), (8.5, .43), (9.35, .47), (9.8, .78), (10.3, 1.10), (10.85, 1.37)],
           hw=[(2.20, .05), (2.28, .15), (2.5, .26), (2.8, .35), (3.2, .42), (3.8, .46), (4.5, .47), (5.5, .47), (6.5, .46), (7.5, .40), (8.7, .28), (9.8, .15), (10.9, .05)])
NAC["in"] = [(0, 1.715), (.035, 1.765), (.085, 1.805), (.135, 1.833), (.235, 1.875), (.335, 1.908), (.535, 1.958), (.735, 1.994), (1.035, 2.036), (1.435, 2.072), (1.935, 2.096), (2.435, 2.096), (2.935, 2.071), (3.435, 2.022), (3.935, 1.955), (4.435, 1.881), (4.935, 1.805), (5.135, 1.780), (5.375, 1.752)]
ELEV_TAB_GEAR = -.75; RUD_TAB_GEAR = 1.0                                                                  # rudder tab: turns with the rudder, by the same angle again (E)
# ---- small hardware: E unless noted
SPOTS = dict(
    VHF=[(13.6, 0), (47.5, 180), (16.2, 180)], SMALL=[(9.0, 0, .13), (55.0, 0, .20), (10.4, 180, .12), (11.4, 180, .11), (12.4, 180, .11)], GPS=[(20.6, -3), (21.2, 3)], TCAS=[(8.0, 0), (12.9, 180)], ADF=[23.0, 24.6], MARK=(48.9, 180), RA=[13.9, 14.4, 14.9, 15.4], SATCOM=[(39.5, 0, 1.55, .34, .24)],
    PITOT=[(2.95, -.62, -1), (2.95, -.95, -1), (2.95, -.62, 1)], AOA=[(3.35, -.10, -1), (3.35, -.10, 1)], TAT=[(3.6, .12, -1)], FEEL=None,
    STAT=[(9.45, -1.25, 1), (9.45, -1.41, 1), (9.45, -1.57, 1)], BEACON=[(27.0, 0), (31.0, 180)], SCAN=[(26.4, .02)], NOSE_VG=[],
    DRAIN=[(16.9, .20), (54.6, .20)], SKID=(70.2, 2.3, .30, .09), PACK=(26.15, 1.05, .33, 1.55, .26), RETR=None, WING_VG=(12.0, 26.5, 12, .24),
    LAND=(3.20, 3.63, -.075, .070), NAV=(30.15, 30.55, 31.15), TAIL_LIGHT=(None, (72.86, 0.)),
    SERV=[(7.35, -.92, 1, .60, .52, "EXTERNAL POWER 115V 400HZ"), (57.9, .35, 1, .32, .28, "POTABLE WATER"), (58.9, -1.02, 1, .52, .42, "WASTE"), (10.4, .85, 1, .24, .22, "OXYGEN"), (24.2, .95, 1, .24, .22, "HIGH PRESSURE AIR"), (24.0, -.30, 1, .36, .34, "GROUND AIR"), (53.4, -1.45, 1, .32, .28, "PRESSURE RELIEF")],
    WGRAV=None, FUELC=(33.6, 13.0), VENT=(42.6, 27.6), OUTFLOW=(54.2, -1.55, -1), JOINTS=[3.95, 7.95, 13.6, 18.4, 25.0, 31.0, 35.2, 41.0, 45.4, 50.0, 55.2, 60.7, 65.3, 69.0])
SPAR_F, SPAR_R, SKIN_J, WINGLET = [.13, .15, .155, .165, .18], [.30, .24, .20, .16], (9.61,), True
TYRE = "52x21.0R22  36PR  235MPH"                                                                      # main tyre (A)
LAND_OUT = .085                                                                                        # landing lights in the wing root aim that far outboard (E), so that the beam passes the body
PAINT = dict(title=(0, 1.62), start=8.25, reg=(62.6, -.05), type=(47.6, 1.62), scale=1.22, fin=.60, nac_x=2.35, tip=.10, nose_y=.62)
FIN_T = [(3.2, .73), (4., .686), (5., .63), (6., .576), (7., .522), (8., .468), (9., .414), (10., .358), (11., .304), (12., .25), (12.3, .234)]          # height, thickness of the fin (M: front view)
LINING = (1.05, 4.10, -.70); DOOR_WIN = (.17, .30, .62)                                                  # dark lining behind the flight deck: x0, x1, floor;  door window: width, height, centre above the axis
