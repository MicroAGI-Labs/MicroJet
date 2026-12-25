#pragma once
// Tiny data-flow expressions used by sounds.json: property (or sum/product/max of nodes) -> optional maths -> piecewise linear table (linear or dB).
#include <unordered_map>
#include "../../third_party/single/json.hpp"
#include "../core/PropertyBus.h"
#include "Dsp.h"
namespace snd {
using json = nlohmann::json;
struct Ctx { PropertyBus& bus; PropertyBus& aux; double dt; };          // aux: derived variables, names start with '@'
class Node {
public:
    Node() = default;
    Node(double c) : val_(c) {}
    Node(const json& j, PropertyBus& bus, PropertyBus& aux) { parse(j, bus, aux); }
    double eval(const Ctx& c) {
        double v = val_;
        switch (op_) {
            case Const: break;
            case Prop: v = aux_ ? c.aux.get(id_) : c.bus.get(id_); break;
            case Rate: { double x = aux_ ? c.aux.get(id_) : c.bus.get(id_); if (!init_) { last_ = x; init_ = true; } double r = c.dt > 1e-6 ? std::fabs(x - last_) / c.dt : 0; last_ = x; st_ += (r - st_) * (1 - std::exp(-c.dt / 0.10)); v = st_; break; }
            case Of: v = kid_[0].eval(c); break;
            case Mul: v = 1; for (auto& k : kid_) v *= k.eval(c); break;
            case Add: v = 0; for (auto& k : kid_) v += k.eval(c); break;
            case Max: v = -1e30; for (auto& k : kid_) v = std::max(v, k.eval(c)); break;
            case Min: v = 1e30; for (auto& k : kid_) v = std::min(v, k.eval(c)); break;
        }
        if (!std::isfinite(v)) v = 0;
        if (abs_) v = std::fabs(v);
        v = v * factor_ + offset_;
        if (pow_ != 1) v = std::pow(std::max(0.0, v), pow_);
        if (gt_) v = v > thr_ ? 1 : 0;
        if (!tab_.empty()) v = look(v);
        if (db_) v = dbToLin((float)v);
        if (up_ > 0 || dn_ > 0) { if (!lagInit_) { lag_ = v; lagInit_ = true; } double t = v > lag_ ? up_ : dn_; lag_ += (v - lag_) * (t > 0 ? 1 - std::exp(-c.dt / t) : 1); v = lag_; }
        return v;
    }
    bool constant() const { return op_ == Const; }
private:
    enum Op { Const, Prop, Rate, Of, Mul, Add, Max, Min } op_ = Const;
    double val_ = 0, factor_ = 1, offset_ = 0, pow_ = 1, thr_ = 0, last_ = 0, st_ = 0, up_ = 0, dn_ = 0, lag_ = 0; int id_ = -1; bool aux_ = false, abs_ = false, gt_ = false, db_ = false, init_ = false, lagInit_ = false;
    std::vector<std::pair<double, double>> tab_; std::vector<Node> kid_;
    double look(double x) const {
        if (x <= tab_.front().first) return tab_.front().second; if (x >= tab_.back().first) return tab_.back().second;
        for (size_t i = 1; i < tab_.size(); i++) if (x < tab_[i].first) { auto &a = tab_[i - 1], &b = tab_[i]; return a.second + (b.second - a.second) * (x - a.first) / std::max(1e-12, b.first - a.first); }
        return tab_.back().second;
    }
    void setProp(const std::string& n, PropertyBus& bus, PropertyBus& aux) { aux_ = !n.empty() && n[0] == '@'; id_ = aux_ ? aux.id(n) : bus.id(n); }
    void parse(const json& j, PropertyBus& bus, PropertyBus& aux) {
        if (j.is_number()) { val_ = j.get<double>(); return; }
        if (j.is_string()) { op_ = Prop; setProp(j.get<std::string>(), bus, aux); return; }
        if (!j.is_object()) throw std::runtime_error("bad expression " + j.dump());
        auto kids = [&](const char* k, Op o) { op_ = o; for (auto& e : j[k]) kid_.emplace_back(e, bus, aux); };
        if (j.contains("prop")) { op_ = Prop; setProp(j["prop"], bus, aux); }
        else if (j.contains("rate")) { op_ = Rate; setProp(j["rate"], bus, aux); }
        else if (j.contains("of")) { op_ = Of; kid_.emplace_back(j["of"], bus, aux); }
        else if (j.contains("mul")) kids("mul", Mul); else if (j.contains("add")) kids("add", Add); else if (j.contains("max")) kids("max", Max); else if (j.contains("min")) kids("min", Min);
        else if (j.contains("db") && j["db"].is_number()) { val_ = dbToLin(j["db"].get<float>()); return; }
        else if (j.contains("sum")) { op_ = Add; for (auto& e : j["sum"]) { json k = {{"prop", e[0]}, {"factor", e[1]}}; kid_.emplace_back(k, bus, aux); } }
        else throw std::runtime_error("bad expression " + j.dump());
        abs_ = j.value("abs", false); factor_ = j.value("factor", 1.0); offset_ = j.value("offset", 0.0); if (j.contains("ref")) factor_ /= j["ref"].get<double>(); pow_ = j.value("pow", 1.0);
        if (j.contains("gt")) { gt_ = true; thr_ = j["gt"]; }
        const char* t = j.contains("db") ? "db" : j.contains("table") ? "table" : nullptr; if (t) { for (auto& e : j[t]) tab_.push_back({e[0].get<double>(), e[1].get<double>()}); db_ = std::string(t) == "db"; if (tab_.empty()) throw std::runtime_error("empty table"); }
        if (j.contains("lag")) { up_ = j["lag"][0]; dn_ = j["lag"][1]; }
    }
};
}  // namespace snd
