#!/usr/bin/env python3
"""checklists.json of the Boeing types:   gen_checklists.py [type ...]
Own wording, shortened, after the order that Boeing crews use (BEFORE START, BEFORE TAXI, BEFORE TAKEOFF, AFTER TAKEOFF, DESCENT, APPROACH, LANDING, SHUTDOWN, SECURE).  Item: text, action, then any number of [property, min, max]:
with them the line follows the aircraft, without them the crew ticks it.  Flap detents come from the flight model."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.abspath(os.path.join(HERE, "../..")); T = "b727-200 b737-800 b747-400 b757-200 b767-300er b777-300er b787-9".split()
def make(t):
    F = json.load(open(os.path.join(AC, t, "fdm/fdm.json"))); n = len(F["engines"]); S = F["speeds"]["boeing"]; nm = F["surfaces"]["lever_name"]; to, ld = S["takeoff"], S["landing"]; classic = t in ("b727-200", "b737-800"); two = F["boeing"].get("crew", 2) == 2
    all_ = lambda pat, lo, hi: [[pat % e, lo, hi] for e in range(1, n + 1)]; body = "body" in F["gear"]; legs = ["nose", "left", "right"]
    normal = [
        ("BEFORE START", [["FLIGHT DECK DOOR", "CLOSED"], ["FUEL", "CHECKED, PUMPS ON"], ["PASSENGER SIGNS", "ON", ["controls/seat-belts", .4, 2]], ["WINDOWS", "LOCKED"], ["MCP", "V2, HEADING, ALTITUDE SET"], ["TAKEOFF SPEEDS", "SET", ["perf/v2", 80, 220]], ["TRIM", "SET"], ["BEACON", "ON", ["controls/light-beacon", .5, 2]]]),
        ("BEFORE TAXI", [["GENERATORS", "ON"], ["PROBE HEAT", "ON"] if classic else ["ANTI-ICE", "AS REQUIRED"], ["ISOLATION VALVE", "AUTO"] if t == "b737-800" else ["RECALL", "CHECKED"], ["AUTOBRAKE", "RTO", ["controls/autobrake-arm", .5, 2]] if t != "b727-200" else ["ANTI-SKID", "ON"], ["FLIGHT CONTROLS", "CHECKED"], ["GROUND EQUIPMENT", "CLEAR"]]),
        ("BEFORE TAKEOFF", [["FLAPS", "TAKEOFF", ["controls/flaps", min(to) - .1, max(to) + .1]], ["STABILIZER TRIM", "IN GREEN BAND"], ["SPEED BRAKE", "DOWN", ["controls/speedbrake", -.1, .05]]]),
        ("AFTER TAKEOFF", [["LANDING GEAR", "UP AND OFF" if classic else "UP", ["gear/left/pos", 0, .01]], ["FLAPS", "UP, NO LIGHTS", ["controls/flaps", 0, .1]], ["ENGINE BLEEDS / PACKS", "ON", ["sys/packs-running", 1.4, 4]]]),
        ("DESCENT", [["PRESSURIZATION", "LANDING ALTITUDE SET"], ["RECALL", "CHECKED"], ["AUTOBRAKE", "AS REQUIRED"], ["LANDING DATA", "VREF AND MINIMUMS SET"], ["APPROACH BRIEFING", "COMPLETED"]]),
        ("APPROACH", [["ALTIMETERS", "SET"], ["PASSENGER SIGNS", "ON", ["controls/seat-belts", .4, 2]]]),
        ("LANDING", [["ENGINE START SWITCHES", "CONTINUOUS"]] * classic + [["SPEED BRAKE", "ARMED", ["controls/spoilers-armed", .5, 2]] if t != "b727-200" else ["ANTI-SKID", "CHECKED"], ["LANDING GEAR", "DOWN", *[[f"gear/{g}/pos", .99, 2] for g in legs]], ["FLAPS", " OR ".join(nm[i] for i in ld), ["controls/flaps", min(ld) - .1, max(ld) + .1]]]),
        ("SHUTDOWN", [["FUEL PUMPS", "OFF"], ["PROBE HEAT", "OFF"] if classic else ["HYDRAULIC PANEL", "SET"], ["FLAPS", "UP", ["controls/flaps", 0, .1]], ["PARKING BRAKE", "SET", ["controls/parking-brake", .5, 2]], ["FUEL CONTROL / START LEVERS", "CUTOFF", *all_("controls/engine-master-%d", 0, .1)], ["WEATHER RADAR", "OFF"]]),
        ("SECURE", [["IRS / ADIRU", "OFF", *[[f"controls/ir-{i}", 0, .1] for i in ((1, 2) if t in ("b737-800", "b727-200") else (1, 2, 3))]], ["EMERGENCY LIGHTS", "OFF"], ["WINDOW HEAT", "OFF"], ["PACKS", "OFF"], ["APU", "OFF", ["controls/apu-master", 0, .1]], ["BATTERY", "OFF", ["controls/ovhd/bat-1-off", .5, 2]]])]
    abnormal = [
        ("ENGINE FIRE", [["AUTOTHROTTLE", "DISCONNECT", ["ap/athr", 0, .1]], ["THRUST LEVER, AFFECTED ENGINE", "CLOSE"], ["FUEL CONTROL, AFFECTED ENGINE", "CUTOFF"], ["FIRE SWITCH", "PULL"], ["IF THE FIRE WARNING STAYS ON:", ""], ["FIRE SWITCH", "ROTATE TO FIRST BOTTLE"], ["AFTER 30 SECONDS, STILL ON", "ROTATE TO THE OTHER BOTTLE"], ["LAND", "AT THE NEAREST SUITABLE AIRPORT"]]),
        ("ENGINE FAILURE OR SHUTDOWN", [["AUTOTHROTTLE", "DISCONNECT"], ["THRUST LEVER, AFFECTED ENGINE", "CLOSE"], ["FUEL CONTROL, AFFECTED ENGINE", "CUTOFF"], ["APU", "START"], ["FUEL BALANCE", "WATCH"], ["LANDING FLAPS", {"b737-800": "15", "b747-400": "25"}.get(t, "20")]]),
        ("STALL OR STICK SHAKER", [["AUTOPILOT, AUTOTHROTTLE", "OFF"], ["CONTROL COLUMN", "FORWARD UNTIL THE SHAKER STOPS", ["warn/shaker", 0, .1]], ["WINGS", "LEVEL"], ["THRUST", "ADVANCE AS NEEDED"], ["SPEED BRAKE", "DOWN", ["controls/speedbrake", -.1, .05]], ["RETURN GENTLY", "TO THE FLIGHT PATH"]]),
        ("CABIN ALTITUDE WARNING OR RAPID DEPRESSURIZATION", [["OXYGEN MASKS", "ON"], ["CREW COMMUNICATION", "ESTABLISH"], ["PASSENGER OXYGEN", "ON"], ["DESCENT", "TO 10,000 FT OR SAFE ALTITUDE"], ["THRUST LEVERS", "CLOSE"], ["SPEED BRAKE", "FLIGHT DETENT"], ["SPEED", "VMO/MMO, LESS WITH DAMAGE"]]),
        ("WINDSHEAR ESCAPE", [["AUTOPILOT, AUTOTHROTTLE", "OFF"], ["THRUST", "MAXIMUM"], ["PITCH", "15 DEGREES, BELOW THE SHAKER"], ["GEAR AND FLAPS", "DO NOT CHANGE"]]),
        ("RUNAWAY STABILIZER", [["CONTROL COLUMN", "HOLD FIRMLY"], ["AUTOPILOT, AUTOTHROTTLE", "OFF"], ["STAB TRIM CUTOUT SWITCHES", "CUTOUT"], ["TRIM", "BY HAND WHEEL" if classic else "ALTERNATE TRIM"]]),
        ("EVACUATION", [["PARKING BRAKE", "SET", ["controls/parking-brake", .5, 2]], ["OUTFLOW VALVE", "OPEN"], ["FUEL CONTROLS / START LEVERS", "CUTOFF", *all_("controls/engine-master-%d", 0, .1)], ["CABIN CREW", "EVACUATE"], ["FIRE SWITCHES", "PULL AND ROTATE", *all_("controls/ovhd/fire-eng-%d", .5, 2)]])]
    if not two: abnormal[1][1][3] = ["ESSENTIAL POWER", "TO A RUNNING GENERATOR"]
    j = {"//": "Own wording, shortened; not for real use. Made by aircraft/common/boeing/gen_checklists.py", "normal": [dict(name=a, items=b) for a, b in normal], "abnormal": [dict(name=a, items=b) for a, b in abnormal]}
    open(os.path.join(AC, t, "checklists.json"), "w").write(json.dumps(j, indent=1)); print(t, n, "engines", len(normal), "+", len(abnormal), "lists")
if __name__ == "__main__": [make(t) for t in sys.argv[1:] or T if os.path.exists(os.path.join(AC, t, "fdm/fdm.json"))]
