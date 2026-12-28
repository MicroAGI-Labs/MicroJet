#!/usr/bin/env python3
"""Generates a350-900.xml (JSBSim aircraft) from the first-principles aerodynamic model below.
Every number that is a design choice lives in this file; see ../SOURCES.md for the derivations.
  usage: gen_model.py            -> writes ../a350-900.xml and the "aero" line of ../fdm.json (protection angles, CLmax ...)
"""
import json, math, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(HERE)

# ---------------------------------------------------------------- geometry / mass
S, B, MAC, LEMAC = 443.0, 64.75, 9.13, 28.475          # MAC/LEMAC solved from AC doc 7-2/7-3 main-gear load fractions
XREF = LEMAC + 0.25 * MAC; ZREF = -0.60
OEW, OEW_CG = 142000.0, (LEMAC + 0.310 * MAC, 0.0, -0.75)
IXX, IYY, IZZ, IXZ = 10.4e6, 20.6e6, 29.6e6, 0.9e6      # Rx=.264 b/2, Ry=.36 L/2, Rz=.46 (b+L)/4 (Raymer/Roskam wide twin)
TANKS = [("left wing", (33.55, -14.6, -0.85), 23490.0), ("right wing", (33.55, 14.6, -0.85), 23490.0), ("centre", (29.25, 0.0, -1.65), 61350.0)]
PAYLOAD = [("payload-fwd", (17.6, 0, -0.35)), ("payload-aft", (45.2, 0, -0.35)),
           # zero in the intact aircraft; fdm/Damage.cpp sets a negative weight here when the part is gone (order: engine 1, engine 2, left wing, right wing, tail)
           ("lost-eng-1", (25.6, -10.5, -2.8)), ("lost-eng-2", (25.6, 10.5, -2.8)), ("lost-wing-l", (38.0, -24.0, 1.0)), ("lost-wing-r", (38.0, 24.0, 1.0)), ("lost-tail", (61.5, 0, 2.6))]

# ---------------------------------------------------------------- lift
# configuration index: 0 clean, 1 CONF1 (slats), 2 CONF1+F, 3 CONF2, 4 CONF3, 5 FULL
CONF   = [0, 1, 2, 3, 4, 5]
CL0    = [0.191, 0.175, 0.480, 0.610, 0.745, 0.830]    # flaps: 47, 66, 87 and 100 % of the landing increment (deflection x effectiveness + chord extension); lift-off then comes at 9 to 10 deg, 4 to 5 s after VR (Airbus Safety First; BEA F-GLZU).
                                                       # untrimmed (stab 0) CL at fuselage alpha 0, M0.2
SLOPE  = [0.0870, 0.0880, 0.0885, 0.0885, 0.0885, 0.0885]
CLMAX  = [1.42, 1.67, 1.95, 2.07, 2.17, 2.232]          # untrimmed; trimmed 1-g values are ~0.05 lower
ROUND  = [2.0, 2.4, 2.4, 2.4, 2.3, 2.2]                 # deg between linear intersection and alpha(CLmax)
MACHS  = [0.0, 0.30, 0.50, 0.60, 0.70, 0.80, 0.85, 0.89, 0.95]
M_SLOPE= [0.0865, 0.0885, 0.0935, 0.0970, 0.1020, 0.1085, 0.1110, 0.1070, 0.0950]
M_A0   = [-2.20, -2.20, -2.20, -2.22, -2.25, -2.32, -2.36, -2.30, -2.05]
M_CLMAX= [1.42, 1.38, 1.20, 1.08, 0.98, 0.90, 0.82, 0.70, 0.58]
ALPHAS = [-180, -150, -120, -90, -60, -40, -30, -22, -18, -15, -12, -10, -8, -6, -4, -2, 0, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19,
          20, 22, 24, 27, 30, 35, 40, 50, 60, 75, 90, 120, 150, 180]
R = math.radians
def smooth(x, a, b):
    t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def flat_plate(a): return 1.05 * math.sin(2 * R(a))
def cl_curve(alpha, cl0, slope, clmax, rnd):
    """linear -> parabolic knee -> CLmax -> stall drop -> flat plate; mirrored with a lower peak for negative alpha"""
    al = (clmax - cl0) / slope; am = al + rnd; ak = al - rnd
    if alpha <= ak and alpha >= -9: v = cl0 + slope * alpha
    elif alpha > ak:
        if alpha <= am: v = clmax - slope * (am - alpha) ** 2 / (4 * rnd)
        else: v = clmax * (1 - 0.20 * smooth(alpha, am, am + 7))
    else:
        c9 = cl0 - slope * 9; v = c9 - slope * 3.0 * (1 - math.exp((alpha + 9) / 3.0))
    if alpha > am:
        w = smooth(alpha, am + 6, 42); v = v * (1 - w) + flat_plate(alpha) * w
    if alpha < -14:
        w = smooth(-alpha, 14, 34); v = v * (1 - w) + flat_plate(alpha) * w
    return v, ak, am
def clean_params(M):
    f = lambda y: float(np.interp(M, MACHS, y)); sl = f(M_SLOPE); return -f(M_A0) * sl, sl, f(M_CLMAX), 2.0 if M < 0.6 else 2.4
def cl_clean(a, M): return cl_curve(a, *clean_params(M))[0]
def cl_conf(a, c): return cl_clean(a, 0.2) if c == 0 else cl_curve(a, CL0[c], SLOPE[c], CLMAX[c], ROUND[c])[0]

# ---------------------------------------------------------------- drag
CD0    = [0.01380, 0.0190, 0.0226, 0.0330, 0.0485, 0.0605]
KIND   = [0.0440, 0.0380, 0.0368, 0.0368, 0.0372, 0.0380]  # 1/(pi AR e); clean e = .76 (fitted with CD0 and the drag rise to the payload-range chart and to the fuel economy certified for the CO2 standard; OpenAP estimates .78), flaps .87-.91
CD_GEAR = 0.0185
CD_RUD = 0.0000075                                          # drag of the turned rudder per square degree
RE_SLOPE, RE_REF = 0.0, 18.5e6                              # skin friction falls with the Reynolds number: clean CD0 as (Re / RE_REF)^-RE_SLOPE, CD0 being fitted at RE_REF; slope 0: the same at all heights
def cd_re(Re): return (min(max(Re, 5e6), 45e6) / RE_REF) ** -RE_SLOPE             # above 45 million the roughness of the skin sets the friction
DM = [0.0, 0.70, 0.76, 0.80, 0.82, 0.84, 0.85, 0.86, 0.87, 0.88, 0.89, 0.90, 0.92, 0.95, 1.0]
CDW5 = [0, 0, 0.0001, 0.0002, 0.00035, 0.0007, 0.0010, 0.0016, 0.0026, 0.0040, 0.0060, 0.0088, 0.0165, 0.0300, 0.055]     # at CL = 0.5
WCL = [0.0, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 1.0]
def cd_wave(M, cl):                                         # drag rise moves by -0.15 Mach per unit CL above .5, a third of that below
    d = (cl - 0.5) * (0.15 if cl > 0.5 else 0.05); extra = 0.0045 * max(0.0, cl - 0.62) * smooth(M, 0.6, 0.8) * 4
    return float(np.interp(M + d, DM, CDW5)) + extra
def cd_sep(a, c):
    cl0, sl, cm, rn = (clean_params(0.2) if c == 0 else (CL0[c], SLOPE[c], CLMAX[c], ROUND[c]))
    _, ak, am = cl_curve(a, cl0, sl, cm, rn)
    if a > ak:
        d = 0.0022 * (a - ak) ** 2 if a <= am else 0.0022 * (am - ak) ** 2 + 0.012 * (a - am)
        w = smooth(a, am + 4, 45); fp = 1.75 * math.sin(R(a)) ** 2
        return d * (1 - w) + max(0.0, fp) * w
    if a < -10:
        w = smooth(-a, 10, 45); return 1.75 * math.sin(R(a)) ** 2 * w + 0.0015 * (-a - 10) * (1 - w)
    return 0.0

# ---------------------------------------------------------------- pitching moment about 25% MAC
CM0   = [0.065, 0.070, 0.090, 0.092, 0.095, 0.105]      # keeps the trimmed stabiliser setting of the former model at the usual CL of each configuration
XNP_M = [0.0, 0.5, 0.7, 0.8, 0.85, 0.89, 0.92, 0.95]
XNP   = [0.485, 0.487, 0.490, 0.495, 0.500, 0.517, 0.540, 0.570]     # stick-fixed neutral point, fraction of MAC: vlm_a350.py .51 rigid, .49 with the 747's measured losses
DXNP  = [0, 0, 0.005, 0.010, 0.015, 0.025]                            # and further aft with the flaps out (vlm_a350.py .497 in CONF 2, .53 in FULL)
# Whole aircraft far beyond the stall, controls neutral, from the parts: tailplane as a plate behind the wing wake (volume 82 m2 x 29.5 m = .598, CN 1.2 sin a, 20 % less dynamic pressure at 30 deg),
# wing with its centre of pressure moving from 25 % to about 45 % of the chord, nose and nacelles ahead of the centre of gravity
CM_POST = ([30, 40, 50, 60, 75, 90, 120, 150, 180], [-0.33, -0.53, -0.68, -0.80, -0.93, -1.00, -0.85, -0.45, 0.0])
CM_NEG  = ([25, 40, 60, 90, 120, 150, 180], [0.33, 0.55, 0.80, 1.00, 0.85, 0.45, 0.0])
CM_BREAK = (0.0, 8, 32, 48)                                 # nose-down break right after the stall: size (one, or one for each configuration), degrees from alpha(CLmax) to its full size, and between which angles it fades into CM_POST (Boeings: common/boeing/specs.py)
def cm_sep(a, c):
    cl0, sl, cm, rn = (clean_params(0.2) if c == 0 else (CL0[c], SLOPE[c], CLMAX[c], ROUND[c]))
    v, ak, am = cl_curve(a, cl0, sl, cm, rn); lin = CM0[c] + cl_conf(a, c) * (0.25 - XNP[0] - DXNP[c])
    if a > ak:
        d = -0.0042 * (min(a, am + 15) - ak); w = smooth(a, am + 4, 42); return d * (1 - w) + (float(np.interp(a, *CM_POST)) - lin) * w - (CM_BREAK[0][c] if isinstance(CM_BREAK[0], (list, tuple)) else CM_BREAK[0]) * smooth(a, am, am + CM_BREAK[1]) * (1 - smooth(a, *CM_BREAK[2:]))
    if a < -12:
        w = smooth(-a, 12, 34); return (float(np.interp(-a, *CM_NEG)) - lin) * w
    return 0.0

# ---------------------------------------------------------------- everything else that belongs to the type (common/airbus/gen_fdm.py replaces these for the other Airbus types)
NAME, TITLE = "Airbus A350-941", "A350-900 / Trent XWB-84, WV020 (MTOW 283 t)"
AREAS = (82.0, 31.5, 51.0, 30.0)                            # tailplane area and arm, fin area and arm
EYE = (2.9, -0.53, 0.95)
ENGINES = [(25.6, -10.5, -2.80), (25.6, 10.5, -2.80)]       # where the thrust acts; 1.5 deg toe-in, 2 deg nose-up inclination of the pylon-mounted engine
GROUND = os.path.join(HERE, "ground.json")
GE_CONF = [1] * 6                                                           # share of the lattice's gain in lift near the ground, by configuration (common/boeing/specs.py: published lift-off attitudes)
GE_747, GE_LAT747 = False, -0.0973                                      # True for the Boeing types (gen_fdm.py there)
def ge_moment(g):
    """Nose-down moment near the ground per unit of lift, measured by Boeing on the 747 (D6-30643, pages 19.0-3 and 19.0-9 in NASA CR-114494): -0.061 per CL with the wheels on the ground, within 10 % the same at all angles of
    attack, fading with the height of the wheels. Boeing types: scaled with the size of the effect that the lattice gives the shape at 0.10 spans and small angles. Airbus types: as measured. The lattice alone grows with the angle
    of attack; held at the recorded attitude, the A330 (Taipei 2016) then needs up to 5 degrees and the A350-1000 (Heathrow 2022) up to 9 degrees more elevator than the recorder shows, with the measured curve 2 and 2.5."""
    ft = [0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 60, 70, 83, 999]; k = [1, .955, .90, .82, .74, .655, .57, .48, .40, .32, .25, .15, .07, 0, 0]; lat = g["cm"][g["hb"].index(.1)]; size = (lat[0] + lat[1]) / 2 / GE_LAT747 if GE_747 else 1.0
    return [[round(-.061 * size * float(np.interp((h - .078) * 195.7, ft, k)), 4)] * len(g["alpha"]) for h in g["hb"]]
CLA_RAD = 5.05
FLEX_WING, FLEX_TAIL = -0.0045, -0.0085                     # lift lost per kPa of dynamic pressure: wing, tail
CL_STAB, CL_ELEV, CL_Q, CL_AD = 0.628, 0.300, 6.6, 1.65     # per rad, tailplane: size of the change
CM_STAB, CM_ELEV, CM_Q, CM_AD = 2.17, 1.04, -18.0, -5.7
CD_SP = [0.052, 0.058, 0.070, 0.080, 0.090, 0.100]
CM_SP = [0.060, 0.070, 0.085, 0.100, 0.115, 0.130]             # all spoilers out: the nose tends up, the more the flaps are out, because the lift that is lost sits far back; from the 747 (D6-30643 pages 4.0-23 to -25: 0.08 flaps up, 0.12 to 0.14 flaps 30)
CY_B, CY_R, CY_P, CY_RUD = -0.80, 0.38, 0.08, 0.195
CL_B = (0.155, 0.130, 0.0748)                               # dihedral effect: clean and flaps at no lift, and per unit of lift
CL_P = (0.39, 0.10)                                         # roll damping, and its rise to Mach .85
CL_R = (0.04, 0.17, -0.06, 0.145)                           # clean: a + b CL; flaps: c + d CL
CN_P = (-0.018, -0.070, 0.051, -0.155)
CL_AIL_IN, CL_AIL_OUT, CL_RUD = 0.00098, 0.00098, -0.018    # ailerons per degree; rudder: with the trailing edge to the right the fin is pulled to the left above the centre of gravity, so it rolls the aircraft to the left (lattice, body axes: -.0176 clean, -.0182 CONF 2, -.0190 CONF FULL); until 28 December the sign was wrong
AIL_Q, AIL_IN_EFF, AIL_OUT_EFF = [0, 60, 230, 390, 470], [1, 0.97, 0.80, 0.62, 0.52], [1, 0.94, 0.50, 0.12, -0.08]
CN_B, CN_R, CN_RUD, CN_SP = 0.105, -0.195, 0.0925, 0.0085
RUD = 1.20                                                  # rudder power of the A350s: fitted to the minimum control speed on the ground, 124 kt (-900) and 126 kt (-1000), which the light end of the take-off charts asks for (SOURCES.md); 1.17 until the roll due to rudder had its right sign, with which the aircraft leans into the swing and goes .8 m further aside; the other types start from RUD0 and have a factor of their own (gen_fdm.py)
RUD0 = CY_RUD, CN_RUD, CL_RUD
CY_RUD, CN_RUD, CL_RUD = (round(a * RUD, 4) for a in (CY_RUD, CN_RUD, CL_RUD))
SP_YAW_AIL = -0.00006

# ---------------------------------------------------------------- XML helpers
def t1(prop, xs, ys, ind=10):
    s = " " * ind; r = f'{s}<table><independentVar lookup="row">{prop}</independentVar><tableData>\n'
    return r + "".join(f"{s}  {x:g} {y:.6g}\n" for x, y in zip(xs, ys)) + f"{s}</tableData></table>\n"
def t2(pr, pc, rows, cols, fn, ind=10):
    s = " " * ind; r = f'{s}<table><independentVar lookup="row">{pr}</independentVar><independentVar lookup="column">{pc}</independentVar><tableData>\n'
    r += s + "        " + " ".join(f"{c:9g}" for c in cols) + "\n"
    for x in rows: r += s + f"{x:8g}" + " ".join(f"{fn(x, c):9.5f}" for c in cols) + "\n"
    return r + f"{s}</tableData></table>\n"
P = lambda p: f"          <property>{p}</property>\n"
V = lambda v: f"          <value>{v:g}</value>\n"
def func(name, body, op="product", desc=""):
    if op == "product" and body.count("</table>") == 1 and "<property>" not in body and "<value>" not in body: body += V(1.0)
    d = f"        <description>{desc}</description>\n" if desc else ""
    return f'      <function name="{name}">\n{d}        <{op}>\n{body}        </{op}>\n      </function>\n'
D2R = math.pi / 180
# roll spoilers: half of the lift loss of both wings times the arm of the panels (12.8 m from the 3D model, 0.198 of the span); 8 % is lost to the spanwise spreading of the lift change
CL_SP = [-0.32, -0.40, -0.55, -0.66, -0.78, -0.90]
# the lift lost to raised panels shrinks as the wing nears its stall, because the flow over the rear of the wing is already slow there: fitted so that the speed at the angle-of-attack
# protection rises by 13 % with full speedbrakes, as VLS does in the flight recorder of F-HREV (BEA2020-0065); includes the general loss of attached flow of "att"
SP_AL = [[-40, 0.1], [-25, 0.35], [-14, 1], [4, 1], [10, 0.81], [14, 0.68], [22, 0.4], [35, 0.15], [60, 0.03]]
# near the speed of sound it shrinks much earlier (747, NASA CR-114494 page 2.0-23, over its value at a small angle; wing design plane = body + 2 deg; 8 deg on is judgement). SP_HM: None = not used, else how far the cruise Mach number lies above the 747's
SP_HM = None
SP_HMA, SP_HMM = [2, 4, 6, 8, 12], [.78, .80, .83, .85, .88, .90, .92, .95]
SP_HMK = [[1, 1, 1, 1, 1, .97, .65, .38], [1, 1, 1, 1, .82, .53, .38, .22], [1, 1, .95, .56, .32, .18, .07, .10], [.95, .85, .50, .30, .15, .08, .05, .05], [.80, .65, .35, .20, .10, .05, .05, .05]]
SP_Y = [7.07, 9.33, 11.69, 13.54, 15.45, 17.32, 19.15]; SP_W = [1.2, 1.2, 1, 1, 0.95, 0.9, 0.75]
SP_ARM = sum(a * b for a, b in zip(SP_Y, SP_W)) / sum(SP_W); CL_ROLL_SP = [round(-c / 2 * SP_ARM / B * 0.92, 4) for c in CL_SP]
GE_GAIN = 1.0                                               # share of the lift the lattice gains near the ground that the aircraft really gains
qS, qSb, qSc = P("aero/qbar-area"), P("aero/qbar-area") + P("metrics/bw-ft"), P("aero/qbar-area") + P("metrics/cbarw-ft")
AL, MA, CF = "aero/alpha-deg", "velocities/mach", "sky/conf"

def aerodynamics():
    x = "  <aerodynamics>\n"
    x += func("aero/sky/flex", V(1.0) + "          <product>\n" + P("aero/qbar-psf") + V(FLEX_WING * 0.04788026) + "          </product>\n", "sum", "aeroelastic washout of the flexible wing: -0.45% lift per kPa")
    x += func("aero/sky/flex-tail", V(1.0) + "          <product>\n" + P("aero/qbar-psf") + V(FLEX_TAIL * 0.04788026) + "          </product>\n", "sum", "tail / control aeroelastic loss: -0.85% per kPa")
    # length / (2 V) from the present airspeed: JSBSim updates aero/bi2vel and aero/ci2vel only after these functions, and at standstill they have no limit
    for n, m in (("b", "metrics/bw-ft"), ("c", "metrics/cbarw-ft")):
        x += f'''      <function name="aero/sky/{n}2v">
        <quotient> <property>{m}</property> <product> <value>2</value> <max> <property>velocities/vt-fps</property> <value>20</value> </max> </product> </quotient>
      </function>
'''
    x += func("aero/sky/p-hat", "          <sum>\n" + P("velocities/p-aero-rad_sec") + P("sky/p-gust") + "          </sum>\n" + P("aero/sky/b2v"))
    x += func("aero/sky/q-hat", "          <sum>\n" + P("velocities/q-aero-rad_sec") + P("sky/q-gust") + "          </sum>\n" + P("aero/sky/c2v"))
    x += func("aero/sky/r-hat", "          <sum>\n" + P("velocities/r-aero-rad_sec") + P("sky/r-gust") + "          </sum>\n" + P("aero/sky/b2v"))
    x += func("aero/sky/att-tail", t1(AL, [-90, -60, -40, -28, -18, 22, 32, 45, 60, 90], [0.1, 0.2, 0.3, 0.6, 1, 1, 0.65, 0.35, 0.22, 0.1]), "product", "attached flow at the tailplane: elevator and stabiliser lose their grip when the tail stalls")
    x += func("aero/sky/att-b", t1("aero/mag-beta-deg", [0, 20, 45, 70, 90], [1, 1, 0.6, 0.2, 0]), "product", "flow along the span instead of over the chord: alpha loses its meaning at 90 deg sideslip")
    x += func("aero/sky/ad-hat", P("aero/alphadot-rad_sec") + P("aero/sky/c2v") + t1("aero/qbar-psf", [1, 8], [0, 1]) + P("aero/sky/att-tail") + P("aero/sky/att-b"), desc="gated at taxi speed where alpha itself is ill-defined")
    GE = json.load(open(GROUND)); GE["cm"] = ge_moment(GE); hb = GE["hb"]      # tools/vlm_ground.py: vortex lattice of this shape over a mirror image
    x += func("aero/sky/CL-clean", t2(AL, MA, ALPHAS, MACHS, cl_clean) + P("aero/sky/flex"))
    x += func("aero/sky/CL-hl", t2(AL, CF, ALPHAS, CONF, lambda a, c: cl_conf(a, c) - cl_conf(a, 0)), "product")
    x += func("aero/sky/CL-free", P("aero/sky/CL-clean") + P("aero/sky/CL-hl"), "sum", "wing and body lift coefficient away from the ground")
    ge = t2("aero/h_b-mac-ft", "aero/sky/CL-free", hb, GE["cl"], lambda h, c: 1 + GE_GAIN * (GE["lift"][hb.index(h)][GE["cl"].index(c)] - 1)); own = any(k != 1 for k in GE_CONF)
    if own: ge = V(1.0) + "          <product>\n            <difference>\n" + ge + V(1.0) + "            </difference>\n" + t1(CF, CONF, GE_CONF) + "          </product>\n"
    x += func("aero/sky/ge-lift", ge, "sum" if own else "product", "ground effect on lift: less at high lift, where the image vortices slow the air over the wing")
    x += func("aero/sky/ge-ind", t1("aero/h_b-mac-ft", hb, GE["ind"]), "product", "ground effect on induced drag per lift squared")
    x += func("aero/sky/CL-wb", P("aero/sky/CL-free") + P("aero/sky/ge-lift") + P("aero/sky/att-b"))
    x += func("aero/sky/att", t1(AL, [-40, -25, -14, 14, 22, 35, 60], [0.1, 0.35, 1, 1, 0.55, 0.25, 0.05]), "product", "attached-flow fraction for wing controls")
    x += func("aero/sky/CL-sp", P("sky/sp-lift") + t1(CF, CONF, CL_SP) + t1(AL, [a for a, _ in SP_AL], [k for _, k in SP_AL])
              + (t2(AL, MA, SP_HMA, [round(x + SP_HM, 3) for x in SP_HMM], lambda a, M: SP_HMK[SP_HMA.index(a)][[round(x + SP_HM, 3) for x in SP_HMM].index(M)]) if SP_HM is not None else ""))
    x += func("aero/sky/CL-ail", P("sky/ail-sym-deg") + V(0.0085) + P("aero/sky/flex") + P("aero/sky/att"), desc="symmetric aileron (load alleviation), relative to the scheduled droop")
    x += func("aero/sky/CL-tail", "          <sum>\n            <product>\n" + P("sky/stab-deg") + V(-CL_STAB * D2R) + "            </product>\n            <product>\n" + P("sky/elev-deg") + V(CL_ELEV * D2R) + "            </product>\n          </sum>\n" + P("aero/sky/flex-tail") + P("aero/sky/att-tail"))
    x += func("aero/sky/CL-dyn", "            <product>\n" + P("aero/sky/q-hat") + V(CL_Q) + "            </product>\n            <product>\n" + P("aero/sky/ad-hat") + V(CL_AD) + "            </product>\n", "sum")
    x += func("aero/sky/CL-tot", P("aero/sky/CL-wb") + P("aero/sky/CL-sp") + P("aero/sky/CL-ail") + P("aero/sky/CL-tail") + P("aero/sky/CL-dyn"), "sum")
    x += func("aero/sky/CD-ind", P("aero/sky/CL-tot") + P("aero/sky/CL-tot") + t1(CF, CONF, KIND) + P("aero/sky/ge-ind"))
    x += func("aero/sky/CD-wave", t2(MA, "aero/sky/CL-tot", DM, WCL, cd_wave), "product")
    x += func("aero/sky/CD-sep", t2(AL, CF, ALPHAS, CONF, cd_sep) + P("aero/sky/att-b"), "product")
    x += func("aero/sky/CD-par", t1(CF, CONF, CD0) + "          <product>\n" + P("sky/gear-drag") + V(CD_GEAR) + "          </product>\n"
              + "          <product>\n" + P("sky/sp-drag") + t1(CF, CONF, CD_SP) + "          </product>\n"
              + "          <product>\n" + P("aero/beta-rad") + P("aero/beta-rad") + V(0.55) + "          </product>\n"
              + "          <product>\n" + P("sky/rud-deg") + P("sky/rud-deg") + V(CD_RUD) + "          </product>\n"
              + "          <product>\n" + P("sky/ail-diff-abs") + V(0.00010) + "          </product>\n"
              + "          <product>\n" + P("sky/stab-elev") + P("sky/stab-elev") + V(0.0000105) + "          </product>\n"
              + ("          <product>\n" + V(CD0[0]) + t1("aero/Re", [x * 1e6 for x in (5, 8, 12, 16, 20, 25, 31, 38, 45)], [cd_re(x * 1e6) - 1 for x in (5, 8, 12, 16, 20, 25, 31, 38, 45)]) + "          </product>\n" if RE_SLOPE else ""), "sum")
    x += func("aero/sky/CD-tot", P("aero/sky/CD-par") + P("aero/sky/CD-ind") + P("aero/sky/CD-wave") + P("aero/sky/CD-sep"), "sum")
    ax = lambda n, b: f'    <axis name="{n}">\n{b}    </axis>\n'
    x += ax("LIFT", func("aero/force/lift", qS + P("aero/sky/CL-tot")))
    x += ax("DRAG", func("aero/force/drag", qS + P("aero/sky/CD-tot")))
    # ---- lateral / directional (per rad unless noted)
    x += ax("SIDE", func("aero/force/side", qS + "          <sum>\n"
        + "          <product>\n" + P("aero/beta-rad") + t1("aero/beta-deg", [-90, -60, -45, -25, 0, 25, 45, 60, 90], [round(v * CY_B / 0.80, 4) + 0.0 for v in (0, 0.32, 0.50, 0.74, 0.80, 0.74, 0.50, 0.32, 0)]) + t1(CF, CONF, [1, 1.03, 1.07, 1.12, 1.17, 1.22]) + "          </product>\n"
        + "          <product>\n" + P("aero/sky/r-hat") + V(CY_R) + "          </product>\n          <product>\n" + P("aero/sky/p-hat") + V(CY_P) + "          </product>\n"
        + "          <product>\n" + P("sky/rud-eff-deg") + V(-CY_RUD * D2R) + P("aero/sky/flex-tail") + "          </product>\n          </sum>\n"))
    # vortex lattice of the A350's own shape, corrected by the ratio between NASA's measured 747 and the same lattice of the 747 (tools/vlm_a350.py): -.19 to -.20 clean at CL .55, -.22 in CONF 2 at 1.2, -.21 to -.23 in FULL at 1.45
    clb = lambda a, c: -((CL_B[0] if c < 2 else CL_B[1]) + CL_B[2] * max(-0.3, min(cl_conf(a, c), 2.2))) if abs(a) < 30 else -0.08
    clr = lambda a, c: CL_R[0] + CL_R[1] * max(0.0, min(cl_conf(a, c), 2.0)) if c == 0 else max(0.05, CL_R[2] + CL_R[3] * min(cl_conf(a, c), 2.2))      # 747: .101 at CL 1.11, .195 at 1.76
    cnp = lambda a, c: CN_P[0] + CN_P[1] * max(0.0, min(cl_conf(a, c), 2.0)) if c == 0 else min(-0.015, CN_P[2] + CN_P[3] * min(cl_conf(a, c), 2.0))  # 747: -.121 and -.222
    cnb = [0.0, 0.5, 0.8, 0.89, 0.95]
    x += ax("ROLL",
        func("aero/moment/l-beta", qSb + P("aero/beta-rad") + t2(AL, CF, [-30, -10, -5, 0, 5, 10, 15, 20, 30], CONF, clb))
      + func("aero/moment/l-p", qSb + P("aero/sky/p-hat") + t2(AL, MA, [-40, -20, -14, 0, 11, 15, 18, 22, 35, 60], [0.0, 0.5, 0.85, 0.95], lambda a, M: (-CL_P[0] - CL_P[1] * (M / .85) ** 2) * float(np.interp(a, [-40, -20, -14, 11, 15, 18, 22, 35, 60], [.25, .3, 1, 1, .85, .30, .10, .3, .3]))) + t1(CF, CONF, [1, 1, 1.08, 1.13, 1.19, 1.25]) + P("aero/sky/flex"))
      + func("aero/moment/l-r", qSb + P("aero/sky/r-hat") + t2(AL, CF, [-30, -10, 0, 5, 10, 15, 25, 40], CONF, clr))
      + func("aero/moment/l-ail-in", qSb + P("sky/ail-in-deg") + V(CL_AIL_IN) + t1("aero/qbar-psf", AIL_Q, AIL_IN_EFF) + P("aero/sky/att"))
      + func("aero/moment/l-ail-out", qSb + P("sky/ail-out-deg") + V(CL_AIL_OUT) + t1("aero/qbar-psf", AIL_Q, AIL_OUT_EFF) + P("aero/sky/att"), desc="outboard aileron loses effect with q (wing twist)")
      + func("aero/moment/l-sp", qSb + P("sky/sp-roll") + t1(CF, CONF, CL_ROLL_SP) + P("aero/sky/att"))
      + func("aero/moment/l-rud", qSb + P("sky/rud-eff-deg") + V(CL_RUD * D2R) + P("aero/sky/flex-tail"))
      + func("aero/moment/l-asym", qSb + P("sky/roll-asym")))
    x += ax("PITCH",
        func("aero/moment/m-basic", qSc + "          <sum>\n" + t1(CF, CONF, CM0) + "          <product>\n" + P("aero/sky/CL-wb") + "            <difference>\n" + V(0.25) + t1(MA, XNP_M, XNP) + t1(CF, CONF, DXNP) + "            </difference>\n          </product>\n"
             + t2(AL, CF, ALPHAS, CONF, cm_sep) + "          </sum>\n" + P("aero/sky/att-b"))
      + func("aero/moment/m-stab", qSc + "          <sum>\n            <product>\n" + P("sky/stab-deg") + V(CM_STAB * D2R) + "            </product>\n            <product>\n" + P("sky/elev-deg")
             + V(-CM_ELEV * D2R) + t1("sky/elev-deg", [-32, -25, -15, 0, 10, 18], [0.80, 0.88, 0.97, 1, 0.97, 0.88]) + "            </product>\n          </sum>\n" + P("aero/sky/flex-tail") + P("aero/sky/att-tail"))
      + func("aero/moment/m-q", qSc + P("aero/sky/q-hat") + V(CM_Q))
      + func("aero/moment/m-ad", qSc + P("aero/sky/ad-hat") + V(CM_AD))
      + func("aero/moment/m-sp", qSc + P("sky/sp-lift") + t1(CF, CONF, CM_SP))
      + func("aero/moment/m-ge", qSc + "          <sum>\n" + P("aero/sky/CL-free") + P("aero/sky/CL-sp") + "          </sum>\n" + P("aero/sky/att-tail") + P("aero/sky/att-b") + t2("aero/h_b-mac-ft", AL, hb, GE["alpha"], lambda h, a: GE["cm"][hb.index(h)][GE["alpha"].index(a)])))
    x += ax("YAW",
        func("aero/moment/n-beta", qSb + P("aero/beta-rad") + t1("aero/beta-deg", [-60, -30, -20, 0, 20, 30, 60], [round(v * CN_B / 0.105, 5) for v in (0.05, 0.10, 0.108, 0.105, 0.108, 0.10, 0.05)]) + t1(MA, cnb, [1, 1.05, 1.18, 1.15, 1.05]) + t1(CF, CONF, [1, 1, 1.05, 1.08, 1.14, 1.20]) + P("aero/sky/flex-tail"))
      + func("aero/moment/n-r", qSb + P("aero/sky/r-hat") + V(CN_R) + t1(CF, CONF, [1, 1.02, 1.05, 1.10, 1.20, 1.30]))
      + func("aero/moment/n-p", qSb + P("aero/sky/p-hat") + t2(AL, CF, [-10, 0, 5, 10, 15, 25], CONF, cnp))
      + func("aero/moment/n-rud", qSb + P("sky/rud-eff-deg") + V(CN_RUD * D2R) + P("aero/sky/flex-tail"))
      + func("aero/moment/n-sp", qSb + P("sky/sp-roll") + V(CN_SP))
      + func("aero/moment/n-ail", qSb + "          <sum>\n" + P("sky/ail-in-deg") + P("sky/ail-out-deg") + "          </sum>\n" + P("aero/sky/CL-wb") + V(SP_YAW_AIL))
      + func("aero/moment/n-asym", qSb + P("sky/yaw-asym")))
    return x + "  </aerodynamics>\n"

def xml():
    loc = lambda n, p, u="M": f'<location name="{n}" unit="{u}"><x>{p[0]:.4f}</x><y>{p[1]:.4f}</y><z>{p[2]:.4f}</z></location>'
    x = f"""<?xml version="1.0"?>
<!-- GENERATED by tools/gen_model.py - edit that file, not this one. Structural frame: metres, X aft of the nose tip, Y right, Z up from the fuselage section centre. -->
<fdm_config name="{NAME}" version="2.0" release="BETA">
  <fileheader><author>MicroJet</author><description>{TITLE}. Gear, engines, actuators and systems are co-simulated by src/fdm and enter through external_reactions and the sky/* properties.</description></fileheader>
  <metrics>
    <wingarea unit="M2">{S}</wingarea><wingspan unit="M">{B}</wingspan><chord unit="M">{MAC}</chord>
    <htailarea unit="M2">{AREAS[0]}</htailarea><htailarm unit="M">{AREAS[1]}</htailarm><vtailarea unit="M2">{AREAS[2]}</vtailarea><vtailarm unit="M">{AREAS[3]}</vtailarm>
    {loc("AERORP", (XREF, 0, ZREF))}
    {loc("EYEPOINT", EYE)}
    {loc("VRP", (0, 0, 0))}
  </metrics>
  <mass_balance negated_crossproduct_inertia="false">
    <ixx unit="KG*M2">{IXX:g}</ixx><iyy unit="KG*M2">{IYY:g}</iyy><izz unit="KG*M2">{IZZ:g}</izz><ixz unit="KG*M2">{IXZ:g}</ixz>
    <emptywt unit="KG">{OEW:g}</emptywt>
    {loc("CG", OEW_CG)}
"""
    for n, p in PAYLOAD: x += f'    <pointmass name="{n}"><weight unit="KG">0</weight>{loc("POINTMASS", p)}</pointmass>\n'
    x += "  </mass_balance>\n  <ground_reactions/>\n  <propulsion>\n"
    for n, p, c in TANKS: x += f'    <tank type="FUEL"><!-- {n} --><location unit="M"><x>{p[0]}</x><y>{p[1]}</y><z>{p[2]}</z></location><capacity unit="KG">{c:g}</capacity><contents unit="KG">0</contents><density unit="KG/L">0.785</density></tank>\n'
    x += "  </propulsion>\n  <external_reactions>\n"
    for k, (ex, y, z) in enumerate(ENGINES):
        x += f'    <force name="thrust-{k + 1}" frame="BODY"><location unit="M"><x>{ex}</x><y>{y}</y><z>{z:.2f}</z></location><direction><x>0.9993</x><y>{0.0262 * (1 if y < 0 else -1)}</y><z>-0.0349</z></direction></force>\n'
    for n in ("gear-x", "gear-y", "gear-z"):
        d = {"gear-x": (1, 0, 0), "gear-y": (0, 1, 0), "gear-z": (0, 0, 1)}[n]
        x += f'    <force name="{n}" frame="BODY"><location unit="M"><x>{XREF}</x><y>0</y><z>{ZREF}</z></location><direction><x>{d[0]}</x><y>{d[1]}</y><z>{d[2]}</z></direction></force>\n'
    for n, d in (("gear-l", (1, 0, 0)), ("gear-m", (0, 1, 0)), ("gear-n", (0, 0, 1))):
        x += f'    <moment name="{n}" frame="BODY"><direction><x>{d[0]}</x><y>{d[1]}</y><z>{d[2]}</z></direction></moment>\n'
    x += "  </external_reactions>\n" + aerodynamics() + "</fdm_config>\n"
    return x

def derived():
    """alpha protection schedule from the lift tables: alpha-max just below CLmax, prot at 1.12 Vs, floor in between"""
    out = {"conf": CONF, "alpha_max": [], "alpha_floor": [], "alpha_prot": [], "alpha_stall": [], "alpha_warn": [], "clmax_1g": []}
    TRIM = 0.05
    def inv(c, cl):
        lo, hi = -5.0, cl_curve(0, *((clean_params(.2)) if c == 0 else (CL0[c], SLOPE[c], CLMAX[c], ROUND[c])))[2]
        for _ in range(60):
            m = (lo + hi) / 2
            if cl_conf(m, c) < cl: lo = m
            else: hi = m
        return (lo + hi) / 2
    for c in CONF:
        am = cl_curve(0, *((clean_params(.2)) if c == 0 else (CL0[c], SLOPE[c], CLMAX[c], ROUND[c])))[2]; cm = CLMAX[c] - TRIM
        out["alpha_stall"].append(round(am, 2)); out["alpha_max"].append(round(am - 0.6, 2)); out["clmax_1g"].append(round(cm, 3))
        out["alpha_prot"].append(round(inv(c, cm / 1.125 ** 2 + TRIM), 2)); out["alpha_floor"].append(round(inv(c, cm / 1.06 ** 2 + TRIM), 2)); out["alpha_warn"].append(round(inv(c, cm / 1.055 ** 2 + TRIM), 2))
    out["mach"] = MACHS; out["alpha_prot_mach"], out["alpha_max_mach"], out["alpha_warn_mach"] = [], [], []
    for M in MACHS:
        cl0, sl, cm, rn = clean_params(M); am = (cm - cl0) / sl + rn
        lo, hi = -5.0, am
        for _ in range(60):
            m = (lo + hi) / 2; lo, hi = (m, hi) if cl_curve(m, cl0, sl, cm, rn)[0] < (cm - TRIM) / 1.055 ** 2 + TRIM else (lo, m)
        out["alpha_warn_mach"].append(round(lo, 2)); out["alpha_max_mach"].append(round(am - 0.6, 2)); out["alpha_prot_mach"].append(round((cm / (1.125 ** 2 if M < .7 else 1.17) - cl0) / sl + 0.1, 2))
    return out

def aero_block(d):
    """everything the control laws / speed model need to know about the aerodynamics, kept consistent with the XML"""
    PSF = 47.880259
    return {"s": S, "b": B, "mac": MAC, "lemac": LEMAC, "ref_z": ZREF, "cla": CLA_RAD, "clmax_1g": d["clmax_1g"], "alpha_prot": d["alpha_prot"], "alpha_floor": d["alpha_floor"], "alpha_max": d["alpha_max"], "alpha_stall": d["alpha_stall"], "alpha_warn": d["alpha_warn"], "alpha_warn_mach": d["alpha_warn_mach"],
            "mach": MACHS, "clmax_mach": [round(c - 0.05, 3) for c in M_CLMAX], "alpha_prot_mach": d["alpha_prot_mach"], "alpha_max_mach": d["alpha_max_mach"],
            "cm_elevator": CM_ELEV, "cm_stab": CM_STAB, "flex_tail_per_kpa": FLEX_TAIL, "cn_rudder": CN_RUD, "cl_aileron_per_deg": CL_AIL_IN,
            "ail_in_eff": [[round(q * PSF), v] for q, v in zip(AIL_Q, AIL_IN_EFF)], "ail_out_eff": [[round(q * PSF), v] for q, v in zip(AIL_Q, AIL_OUT_EFF)],
            "cl_roll_spoiler": CL_ROLL_SP, "cl_spoiler": CL_SP, "spoiler_alpha": SP_AL, "cl_zero": CL0}

if __name__ == "__main__":
    open(os.path.join(OUT, "a350-900.xml"), "w").write(xml())
    d = derived(); f = os.path.join(OUT, "fdm.json")
    lines = open(f).read().split("\n")                       # replace the one-line "aero" entry, keep the hand-written rest untouched
    lines = [' "aero": ' + json.dumps(aero_block(d)) + "," if l.startswith(' "aero":') else l for l in lines]
    open(f, "w").write("\n".join(lines)); print(json.dumps(d))
