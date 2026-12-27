#!/usr/bin/env python3
"""Outer shape of the seven Boeing types as numbers, read from Boeing's own CAD three-views (trace/<type>.json, tool views.py; body lines: lines.json, made by read_lines.py). What is measured and what is assumed: SHAPE_NOTES.md.
Same frame and same names as ../airbus/shape.py: metres, x aft of the nose tip, y to the right, z up from the middle between crown and keel of the constant body section. Lists of the wing are (y, x), of the fin (z, x).
More than the Airbus one:
  s.section(x, phi)         body section as points (y, z), phi 0 = crown .. pi = keel (double lobe; 747 with upper deck); s.sec = its numbers
  w["slat_kind"]            for each entry of w["slats"] (all leading edge devices, inside to outside): "slat" | "krueger"
  w["flap_kind"]            for each flap: number of slots (1, 2, 3);  s.flap_aft = line of the last flap element, w["tab_c"] its share of the flap chord
  w["ail_kind"]             for each entry of w["ail"]: "flaperon" | "inboard" | "outboard";  w["ail_tab"], h["tab"], v["tab"]: tabs that are drawn
  w["spoiler_kind"]         "flight" | "ground";   w["pylon"]: span stations of the pylons
  s.engines                 left to right; the 727 has three, the middle one with an S-duct: s.duct = {"lip": (x, y, z, r), "exhaust": (x, y, z, r)}
  s.h["on"]                 "body" | "fin" (727: tailplane on top of the fin, s.h["root"] is its half breadth there)
  s.gear_geo                wheels: {leg: dict(x, y, axles [x..], twin, d, w)};  s.ground(x) = height of the ground under the standing aircraft in this frame (as drawn)
Usage: shape.py            table of areas, mean chords and tail areas against published figures"""
import json, os, sys; import numpy as np
from scipy.interpolate import PchipInterpolator
H_ = os.path.dirname(os.path.abspath(__file__)); LINES = json.load(open(H_ + "/lines.json"))

class Poly:
    """straight pieces through (y, x), the end pieces extended"""
    def __init__(self, pts): p = np.array(pts, float); self.y, self.x = p[:, 0], p[:, 1]
    def __call__(self, y):
        y = np.asarray(y, float); r = np.interp(y, self.y, self.x); a = (self.x[1] - self.x[0]) / (self.y[1] - self.y[0]); b = (self.x[-1] - self.x[-2]) / (self.y[-1] - self.y[-2])
        r = np.where(y < self.y[0], self.x[0] + a * (y - self.y[0]), r); return np.where(y > self.y[-1], self.x[-1] + b * (y - self.y[-1]), r)

# ------------------------------------------------------------------------------------------------ wings (y, x)
#   s = Boeing's reference area, mac / lemac = reference chord: published value, its place read from the "percent MAC" scale of the gear load charts (airport manual, chapter 7.4) with the printed wheelbase
W737 = dict(of="b737-800", s=124.6, mac=3.96, lemac=17.66, b=35.79, root=1.88,
    le=[(1.88, 14.68), (4.659, 16.717), (5.066, 16.811), (16.52, 22.964)], te=[(1.88, 21.172), (5.067, 21.183), (10.45, 22.658), (16.52, 24.667)],
    fillet=[(1.80, 14.40), (1.88, 14.68)],
    tip=dict(kind="blended", le=[(16.52, 22.964), (16.80, 23.12), (16.98, 23.30), (17.23, 24.0), (17.55, 24.79), (17.86, 25.53), (17.895, 25.73)], te=[(16.52, 24.667), (16.80, 24.70), (16.98, 24.74), (17.23, 24.98), (17.55, 25.49), (17.86, 25.99), (17.895, 26.03)],
             z=[(16.52, 0.0), (16.80, .12), (16.98, .33), (17.23, .98), (17.55, 1.92), (17.86, 2.81), (17.895, 2.92)]),
    zm=[(1.88, -1.03), (3.0, -.90), (5.06, -.726), (8.06, -.32), (12.06, .07), (16.52, .50)], tc=[(0, .155), (1.88, .150), (5.06, .125), (10.5, .112), (16.5, .105)],
    flaps=[(1.94, 5.02), (5.07, 10.47)], flap_kind=[2, 2], flap_x=[(1.88, 20.05), (4.56, 20.60), (5.07, 20.613), (10.44, 22.354)], flap_aft=[(1.88, 20.95), (4.0, 20.95), (5.07, 21.0), (10.45, 22.514)], tab_c=.36,
    ail=[(10.59, 14.11)], ail_kind=["outboard"], ail_x=[(10.59, 22.306), (14.11, 23.501)], ail_tab=[(10.59, 12.72)],
    spoilers=[(2.17, 4.56), (5.07, 6.16), (6.16, 7.14), (7.14, 8.15), (8.15, 9.17), (9.17, 10.43)], spoiler_kind=["ground", "flight", "flight", "flight", "flight", "ground"], spoiler_x=[(2.17, 20.045), (4.56, 20.05), (5.07, 19.93), (10.43, 21.791)],
    slats=[(1.96, 3.19), (3.19, 4.46), (5.48, 8.26), (8.26, 11.01), (11.01, 13.76), (13.76, 16.48)], slat_kind=["krueger"] * 2 + ["slat"] * 4, slat_x=[(1.88, 15.035), (2.23, 15.443), (3.75, 16.564), (5.25, 17.526), (8.01, 18.98), (13.53, 21.885), (16.30, 23.343)],
    pylon=[4.83], tracks=[(4.15, 21.8), (6.35, 22.57), (8.90, 23.27)], front_spar=[(4.07, 17.014), (16.59, 23.606)], rear_spar=[(3.15, 19.001), (16.59, 24.027)])
W727 = dict(of="b727-200", s=157.9, mac=4.59, lemac=21.60, b=32.92, root=1.88,
    le=[(1.88, 17.537), (6.932, 21.572), (15.913, 27.728)], te=[(1.896, 25.184), (6.324, 26.014), (7.541, 26.441), (15.913, 30.179)], fillet=[(1.80, 17.35), (1.88, 17.537)],
    tip=dict(kind="round", le=[(15.913, 27.728), (16.06, 27.94), (16.21, 28.54), (16.36, 29.45), (16.437, 30.40)], te=[(15.913, 30.179), (16.437, 30.413)], z=[(15.913, 0), (16.46, .02)]),
    zm=[(1.88, -1.24), (4.0, -1.17), (7.0, -1.095), (10.0, -.98), (16.0, -.79)], tc=[(0, .135), (1.88, .130), (6.9, .110), (16.4, .090)],
    flaps=[(1.90, 6.24), (7.60, 12.45)], flap_kind=[3, 3], flap_x=[(1.88, 24.40), (6.32, 25.234), (7.57, 25.645), (12.49, 28.154)], flap_aft=[(1.888, 24.624), (6.324, 25.456), (7.678, 25.95), (12.363, 28.30)], tab_c=.30,
    ail=[(6.324, 7.52), (12.524, 15.27)], ail_kind=["inboard", "outboard"], ail_x=[(6.324, 25.234), (7.509, 25.650), (12.524, 28.054), (15.27, 29.28)], ail_tab=[(6.324, 7.509), (12.524, 14.245)],
    spoilers=[(2.30, 3.55), (3.55, 4.79), (4.79, 6.04), (7.86, 8.88), (8.88, 9.90), (9.90, 10.90), (10.90, 11.93)], spoiler_kind=["ground", "ground", "flight", "flight", "flight", "flight", "flight"], spoiler_x=[(2.304, 23.834), (6.044, 24.535), (7.861, 25.079), (11.929, 27.154)],
    slats=[(2.60, 4.03), (4.03, 5.48), (5.48, 6.93), (6.93, 9.43), (9.43, 11.83), (11.83, 14.20), (14.20, 15.90)], slat_kind=["krueger"] * 3 + ["slat"] * 4, slat_x=[(2.329, 18.431), (6.671, 21.900), (16.032, 28.622)],
    pylon=[], tracks=[(2.6, 26.0), (5.9, 26.6), (8.6, 27.8), (11.4, 29.0)])
W747 = dict(of="b747-400", s=541.2, mac=8.32, lemac=29.66, b=64.92, root=3.25,
    le=[(3.251, 21.069), (21.593, 37.755), (31.523, 46.017)], te=[(3.251, 35.913), (11.246, 38.487), (13.345, 39.141), (31.603, 49.770)], fillet=[(3.10, 20.6), (3.251, 21.069)],
    tip=dict(kind="winglet", le=[(31.523, 46.017), (31.62, 46.60), (31.757, 47.243), (32.529, 48.977)], te=[(31.523, 49.73), (31.62, 49.80), (32.529, 50.748)], z=[(31.523, 0), (31.62, .10), (32.50, 1.42)]),
    zm=[(3.25, -2.02), (6.0, -1.91), (9.0, -1.685), (14.0, -.90), (19.0, -.395), (24.0, .077), (29.0, .42), (31.52, .55)], tc=[(0, .134), (3.25, .134), (11.9, .095), (21.2, .080), (31.5, .080)],
    flaps=[(3.30, 11.20), (13.00, 20.80)], flap_kind=[3, 3], flap_x=[(3.251, 34.346), (11.246, 36.914), (12.965, 37.60), (20.825, 42.756)], flap_aft=[(3.251, 35.30), (11.246, 37.862), (12.965, 38.342), (20.825, 43.109)], tab_c=.28,
    ail=[(11.246, 12.965), (21.46, 28.23)], ail_kind=["inboard", "outboard"], ail_x=[(11.246, 36.862), (12.965, 36.90), (21.46, 42.554), (28.23, 46.798)], ail_tab=[],
    spoilers=[(6.35, 8.50), (8.50, 10.68), (13.91, 15.46), (15.46, 17.07), (17.07, 18.68), (18.68, 20.25)], spoiler_kind=["ground", "flight", "flight", "flight", "flight", "flight"], spoiler_x=[(6.351, 33.871), (10.680, 35.269), (13.908, 36.889), (20.253, 41.076)],
    slats=[(6.14, 7.95), (7.95, 9.86), (9.86, 11.72), (12.94, 14.50), (14.50, 16.07), (16.07, 17.63), (17.63, 19.20), (19.20, 20.77), (22.20, 23.60), (23.60, 25.01), (25.01, 26.41), (26.41, 27.82), (27.82, 29.22)], slat_kind=["krueger"] * 13,
    slat_x=[(5.719, 24.527), (10.935, 29.291), (12.438, 30.816), (19.930, 37.636), (21.798, 39.075), (28.799, 44.912)], pylon=[11.94, 21.18], tracks=[(6.3, 38.4), (9.8, 39.4), (14.6, 41.3), (18.6, 43.8)])
W757 = dict(of="b757-200", s=185.3, mac=5.07, lemac=21.16, b=38.05, root=1.88,
    le=[(2.50, 18.43), (18.737, 27.214)], te=[(1.876, 26.241), (7.588, 26.241), (12.326, 27.420), (18.832, 29.039)], fillet=[(1.88, 17.10), (2.10, 17.90), (2.42, 18.30), (2.50, 18.43)],
    tip=dict(kind="round", le=[(18.737, 27.214), (18.83, 27.36), (18.92, 27.59), (18.96, 27.90), (18.98, 28.20)], te=[(18.737, 29.02), (18.98, 29.14)], z=[(18.737, 0), (19.02, .02)]),
    zm=[(1.88, -1.14), (4.0, -.885), (5.0, -.77), (9.0, -.415), (14.0, .02), (18.5, .405)], tc=[(0, .150), (1.88, .145), (7.6, .118), (13, .108), (19, .100)],
    flaps=[(1.94, 7.56), (7.61, 14.27)], flap_kind=[2, 2], flap_x=[(1.870, 25.622), (7.581, 25.545), (14.296, 27.465)], flap_aft=[(1.87, 25.882), (7.59, 25.882), (14.018, 27.590)], tab_c=.30,
    ail=[(14.344, 18.620)], ail_kind=["outboard"], ail_x=[(14.344, 27.265), (18.620, 28.581)], ail_tab=[],
    spoilers=[(3.77, 5.68), (5.68, 7.58), (7.60, 9.45), (9.45, 11.05), (11.05, 12.65), (12.65, 14.17)], spoiler_kind=["ground", "flight", "flight", "flight", "flight", "flight"], spoiler_x=[(3.77, 24.90), (7.587, 24.938), (14.170, 26.821)],
    slats=[(2.50, 6.10), (6.80, 9.72), (9.72, 12.78), (12.78, 15.73), (15.73, 18.70)], slat_kind=["slat"] * 5, slat_x=[(2.132, 18.804), (5.912, 20.842), (6.805, 21.345), (18.522, 27.591)],
    pylon=[6.48], tracks=[(3.72, 26.24), (5.90, 27.30), (9.18, 27.66), (12.50, 28.57)], front_spar=[(1.903, 18.869), (18.784, 27.875)], rear_spar=[(2.084, 22.432), (7.682, 24.791), (18.786, 28.208)])
W767 = dict(of="b767-300er", s=283.3, mac=6.03, lemac=23.92, b=47.57, root=2.515,
    le=[(3.061, 19.530), (23.411, 33.336)], te=[(2.515, 29.297), (7.312, 29.827), (8.968, 30.214), (17.953, 33.426), (23.449, 35.694)], fillet=[(2.515, 18.70), (2.65, 19.10), (3.061, 19.53)],
    tip=dict(kind="round", le=[(23.411, 33.336), (23.51, 33.48), (23.65, 33.80), (23.74, 34.23), (23.81, 34.50)], te=[(23.411, 35.68), (23.60, 35.76), (23.81, 35.80)], z=[(23.411, 0), (23.81, .03)]),
    zm=[(2.515, -1.30), (6.0, -.94), (10.0, -.384), (14.0, .015), (19.0, .51), (23.4, .96)], tc=[(0, .155), (2.515, .151), (8.0, .120), (15, .108), (23.7, .103)],
    flaps=[(2.55, 7.42), (9.55, 18.10)], flap_kind=[2, 1], flap_x=[(2.474, 28.661), (7.376, 28.979), (9.314, 29.471), (18.092, 33.090)], flap_aft=[(2.474, 28.955), (7.346, 29.386), (9.314, 29.90), (18.092, 33.45)], tab_c=.30,
    ail=[(7.486, 9.469), (18.235, 23.35)], ail_kind=["inboard", "outboard"], ail_x=[(7.486, 28.141), (9.469, 29.072), (18.235, 32.847), (23.449, 35.293)], ail_tab=[],
    spoilers=[(3.92, 5.66), (5.66, 7.45), (10.14, 11.55), (11.55, 13.00), (13.00, 14.40), (14.40, 15.81)], spoiler_kind=["ground", "flight", "flight", "flight", "flight", "flight"], spoiler_x=[(3.919, 27.800), (7.448, 28.029), (10.144, 29.017), (15.810, 31.353)],
    slats=[(3.10, 7.23), (8.15, 11.12), (11.12, 14.28), (14.28, 17.45), (17.45, 20.60), (20.60, 23.38)], slat_kind=["slat"] * 6, slat_x=[(2.751, 19.932), (6.944, 22.776), (7.821, 23.494), (23.282, 33.984)],
    pylon=[7.92], tracks=[(6.22, 30.05), (11.55, 31.45), (15.75, 32.85)], front_spar=[(6.975, 23.103), (23.622, 34.311)], rear_spar=[(2.474, 24.950), (23.622, 34.870)])
W777 = dict(of="b777-300er", s=436.8, mac=7.07, lemac=32.81, b=64.80, root=3.099,
    le=[(3.687, 27.315), (29.934, 45.265)], te=[(3.110, 40.071), (8.645, 40.071), (10.792, 40.396), (22.811, 44.465), (29.930, 47.405)], fillet=[(3.099, 26.35), (3.35, 26.95), (3.687, 27.315)],
    tip=dict(kind="raked", le=[(29.934, 45.265), (31.279, 46.206), (31.609, 46.825), (32.40, 48.45)], te=[(29.934, 47.405), (32.40, 49.10)], z=[(29.934, 0), (32.40, .28)]),
    zm=[(3.10, -1.63), (6.0, -1.13), (12.5, -.215), (18.0, .446), (24.0, 1.09), (29.93, 1.71)], tc=[(0, .140), (3.1, .138), (9.6, .115), (20, .102), (30, .095)],
    flaps=[(3.15, 8.60), (11.05, 22.80)], flap_kind=[2, 1], flap_x=[(3.11, 38.945), (8.645, 38.945), (11.015, 39.172), (22.811, 44.082)], flap_aft=[(3.11, 39.368), (8.645, 39.368), (11.015, 39.75), (22.811, 44.20)], tab_c=.28,
    ail=[(8.645, 11.0), (23.448, 29.486)], ail_kind=["flaperon", "outboard"], ail_x=[(8.645, 39.001), (11.0, 39.107), (23.448, 43.986), (29.486, 46.796)], ail_tab=[],
    spoilers=[(4.60, 6.62), (6.62, 8.64), (12.01, 13.85), (13.85, 15.65), (15.65, 17.48), (17.48, 19.30), (19.30, 21.11)], spoiler_kind=["flight"] * 7, spoiler_x=[(4.603, 37.878), (8.645, 37.878), (12.011, 38.803), (21.113, 42.592)],
    slats=[(3.69, 8.20), (8.20, 9.10), (10.10, 13.87), (13.87, 17.20), (17.20, 20.45), (20.45, 23.72), (23.72, 26.75), (26.75, 29.93)], slat_kind=["slat", "krueger"] + ["slat"] * 6, slat_x=[(3.397, 28.100), (8.158, 31.081), (10.108, 32.443), (30.654, 46.495)],
    pylon=[9.61], tracks=[(4.2, 40.9), (8.5, 41.2), (13.97, 42.4), (19.45, 44.1)])
W787 = dict(of="b787-9", s=360.5, mac=6.27, lemac=27.79, b=60.12, root=2.877,
    le=[(3.596, 22.386), (26.683, 38.371)], te=[(3.198, 33.719), (9.621, 34.065), (10.335, 34.178), (11.528, 34.447), (12.176, 34.631), (14.68, 35.56), (26.683, 40.80)], fillet=[(2.88, 21.25), (3.10, 21.90), (3.596, 22.386)],
    tip=dict(kind="raked", le=[(26.683, 38.371), (27.031, 38.644), (27.677, 39.247), (28.357, 40.021), (29.052, 40.972), (29.656, 41.984), (29.921, 42.511), (30.04, 43.15)], te=[(26.683, 40.80), (27.158, 41.004), (28.059, 41.497), (28.538, 41.827), (29.072, 42.280), (29.728, 42.971), (30.04, 43.39)],
             z=[(26.683, 0), (27.0, .05), (29.0, .36), (29.9, .63), (30.06, .70)]),
    zm=[(2.88, -1.42), (6.0, -.84), (12.5, .06), (18.0, .81), (24.0, 1.566), (26.68, 1.905)], tc=[(0, .145), (2.88, .142), (9.9, .115), (18, .100), (30, .090)],
    flaps=[(3.25, 10.28), (12.34, 21.12)], flap_kind=[1, 1], flap_x=[(3.225, 32.665), (10.288, 32.951), (12.344, 33.291), (21.128, 37.501)], flap_aft=None, tab_c=0,
    ail=[(10.45, 12.30), (21.453, 24.995)], ail_kind=["flaperon", "outboard"], ail_x=[(10.45, 32.96), (12.30, 33.28), (21.453, 37.515), (24.995, 39.457)], ail_tab=[],
    spoilers=[(5.00, 7.60), (7.60, 10.25), (12.35, 14.10), (14.10, 15.85), (15.85, 17.60), (17.60, 19.35), (19.35, 21.10)], spoiler_kind=["flight"] * 7, spoiler_x=[(5.0, 31.55), (10.25, 31.85), (12.35, 32.25), (21.10, 36.70)],
    slats=[(3.62, 8.70), (8.70, 10.20), (10.20, 13.57), (13.57, 16.70), (16.70, 19.86), (19.86, 22.90), (22.90, 26.68)], slat_kind=["slat", "krueger"] + ["slat"] * 5, slat_x=[(3.147, 22.986), (8.399, 26.309), (10.111, 27.377), (19.556, 34.006), (22.601, 36.135), (26.803, 38.896)],
    pylon=[9.91], tracks=[(8.8, 35.9), (14.68, 37.1), (19.02, 38.9)])

# ------------------------------------------------------------------------------------------------ tailplanes (y, x), z = middle height;  fins (z, x), z in this frame
H737 = dict(of="b737-800", b=14.35, on="body", le=[(1.007, 34.506), (6.238, 38.113)], te=[(.189, 37.671), (7.095, 39.459)], tip=[(6.238, 38.113), (6.90, 38.572), (7.06, 38.685), (7.12, 38.76), (7.15, 38.90), (7.175, 39.47)], elev=[(.484, 36.848), (5.918, 38.839)], tab=(.44, 2.94, .62), z=[(1.0, 1.18), (2.2, 1.344), (4.0, 1.58), (7.1, 1.98)], root=.75, tc=.105)
H727 = dict(of="b727-200", b=10.90, on="fin", le=[(0, 40.36), (5.30, 44.80)], te=[(0, 45.02), (5.40, 46.69)], tip=[(5.30, 44.80), (5.42, 45.10), (5.46, 45.541), (5.46, 46.69)], elev=[(.320, 44.019), (5.398, 46.238)], tab=(.83, 2.55, .60), z=[(0, 5.97), (2.2, 5.85), (4.0, 5.76), (5.4, 5.69)], root=.30, tc=.095)
H747 = dict(of="b747-400", b=22.17, on="body", le=[(2.039, 58.949), (10.792, 66.995)], te=[(.578, 67.052), (11.087, 69.851)], tip=[(10.792, 66.995), (11.02, 67.30), (11.087, 67.668), (11.087, 69.851)], elev=[(1.055, 64.379), (9.310, 68.697)], split=4.073, z=[(2.0, 1.75), (3.6, 1.95), (6.0, 2.26), (10.9, 2.90)], root=1.6, tc=.095)
H757 = dict(of="b757-200", b=15.21, on="body", le=[(1.742, 41.600), (7.310, 45.445)], te=[(.830, 45.601), (7.522, 47.320)], tip=[(7.31, 45.445), (7.48, 45.60), (7.59, 45.95), (7.60, 47.34)], elev=[(1.038, 44.332), (7.511, 46.742)], z=[(1.7, .44), (2.2, .50), (4.0, .75), (7.5, 1.20)], root=1.2, tc=.10)
H767 = dict(of="b767-300er", b=18.62, on="body", le=[(2.341, 47.820), (9.119, 53.125)], te=[(.796, 52.809), (9.314, 54.934)], tip=[(9.119, 53.125), (9.28, 53.33), (9.314, 53.526), (9.314, 54.934)], elev=[(1.174, 51.104), (7.921, 53.867)], split=2.856, z=[(2.3, .79), (3.0, .875), (6.0, 1.29), (9.3, 1.71)], root=1.5, tc=.10)
H777 = dict(of="b777-300er", b=21.53, on="body", le=[(2.468, 64.773), (10.669, 71.405)], te=[(.793, 70.118), (10.396, 73.760)], tip=[(10.669, 71.405), (10.72, 71.542), (10.762, 72.629), (10.762, 73.87)], elev=[(1.290, 68.373), (10.416, 72.999)], z=[(2.4, .96), (3.6, 1.13), (6.0, 1.466), (10.7, 2.07)], root=1.6, tc=.10)
H787 = dict(of="b787-9", b=19.81, on="body", le=[(2.082, 54.521), (9.422, 60.796)], te=[(.848, 59.392), (1.896, 59.748), (8.465, 62.158), (9.906, 62.804)], tip=[(9.422, 60.796), (9.70, 61.25), (9.792, 61.618), (9.877, 62.298), (9.906, 62.804)], elev=[(1.222, 57.622), (9.537, 61.988)], z=[(2.0, .71), (3.6, .94), (6.0, 1.275), (9.9, 1.77)], root=1.3, tc=.095)
V737 = dict(of="b737-800", le=[(2.90, 32.95), (3.828, 33.165), (8.839, 37.414), (8.99, 37.62)], te=[(1.775, 37.278), (8.993, 39.133)], hinge=[(1.828, 35.836), (8.419, 38.504)], fillet=[(2.0, 28.662), (2.40, 30.07), (2.85, 31.644), (3.20, 32.40), (3.828, 33.165)], top=9.015, tc=.11, tab=None, split=None)
V727 = dict(of="b727-200", le=[(2.70, 34.0), (3.73, 35.97), (5.18, 38.26), (6.10, 39.63), (6.45, 39.86)], te=[(.76, 40.05), (5.155, 44.33), (6.45, 45.59)], hinge=[(1.78, 39.0), (5.085, 42.72)], fillet=[(2.0, 31.2), (2.17, 32.5), (2.47, 33.58), (2.85, 34.53), (3.73, 35.97)], top=6.55, tc=.115, tab=(1.35, 4.93, .62), split=3.04)
V747 = dict(of="b747-400", le=[(5.657, 57.296), (13.533, 66.63)], te=[(3.721, 66.634), (13.543, 70.663)], hinge=[(4.294, 63.504), (12.603, 68.756)], fillet=[(3.49, 53.065), (3.60, 54.40), (4.10, 55.60), (4.80, 56.35), (5.657, 57.296)], top=13.543, tc=.115, tab=None, split=6.56)
V757 = dict(of="b757-200", le=[(2.769, 38.623), (9.092, 44.880)], te=[(1.370, 44.323), (9.092, 47.316)], hinge=[(1.581, 41.911), (9.098, 46.541)], fillet=[(2.0, 36.093), (2.12, 37.0), (2.40, 38.0), (2.769, 38.623)], top=9.092, tc=.11, tab=None, split=None)
V767 = dict(of="b767-300er", le=[(2.645, 44.053), (3.951, 45.345), (10.870, 52.192)], te=[(1.662, 51.219), (11.247, 54.935)], hinge=[(2.049, 48.760), (11.247, 54.153)], fillet=[(2.60, 43.783), (2.70, 44.15), (3.951, 45.345)], top=11.247, tc=.11, tab=None, split=None)
V777 = dict(of="b777-300er", le=[(3.544, 61.68), (12.414, 70.47)], te=[(2.254, 69.08), (12.414, 72.99)], hinge=[(2.854, 66.50), (12.214, 72.01)], fillet=[(3.02, 60.143), (3.17, 60.93), (3.544, 61.68)], top=12.45, tc=.105, tab=(2.45, 5.42, .46), split=None)
V787 = dict(of="b787-9", le=[(4.313, 52.381), (11.004, 59.109), (11.36, 59.96)], te=[(1.842, 58.132), (10.186, 61.370), (11.566, 61.991)], hinge=[(2.430, 55.780), (11.468, 61.067)], fillet=[(2.89, 49.10), (3.06, 50.31), (3.30, 50.96), (3.76, 51.70), (4.313, 52.381)], top=11.51, tc=.10, tab=None, split=None)

# ------------------------------------------------------------------------------------------------ engines: as ../airbus/shape.py (y, z of the axis, x of the inlet lip, fan nozzle, core nozzle, largest nacelle radius) and more: w, h = nacelle width and height, plug = end of the plug, blades, fan = fan diameter
PODS = {"jt8d": dict(y=[2.83], z=[.42], lip=[30.75], fan=36.23, end=36.23, r=.80, w=1.56, h=1.62, plug=36.0, blades=30, fan_d=1.03, core_d=None, mixed=True, mount="side"),
        "cfm56-7b": dict(y=[4.83], z=[-1.76], lip=[13.36], fan=17.18, end=18.05, r=1.22, w=2.44, h=2.05, plug=18.28, blades=24, fan_d=1.549, core_d=.70, mixed=False),
        "cf6-80c2b1f": dict(y=[11.94, 21.18], z=[-3.10, -2.19], lip=[23.01, 32.16], fan=27.24, end=29.30, r=1.365, w=2.73, h=2.75, plug=30.4, blades=38, fan_d=2.362, core_d=1.06, mixed=False),
        "rb211-535e4": dict(y=[6.48], z=[-2.15], lip=[16.84], fan=22.40, end=22.40, r=1.23, w=2.46, h=2.62, plug=22.0, blades=22, fan_d=1.882, core_d=None, mixed=True),
        "cf6-80c2b6f": dict(y=[7.92], z=[-2.26], lip=[18.54], fan=22.13, end=24.86, r=1.39, w=2.79, h=2.80, plug=25.9, blades=38, fan_d=2.362, core_d=1.06, mixed=False),
        "ge90-115b": dict(y=[9.61], z=[-2.72], lip=[25.33], fan=30.79, end=32.35, r=2.05, w=3.96, h=4.21, plug=33.80, blades=22, fan_d=3.256, core_d=1.42, mixed=False),
        "genx-1b": dict(y=[9.91], z=[-2.25], lip=[20.79], fan=26.55, end=27.10, r=1.90, w=3.76, h=3.90, plug=28.68, blades=18, fan_d=2.822, core_d=1.22, mixed=False)}

# ------------------------------------------------------------------------------------------------ landing gear: middle of the bogie x, y; axles; distance of the twin wheels; tyre diameter and width (airport manuals)
G = dict(b727=dict(nose=dict(x=4.59, y=0, axles=[4.59], twin=.61, d=.813, w=.292), main=dict(x=23.87, y=2.86, axles=[23.87], twin=.86, d=1.245, w=.432)),
         b737=dict(nose=dict(x=4.09, y=0, axles=[4.09], twin=.40, d=.686, w=.197), main=dict(x=19.69, y=2.86, axles=[19.69], twin=.864, d=1.130, w=.419)),
         b747=dict(nose=dict(x=7.75, y=0, axles=[7.75], twin=.914, d=1.245, w=.432), main=dict(x=31.82, y=5.50, axles=[31.085, 32.555], twin=1.118, d=1.245, w=.483), body=dict(x=34.89, y=1.92, axles=[34.155, 35.625], twin=1.118, d=1.245, w=.483)),
         b757=dict(nose=dict(x=5.89, y=0, axles=[5.89], twin=.61, d=.787, w=.330), main=dict(x=24.18, y=3.66, axles=[23.61, 24.75], twin=.864, d=1.016, w=.368)),
         b767=dict(nose=dict(x=4.55, y=0, axles=[4.55], twin=.635, d=.940, w=.356), main=dict(x=27.31, y=4.65, axles=[26.60, 28.02], twin=1.143, d=1.168, w=.457)),
         b777=dict(nose=dict(x=5.89, y=0, axles=[5.89], twin=.782, d=1.092, w=.445), main=dict(x=37.11, y=5.485, axles=[35.657, 37.11, 38.583], twin=1.397, d=1.321, w=.533)),
         b787=dict(nose=dict(x=5.41, y=0, axles=[5.41], twin=.737, d=1.016, w=.406), main=dict(x=31.24, y=4.90, axles=[30.485, 31.995], twin=1.524, d=1.372, w=.533)))
#   height of the ground in this frame at the nose and the main gear, as the side views are drawn (727, 757, 777, 787: from the wheels that are drawn)
GROUND = {"b727-200": (-3.171, -3.439), "b737-800": (-3.071, -3.281), "b747-400": (-5.752, -5.755), "b757-200": (-3.94, -4.17), "b767-300er": (-4.450, -4.550), "b777-300er": (-5.40, -5.82), "b787-9": (-4.759, -5.097)}

#   body section of the constant part: fz = height of the upper lobe's centre (widest place), share of crown - keel;  low = lower lobe: centre below that (share), breadth (share);  deck = 747 upper deck
SEC = {"b727-200": dict(fz=.532, dz=.0795, kl=.9654), "b737-800": dict(fz=.532, dz=.0795, kl=.9654), "b757-200": dict(fz=.532, dz=.0795, kl=.9654), "b767-300er": dict(fz=.535, dz=.0817, kl=.9753), "b777-300er": dict(fz=.5, dz=0, kl=1.0), "b787-9": dict(fz=.517, dz=.0398, kl=.9875),
       "b747-400": dict(fz=.4850, dz=0, kl=1.0, main=3.495, deck=2.56)}
TYPES = {"b737-800": dict(wing=W737, h=H737, v=V737, pod="cfm56-7b", geo="b737", length=39.47, height=12.55),
         "b777-300er": dict(wing=W777, h=H777, v=V777, pod="ge90-115b", geo="b777", length=73.86, height=18.5),
         "b787-9": dict(wing=W787, h=H787, v=V787, pod="genx-1b", geo="b787", length=62.81, height=17.02),
         "b747-400": dict(wing=W747, h=H747, v=V747, pod="cf6-80c2b1f", geo="b747", length=70.67, height=19.40),
         "b767-300er": dict(wing=W767, h=H767, v=V767, pod="cf6-80c2b6f", geo="b767", length=54.94, height=15.85),
         "b757-200": dict(wing=W757, h=H757, v=V757, pod="rb211-535e4", geo="b757", length=47.32, height=13.56),
         "b727-200": dict(wing=W727, h=H727, v=V727, pod="jt8d", geo="b727", length=46.69, height=10.36, duct=dict(lip=(30.44, 0.0, 3.00, .62), exhaust=(41.50, 0.0, .13, .385)))}
for t in TYPES.values(): t.update(wx=0.0, tx=0.0, gear={k: v["x"] for k, v in G[t["geo"]].items()})
#   published areas: tailplane, fin (m2); reference books, not Boeing papers: for comparison only. The books count differently (with or without the part inside the body)
# Measuring stick of the derivatives, not an aircraft of the simulator: the 747-100 of NASA CR-2144 (span 59.64 m without winglets, reference area 511 m2). Its wing is the one of the -400 without the extended tip
_c = lambda q, y: q[-2][1] + (q[-1][1] - q[-2][1]) / (q[-1][0] - q[-2][0]) * (y - q[-2][0])
W741 = dict(W747, s=511.0, mac=8.324, b=59.64, le=W747["le"][:-1] + [(29.35, _c(W747["le"], 29.35))], te=W747["te"][:-1] + [(29.35, _c(W747["te"], 29.35))],
    tip=dict(kind="round", le=[(29.35, _c(W747["le"], 29.35)), (29.60, _c(W747["le"], 29.60) + .25), (29.82, _c(W747["le"], 29.82) + 1.3)], te=[(29.35, _c(W747["te"], 29.35)), (29.82, _c(W747["te"], 29.82) - .1)], z=[(29.35, 0), (29.82, .01)]))
YARD = {"b747-100": dict(TYPES["b747-400"], wing=W741, like="b747-400")}
PUB = {"b737-800": (32.78, 26.44), "b727-200": (34.93, 33.07), "b747-400": (136.6, 77.1), "b757-200": (50.35, 34.37), "b767-300er": (59.88, 46.14), "b777-300er": (101.26, 53.23), "b787-9": (77.3, 39.7)}

def body(name):
    """crown, keel, half breadth over x as smooth curves through the traced points, and a common table"""
    L = LINES[name]; f = []
    for k in ("crown", "keel", "half"):
        a = np.array(L[k], float); a = a[np.argsort(a[:, 0], kind="stable")]; a = a[np.r_[True, np.diff(a[:, 0]) > 1e-4]]; f.append(PchipInterpolator(a[:, 0], a[:, 1], extrapolate=False)); f[-1].ends = (a[0], a[-1])
    g = [lambda x, p=p: np.where(np.isnan(v := p(np.asarray(x, float))), np.where(np.asarray(x, float) < p.ends[0][0], p.ends[0][1], p.ends[1][1]), v) for p in f]; end = L["end"]
    xs = np.unique(np.round(np.r_[0, .02, .06, .12, .2, .3, .45, .65, .9, np.arange(1.2, 9, .4), np.arange(9, end, 1.5), end], 3)); return g, np.c_[xs, g[0](xs), g[1](xs), g[2](xs)], end

class Shape:
    """edges and sizes of one type in its own frame"""
    def __init__(self, name):
        t = TYPES.get(name) or YARD[name]; w = t["wing"]; self.name, self.t, self.w, self.dx = name, t, w, 0.0; self.S, self.b, self.mac, self.lemac = w["s"], w["b"], w["mac"], w["lemac"]
        self.le, self.te, self.flap_x, self.ail_x, self.spoiler_x, self.slat_x = (Poly(w[k]) for k in ("le", "te", "flap_x", "ail_x", "spoiler_x", "slat_x")); self.flap_aft = Poly(w["flap_aft"]) if w["flap_aft"] else None; self.zm = Poly(w["zm"]); self.tc = lambda y: np.interp(y, *np.array(w["tc"]).T)
        self.root, self.tip = w["root"], w["le"][-1][0]; self.tle, self.tte, self.tz = (Poly(w["tip"][k]) for k in ("le", "te", "z")); self.leading = [(a, b, k) for (a, b), k in zip(w["slats"], w["slat_kind"])]
        h, v = dict(t["h"]), dict(t["v"]); self.h, self.v = h, v; self.hle, self.hte, self.hel = (Poly(h[k]) for k in ("le", "te", "elev")); self.hz = Poly(h["z"]); self.vle, self.vte, self.vhi = (Poly(v[k]) for k in ("le", "te", "hinge")); self.vtop = v["top"]; name = t.get("like", name)
        (self.crown, self.keel, self.half), self.fus, self.fus_end = body(name); self.length, self.height = t["length"], t["height"]; self.R = LINES[name]["width"] / 2; self.sec = SEC[name]
        p = PODS[t["pod"]]; self.pod = p; e = list(zip(p["y"], p["z"], p["lip"])); L_, R_ = [(l, -y, z) for y, z, l in reversed(e)], [(l, y, z) for y, z, l in e]; self.duct = t.get("duct")
        self.engines = L_ + ([(self.duct["lip"][0], 0.0, self.duct["exhaust"][2])] if self.duct else []) + R_; self.nacelle = (p["fan"] - p["lip"][0], p["end"] - p["lip"][0], p["r"]); self.gear, self.gear_geo = t["gear"], G[t["geo"]]
        a, b = GROUND[name]; xn, xm = self.gear["nose"], np.mean([v["x"] for k, v in self.gear_geo.items() if k != "nose"]); self.ground = lambda x: a + (b - a) * (np.asarray(x, float) - xn) / (xm - xn)
    def chord(self, y): return self.te(y) - self.le(y)
    def section(self, x, phi):
        """points (y >= 0, z) of the body section at x for the angles phi (0 crown .. pi keel), measured at the widest place"""
        phi = np.atleast_1d(np.asarray(phi, float)); c, k, h = float(self.crown(x)), float(self.keel(x)), float(self.half(x)); s = self.sec; H = max(c - k, 1e-6); m = s.get("main")
        cm = c if m is None else min(c, k + (m + 3.494) / (2 * self.R) * 2 * h if h > .05 else c); Hm = max(cm - k, 1e-6); zw = k + s["fz"] * Hm; sn, cs = np.sin(phi), np.cos(phi)
        ell = lambda a, b, dz: ray(sn, cs, a, b, dz); r = np.where(cs >= 0, ell(h, max(cm - zw, 1e-6), 0.0), ell(h, max(cm - zw, 1e-6) if s["dz"] else max(zw - k, 1e-6), 0.0))
        if s["dz"]: dz = s["dz"] * Hm; b = max(zw - dz - k, 1e-6); r = np.where(cs < 0, np.maximum(np.where(np.cos(phi) * r > -dz * 2.2, r, 0), ell(h * s["kl"], b, -dz)), r)
        if m is not None and c > cm + .01:                                                                               # 747: the upper deck is a second, smaller circle; the hollow between the two is bridged by a straight line
            a = min(s["deck"], h * .8); f = np.linspace(0, np.pi, 361); P = np.r_[np.c_[(q := ray(np.sin(f), np.cos(f), h, cm - zw, 0.0)) * np.sin(f), q * np.cos(f)], np.c_[a * np.sin(f), c - zw - a + a * np.cos(f)]]; P = P[P[:, 1] > 0]
            r = np.where(cs > 1e-3, hull(P, sn, cs), r)
        return np.c_[r * sn, zw + r * cs]

def ray(sn, cs, a, b, dz):
    """distance from the origin to the ellipse (half axes a, b, centre at height dz) along (sn, cs); 0 where it is not met"""
    A = (sn / a) ** 2 + (cs / b) ** 2; B = -cs * dz / b ** 2; C = (dz / b) ** 2 - 1; D = B * B - A * C; return np.where(D > 0, (-B + np.sqrt(np.maximum(D, 0))) / A, 0.0)
def hull(P, sn, cs):
    from scipy.spatial import ConvexHull
    Q = np.r_[P, P * [-1, 1], [[P[:, 0].max(), -1.0], [-P[:, 0].max(), -1.0]]]; e = ConvexHull(Q).equations; d = np.outer(sn, e[:, 0]) + np.outer(cs, e[:, 1]); return np.where(d > 1e-9, -e[:, 2] / np.where(d > 1e-9, d, 1), np.inf).min(1)

def area(s, n=4000):
    """area, mean chord, its leading edge with the chord held constant through the body; the wing without what lies outside the straight edges"""
    y = np.linspace(s.root, s.tip, n); c = s.chord(y); S = 2 * np.trapezoid(c, y); m = 2 * np.trapezoid(c * c, y); l = 2 * np.trapezoid(c * s.le(y), y); cr, lr = float(s.chord(s.root)), float(s.le(s.root)); r = 2 * s.root * cr; return S + r, (m + r * cr) / (S + r), (l + r * lr) / (S + r)
def trapezoid(s):
    """reference trapezoid: the outer straight edges carried on to the centre line; Boeing takes its mean chord as reference"""
    w = s.w; y = np.linspace(0, s.tip, 4000); a, b = w["le"][-2:], [p for p in w["te"] if p[0] <= s.tip + .2][-2:]; f = lambda q: q[0][1] + (q[1][1] - q[0][1]) / (q[1][0] - q[0][0]) * (y - q[0][0]); c = f(b) - f(a); S = 2 * np.trapezoid(c, y); return S, 2 * np.trapezoid(c * c, y) / S, 2 * np.trapezoid(c * f(a), y) / S
def tip_area(s, n=400):
    """plan area of the tip outside the straight wing, both sides"""
    y = np.linspace(s.tip, max(s.w["tip"]["le"][-1][0], s.tip + .01), n); return 2 * np.trapezoid(np.maximum(np.interp(y, *np.array(s.w["tip"]["te"]).T) - np.interp(y, *np.array(s.w["tip"]["le"]).T), 0), y)
def tail(s):
    """plan area of the tailplane: whole with the edges carried on to the centre line, and outside the body; the same for the fin above the crown line"""
    h, v = s.h, s.v; T = np.array(h["tip"]); y = np.linspace(0, h["b"] / 2, 2000); l = np.where(y > T[0, 0], np.interp(y, T[:, 0], T[:, 1]), s.hle(y)); c = np.maximum(s.hte(y) - l, 0); out = y > (h["root"] if h["on"] == "fin" else float(s.half(float(s.hel(1.5))) * .9))
    z = np.linspace(0, s.vtop, 2000); cv = np.maximum(s.vte(z) - s.vle(z), 0); zr = float(s.crown(float(s.vhi(2.5)))); up = z > zr; return 2 * np.trapezoid(c, y), 2 * np.trapezoid(np.where(out, c, 0), y), np.trapezoid(np.where(up, cv, 0), z), h["b"] ** 2 / (2 * np.trapezoid(c, y))
if __name__ == "__main__":
    print("type         wing: whole / trapezoid (reference)      mean chord: whole / trapezoid (reference)   its leading edge x: whole / trapezoid (reference)   span (published)")
    for n in TYPES:
        s = Shape(n); a = area(s); t = trapezoid(s); ta = tip_area(s); print(f"{n:11s}  {a[0] + ta:6.1f} / {t[0]:6.1f} ({s.S:5.1f})   {a[1]:7.2f} / {t[1]:5.2f} ({s.mac:4.2f})   {a[2]:7.2f} / {t[2]:5.2f} ({s.lemac:5.2f})     {2 * max(p[0] for p in s.w['tip']['le']):.2f} ({s.b})")
    print("\ntype         tailplane: to the centre line / outside the body (books)   aspect   fin above the body (books)   height of the fin over the ground (published)   body")
    for n in TYPES:
        s = Shape(n); q = tail(s); p = PUB[n]; print(f"{n:11s}  {q[0]:6.1f} / {q[1]:5.1f} ({p[0]:5.1f})   {q[3]:4.1f}   {q[2]:5.1f} ({p[1]:4.1f})   {s.vtop - float(s.ground(float(s.vte(s.vtop)))):6.2f} ({s.height})   {2 * s.R:.2f} x {float(s.crown(s.fus_end * .45)) - float(s.keel(s.fus_end * .45)):.2f}, end {s.fus_end:.1f}, engines {[tuple(round(float(v), 2) for v in e) for e in s.engines]}")
