#pragma once
// How many engines the aircraft has and what they do, for code that must work on twins and on four-engined aircraft
#include "PropertyBus.h"
#include <string>
inline int engineCount(const PropertyBus& b) { const int n = (int)b.get("cfg/engines"); return n > 0 ? n : 2; }
inline double eng(const PropertyBus& b, int e, const char* k) { return b.get("eng/" + std::to_string(e) + "/" + k); }          // e = 1 ..
inline int enginesOn(const PropertyBus& b, const char* k = "running", double over = .5) { int n = 0; for (int e = 1; e <= engineCount(b); e++) n += eng(b, e, k) > over; return n; }
inline void setEngines(PropertyBus& b, const char* pre, double v, const char* post = "") { for (int e = 1; e <= engineCount(b); e++) b.set(std::string(pre) + std::to_string(e) + post, v); }      // the same switch of every engine
inline void setLevers(PropertyBus& b, double v) { setEngines(b, "controls/tla-", v); }
inline void setMasters(PropertyBus& b, double v) { setEngines(b, "controls/engine-master-", v); }
inline void setEngAntiIce(PropertyBus& b, double v) { static const char* const n[4] = {"controls/anti-ice-eng", "controls/anti-ice-eng2", "controls/anti-ice-eng3", "controls/anti-ice-eng4"}; for (int e = 0; e < engineCount(b); e++) b.set(n[e], v); }
inline bool allEngines(const PropertyBus& b) { return enginesOn(b) == engineCount(b); }
