"""Modules of the A350 and of the Airbus family generator, run with the numbers of this Boeing type: they import ty, fuselage and wing by name and so find the ones of this folder."""
import importlib.util, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); AIRBUS = os.path.normpath(HERE + "/../../airbus/model"); A350 = os.path.normpath(HERE + "/../../../a350-900/model/src")
for p in (AIRBUS, A350):
    if p not in sys.path: sys.path.append(p)
def load(folder, name):
    k = os.path.basename(os.path.dirname(folder)) + "_" + name
    if k in sys.modules: return sys.modules[k]
    s = importlib.util.spec_from_file_location(k, f"{folder}/{name}.py"); m = importlib.util.module_from_spec(s); sys.modules[k] = m
    try: s.loader.exec_module(m)
    except Exception: del sys.modules[k]; raise
    return m
airbus = lambda name: load(AIRBUS, name)
a350 = lambda name: load(A350, name)
