"""727-200: what the exterior needs besides ../../shape.py.  M = measured on Boeing's drawing (trace/b727-200.json, z = drawing height - 3.454), A = airport manual D6-58324, E = estimate from the usual layout of the type.
Three JT8D: two on stub pylons at the rear body, the middle one in the tail behind an S-shaped duct (trijet.py); tailplane on top of the fin."""
import numpy as np
TYPENAME = "727-200"
# ---- body (M): doors name: (x centre, width, z sill, z top, kind "A" passenger/service door | "I" overwing exit)
DOORS = {"1L": (5.023, .860, -.438, 1.388, "A"), "1R": (6.782, .838, -.465, 1.186, "A"), "2L": (19.366, .508, -.137, .828, "I"), "2R": (19.366, .508, -.137, .828, "I"), "3L": (21.017, .508, -.137, .828, "I"), "3R": (21.017, .508, -.137, .828, "I"),
         "4L": (29.530, .761, -.443, 1.130, "A"), "4R": (29.530, .761, -.443, 1.130, "A")}
CARGO = {"Fwd": (11.684, 1.396, -1.868, -.790), "Aft": (27.182, 1.486, -2.106, -.821), "Bulk": (31.157, 1.219, -1.950, -.947)}                       # right side: x centre, width, z0, z1
_l = [6.108 + .508 * k for k in range(26)] + [19.912, 20.453, 21.570] + [22.110 + .508 * k for k in range(10)] + [27.190, 27.698, 28.206, 28.714, 30.238, 30.746]
WIN = {"L": [(x, .472) for x in _l], "R": [(x, .472) for x in _l if abs(x - 6.782) > .56]}; WIN_W, WIN_H, WIN_R = .254, .356, .105
# cockpit panes as corners in space (M: plan, side and front view together): three panes and the two small ones above them; the glass is flat
PANES = [[(1.540, .036, .492), (1.845, .038, .797), (2.185, .722, .778), (1.927, .787, .470)],
         [(2.030, .848, .455), (2.280, .780, .780), (2.627, .900, .788), (2.432, 1.045, .336)],
         [(2.550, 1.072, .355), (2.722, .925, .791), (3.190, 1.080, .805), (3.190, 1.205, .520)],
         [(2.200, .405, .925), (2.370, .410, 1.049), (2.465, .625, 1.015), (2.322, .688, .896)],
         [(2.432, .732, .905), (2.525, .678, 1.009), (2.733, .757, 1.026), (2.690, .837, .909)]]
PANE_R = [[.02, .02, .05, .02], [.02, .03, .05, .02], [.02, .03, .05, .05], [.03, .03, .04, .04], [.03, .03, .04, .04]]
PAINT_TEX = .7                                                                                    # the straight lines of the paint run along the windows: finer triangles where the chart bends (lean.py)
EXIT_TEXT = (.235, (236, 237, 239), .165)                                                         # PUSH HERE on the overwing exits: height (below the window), colour on the black band, height of EMERGENCY EXIT
CHART_X = 20.19                                                                                   # the two rows of the texture sheet of the body meet between the two overwing exits
RADOME = 1.22; NOSE_KNOTS = [0, .05, .2, .5, .9, 1.25, 1.48, 1.66, 1.86, 2.15, 2.7, 3.6, 4.8, 6.2, 7.6, 9.2]
NT = 9.2; XTT = 31.0; XTB = 28.0; XTH = 31.0; TAIL_N = (9, 10, 9)                                         # the body is constant between these stations (nose; tail: top, bottom, sides)
KEEL_FWD = -2.009; KEEL_LINE = [(9.2, -2.009), (12., -2.009), (14., -2.011), (16., -2.022), (18., -2.050), (20., -2.089), (22., -2.133), (24., -2.176), (26., -2.208), (28., -2.226)]        # M: the lower lobe gets deeper towards the rear
# end of the body: cut square, nozzle of the middle engine; bare metal from the front edge of its reverser on (M)
TAIL_LINES = dict(keel=[(40.0, -.477), (41.0, -.322), (41.5, -.251)], half=[(40.0, .607), (41.0, .448), (41.5, .385)], crown=[(40.0, .737), (41.0, .577), (41.5, .511)])
TAIL_END = [(41.49, -.30), (41.49, -.05), (41.49, .13), (41.49, .31), (41.49, .56)]; TAIL_BAND = [(39.983, -.52), (39.983, -.2), (39.983, .13), (39.983, .45), (39.983, .76)]
APU_IN = None; APU_TOP = (23.05, 2.30, .34, .17)                                                         # the APU sits between the wheel wells and blows out through the top of the right wing root: x, y, length, width (E)
# ---- wing-to-body fairing (M): cross-section as half outline (y, z) from the keel up, front and rear edge in the side view (z, x)
FAIR = dict(kind="section", x0=14.45, x1=30.3, top=-.45, sec=[(0, -2.300), (.60, -2.300), (1.0, -2.297), (1.19, -2.284), (1.35, -2.245), (1.50, -2.170), (1.62, -2.070), (1.70, -1.955), (1.745, -1.85), (1.745, -1.76), (1.70, -1.68), (1.665, -1.60), (1.665, -1.45), (1.69, -1.2), (1.72, -1.0), (1.75, -.79), (1.74, -.50), (1.70, -.20)],
            front=[(-2.31, 20.0), (-2.26, 18.6), (-2.18, 16.9), (-2.10, 15.6), (-2.01, 14.50), (-1.82, 14.83), (-1.54, 15.45), (-1.33, 16.0), (-1.19, 16.47), (-1.065, 17.02), (-.90, 17.35), (-.70, 17.7), (-.50, 18.5)],
            rear=[(-2.31, 24.6), (-2.26, 26.3), (-2.20, 27.8), (-2.05, 28.7), (-1.85, 28.9), (-1.60, 28.6), (-1.42, 28.4), (-1.20, 28.9), (-1.0, 29.8), (-.87, 30.3), (-.80, 29.4), (-.70, 28.3), (-.50, 27.0)], run=(1.9, 2.8))
BF = dict(x0=14.45, x1=30.3)
# ---- landing gear (M, A: axles, tyres, track, wheelbase, leg; M: side view, the leg leans aft and leaves the wing at x 23.28 to 23.55;  E: hinge line, bays and doors).  One axle per leg, but closed bays as on the types with a bogie: truck.py
# FDM: struts fully extended, the axle heights are gear.*.axle_extended of fdm/fdm.json (the only leg lengths of the model: after a change there set them here and build again)
FDM = dict(nose=dict(axle_extended=[4.59, 0., -3.127], tyre_radius=.4065, tyre_w=.292, rim=.190, twin_spacing=.61), main=dict(axle_extended=[23.87, 2.86, -3.251], tyre_radius=.6225, tyre_w=.432, rim=.262, twin_spacing=.86))
GEAR = dict(truck=True, main=dict(hinge=(23.25, 2.95, -1.15), up=(23.55, None, None), tilt=8., r=.140, stroke=.38, flight_tilt=0., well_tilt=0., trunnion=(-.93, .36), gusset=1.36, ram=(23.62, 1.80, -1.20), ram_arm=(.42, .0, .24), strut_out=True, strut_tab=[[0, 0], [.12, 34], [.40, 76], [1, 84]], door_act=(.20, .45), door_x=24.20,
                      braces=[]),
            nose=dict(hinge=(4.60, 0., -1.80), ang=109., roof=-.86))
MB = (22.84, 24.36, .14, 1.66)                                                                         # belly door over the wheels: x0, x1, hinge line, outer edge
LEGDOOR = [(23.00, 1.62), (23.00, 2.0), (22.99, 2.62), (23.66, 2.62), (23.78, 2.0), (23.99, 1.62)]                 # piece of the lower skin carried by the leg, seen from below (x, y);  HINGED: the part outboard of it, hinged on the wing;  STRUTDOOR: over the drag strut, a rigid part of the leg between it and the front end of its axle in the wing (M: side view)
HINGED = [(22.99, 2.62), (22.96, 3.22), (23.63, 3.22), (23.66, 2.62)]; STRUTDOOR = [(22.38, 3.06), (22.38, 2.62), (23.00, 1.92), (22.99, 2.62), (22.97, 3.06)]; SLOT_TOP = -1.55; SLOT_EDGE = (-1.48, -1.41)
WELL = dict(slot=(22.99, 23.99), bay=(22.72, 24.48, -.56, .10), res=(1.17, 1.60))                                       # slot: range in x used by the paint;  bay: x0, x1, ceiling, keel beam
NB = (2.62, 5.02, .48); NB_F, NB_A = (2.62, 3.98, .48), (3.98, 5.02, .48)                             # nose wheel bay (E): front doors close again, rear doors stay open
# ---- wing details
TWIST = [[0, .10, .35, .70, 1.], [2.0, 1.8, .9, -.2, -1.0]]; CAMBER = [[0, .10, .28, .5, .8, 1., 1.0], [.006, .010, .015, .017, .017, .014, .004]]; RF = (.30, .22)
TRACKS = [3.22, 5.23, 8.85, 11.35]; TRX = [25.80, 26.15, 27.30, 28.42]; TRF = [24.42, 24.00, 25.00, 26.30]; TRACK_W = [.22, .22, .20, .20]; TRACK_D = [.17, .18, .16, .15]; TRACK_FLAP = [0, 0, 1, 1]          # M: the inner two (plan); E: the outer two
GSLOT = (22.97, 23.70, 3.22); TRACK_L = [2.6, 2.8, 2.6, 2.6]
AFT_LAP, AFT_NOSE = .09, .12; VANE = dict(rear=.36, h=.50, gap=.012)                                      # VANE: front element of the triple slotted flaps (as on the 747)
SLAT_DEG = (14., 27.); SLAT_ARC, SLAT_IN = 1.0, 40.; KRU = (.10, 1.02, 118., None)
AIL_TAB, AIL_TAB_GEAR = .30, -.55
# flap movement over the needle reading (E: shape of the tracks; the angles of the surfaces are not published)
FLAP_RUN = dict(deg=[0, 2, 5, 15, 25, 30, 40], turn=[0, .8, 3.5, 11.5, 19.5, 23.5, 31.], aft=[0, .08, .17, .31, .38, .41, .44], down=[0, .010, .024, .062, .100, .120, .155], tab_turn=[0, .5, 3, 9, 15, 18, 24], tab_aft=[0, .02, .045, .085, .11, .12, .135], tab_down=[0, 0, .003, .009, .014, .017, .022],
                vane_turn=[0, 0, -1.5, -5, -9, -11, -14], vane_aft=[0, 0, -.03, -.085, -.13, -.145, -.165], vane_down=[0, 0, -.015, -.055, -.095, -.115, -.14], pod=(.45, .7))
# ---- side engines JT8D (M: lines of the cowl in all three views, axis from the middle of the lip to the middle of the nozzle, stub pylon; E: place of the fan, inner parts, doors of the reverser)
# doors: front and rear edge of the reverser doors on the cowl;  door_c, door_w: their middle and half width as angles;  door_p, door_a: hinge as share of their length from the front, turn when open
NAC = dict(rev="doors", mixed=True, plain=True, nb=30, rf=.515, fan=1.18, tip=1.09, span=True, bullet=(.62, .165), st=[.62, 3.95, 5.46, 5.46], xb=.0, dy=.045, dz=.11, pitch=3.1, toe=-3.3, throat=dict(top=.450, bot=.446, out=.446, **{"in": .446}), sweep=0., lipl=.26,
           doors=(4.16, 5.06), door_c=(0, 180), door_w=40., door_p=.95, door_a=52.,
           top=[(0, .500), (.02, .545), (.05, .581), (.12, .611), (.3, .640), (.65, .661), (1.0, .661), (1.8, .656), (2.7, .647), (3.62, .632), (4.0, .607), (4.39, .571), (4.9, .492), (5.2, .438), (5.46, .388)],
           bot=[(0, .470), (.02, .515), (.05, .552), (.12, .600), (.3, .658), (.65, .735), (1.05, .795), (1.6, .826), (2.18, .831), (2.8, .784), (3.45, .704), (4.0, .627), (4.45, .557), (5.0, .463), (5.44, .388)],
           out=[(0, .470), (.02, .509), (.05, .533), (.15, .560), (.35, .580), (.69, .604), (1.2, .618), (2.06, .626), (3.22, .635), (3.63, .634), (4.0, .616), (4.23, .600), (4.85, .531), (5.08, .492), (5.46, .413)],
           core=[(2.45, .385), (3.40, .355), (4.35, .318), (4.92, .285)], plug=[(4.30, .205), (4.70, .200), (5.00, .150), (5.22, .055)], chine=[], rails=[], pyl=.10, pyt=[(1.0, .6), (5.4, .5)], pyb=[(5.4, .4), (6.0, .4)], hw=[(1.0, .1), (5.4, .1)],
           stub=dict(xn=(31.78, 36.02), xb=(31.98, 36.60), z=(.206, .587), nose=.32, tail=.42))                                       # stub: front and rear edge at the nacelle and at the body, lower and upper side, rounding at the front, share of the length over which it gets thin at the rear
NAC["in"] = [(0, .470), (.02, .512), (.05, .545), (.093, .590), (.15, .615), (.32, .640), (.85, .654), (1.59, .655), (2.14, .647), (3.18, .638), (4.09, .608), (4.6, .551), (4.94, .498), (5.2, .455), (5.46, .413)]
ELEV_TAB_GEAR = -.75; RUD_TAB_GEAR = .8                                                                # rudder tabs: turn with the rudder (E: anti-balance)
# ---- middle engine (trijet.py; M unless noted).  lip: x, centre height, outer and inner radius;  joint: end of the metal lip;  top, half: height of the top and half breadth of the duct over x;  neck: front edge under the lip;  bullet: x, top, bottom, half breadth of the fairing on the fin
DUCT = dict(lip=(30.44, 2.967, .610, .470), joint=30.886, neck=(30.66, .62), top=[(30.886, 3.577), (31.6, 3.590), (33.0, 3.592), (35.3, 3.590), (35.9, 3.545), (36.5, 3.36), (37.2, 2.98), (38.0, 2.38), (38.8, 1.72), (39.5, 1.18), (40.0, .80)],
            half=[(30.886, .610), (31.5, .590), (33.0, .572), (34.8, .560), (35.6, .535), (36.5, .478), (37.5, .405), (38.0, .350), (38.8, .270), (39.5, .190), (40.0, .120)], run=2.9,
            foot=[(38.54, .985), (38.9, 1.018), (39.54, 1.026), (40.1, .955), (40.6, .800), (41.1, .555)], foot_w=.30, mast=(39.43, .46, .15),
            doors=(40.22, 41.02), door_w=36., door_a=50., core=(41.05, .285), plug=[(40.6, .20), (40.95, .19), (41.2, .135), (41.38, .05)], skid=((32.93, -1.86), (33.52, -2.19), (33.54, -1.75), .13), stairs=(33.95, 37.65, .43))
BULLET = dict(top=[(39.08, 5.815), (39.20, 5.905), (39.42, 6.10), (39.71, 6.37), (39.86, 6.45), (40.2, 6.52), (41.28, 6.594), (42.0, 6.583), (43.16, 6.507), (44.36, 6.367), (45.5, 6.17), (46.2, 6.02), (46.5, 5.95), (46.64, 5.895), (46.695, 5.83)],
              bot=[(39.08, 5.785), (39.25, 5.70), (39.6, 5.56), (40.2, 5.42), (41.2, 5.26), (42.4, 5.17), (43.4, 5.14), (44.3, 5.158), (45.0, 5.255), (45.8, 5.44), (46.4, 5.62), (46.6, 5.705), (46.695, 5.79)],
              half=[(39.08, .018), (39.2, .085), (39.5, .185), (40.2, .240), (41.5, .300), (42.5, .315), (43.9, .300), (45.3, .220), (46.0, .150), (46.4, .098), (46.6, .060), (46.695, .018)])
FIN_FIX = dict(fillet=[(.70, 33.6), (1.4, 34.2), (2.1, 34.7), (2.9, 35.05), (3.45, 35.50), (3.73, 35.97)], top=5.82)                          # the front edge goes on inside the fairing of the duct; the tip ends inside the bullet
FIN_T = [(1.0, .590), (3.5, .590), (4.5, .553), (5.5, .515), (5.8, .503)]                                # height, thickness of the fin (M: front view)
HORN_R = (4.935, 5.075, 0.); RUD_Z0, RUD_K = 1.355, 0.; STAB_ROOT = .20; TIP_E = 5.27                    # rudder: ends below the fixed top, lower edge, its slope;  STAB_ROOT: inner end of the tailplane inside the bullet
# ---- small hardware: E unless noted
TBELLY = (37.9, 38.8, 39.7)                                                                             # doors under the middle engine
SPOTS = dict(
    VHF=[(12.6, 0), (24.4, 0), (11.6, 180)], SMALL=[(8.0, 0, .13), (8.4, 180, .12), (9.2, 180, .11), (9.9, 180, .11)], GPS=[(16.2, -3), (16.8, 3)], TCAS=[(7.2, 0), (10.8, 180)], ADF=[18.2, 19.6], MARK=(28.9, 180), RA=[12.6, 13.1, 13.6],
    PITOT=[(1.62, -.52, -1), (1.62, -.74, -1), (1.62, -.52, 1), (1.62, -.74, 1)], AOA=[(1.80, -.14, -1), (1.80, -.14, 1)], TAT=[(3.35, .02, -1)], FEEL=None,
    STAT=[(8.1, -.92, 1), (8.1, -1.08, 1), (8.1, -1.24, 1)], BEACON=[(17.6, 0), (18.6, 180)], SCAN=[(15.6, -.05)], NOSE_VG=[],
    DRAIN=[(12.5, .17), (29.9, .15)], SKID=None, PACK=(17.75, .92, .24, 1.05, .18), RETR=(19.6, .96), WING_VG=None,
    LAND=(2.02, 2.34, -.085, .075), NAV=(15.96, 16.16, 16.32), TAIL_LIGHT=(None, (46.70, 0., 5.81)),
    SERV=[(3.65, -1.10, 1, .60, .52, "EXTERNAL POWER 115V 400HZ"), (33.5, -.52, 1, .32, .28, "POTABLE WATER"), (32.6, -1.30, 1, .46, .36, "WASTE"), (7.75, .92, 1, .24, .22, "OXYGEN"), (15.05, -1.76, 1, .24, .22, "HIGH PRESSURE AIR"), (14.0, -.72, 1, .36, .34, "GROUND AIR"), (32.9, -.95, 1, .28, .24, "PRESSURE RELIEF")],
    WGRAV=None, FUELC=(23.6, 9.3), VENT=(26.9, 14.6), OUTFLOW=(31.6, -1.30, -1), JOINTS=[4.10, 7.85, 10.35, 13.3, 17.6, 22.4, 25.6, 28.75, 32.2, 34.9, 37.9])
SPAR_F, SPAR_R, SKIN_J, WINGLET = [.17, .16, .16, .165, .18], [.24, .21, .18, .15], (6.93,), False
TYRE = "49x17  28PR  225MPH"                                                                             # main tyre (A)
LAND_OUT = .075                                                                                        # landing lights in the wing root aim that far outboard (E), so that the beam passes the body
PAINT = dict(title=(0, 1.12), start=8.2, reg=(25.3, 1.18), type=(22.4, 1.18), scale=.80, fin=.50, nac_x=1.60, tip=.10, nose_y=.45)
LINING = (.85, 4.10, -.62); DOOR_WIN = (.20, .20, .87)                                                   # dark lining behind the flight deck: x0, x1, floor;  door window: width, height, centre above the axis (M)
