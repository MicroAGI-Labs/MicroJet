#pragma once
// An aircraft is a folder aircraft/<id>/ with an aircraft.json. A variant (other livery, engine rating, weights, cockpit options ...) only needs
//   { "base": "a350-900", "name": "...", "livery": "shift", "fdm_overrides": { ... }, anything else to change }
// Everything not given comes from the base package (RFC 7386 merge patch); files are looked up in the variant folder first, then in the base folder.
#include <filesystem>
#include <fstream>
#include <string>
#include <vector>
#include "../../third_party/single/json.hpp"
struct AircraftPackage {
    using json = nlohmann::json;
    std::string id, error; std::vector<std::string> dirs; json cfg = json::object();     // dirs: most specific first
    bool ok() const { return error.empty() && !dirs.empty(); }
    static AircraftPackage load(const std::string& root, const std::string& id, int depth = 0) {
        AircraftPackage p; p.id = id;
        if (id.empty() || id.find('/') != std::string::npos || id.find("..") != std::string::npos) { p.error = "bad aircraft id '" + id + "'"; return p; }
        if (depth > 4) { p.error = "aircraft packages form a loop at '" + id + "'"; return p; }
        std::string d = root + "/aircraft/" + id; std::ifstream f(d + "/aircraft.json"); if (!f) { p.error = d + "/aircraft.json is missing"; return p; }
        json j = json::parse(f, nullptr, false, true); if (!j.is_object()) { p.error = d + "/aircraft.json is not valid JSON"; return p; }
        if (j.contains("base") && j["base"].is_string()) { AircraftPackage b = load(root, j["base"], depth + 1); if (!b.ok()) return b; p.cfg = std::move(b.cfg); p.dirs = std::move(b.dirs); j.erase("base"); }
        p.cfg.merge_patch(j); p.cfg["id"] = id; p.dirs.insert(p.dirs.begin(), d); return p;
    }
    // folder that holds a file or sub-folder of the package (most specific first); the base folder when nobody has it
    std::string find(const std::string& rel) const { std::error_code e; for (auto& d : dirs) if (std::filesystem::exists(d + "/" + rel, e) || std::filesystem::exists(d + "/" + rel + ".lz", e)) return d; return dirs.back(); }
};
