#pragma once
// Screens that can be operated: while a page is drawn it registers its buttons and fields (display thread); a click on the picture asks for the one under it (main thread);
// the actions are worked off by the logic of the suite (simulation thread, FmsUi).
#include <map>
#include <mutex>
#include <string>
#include <vector>
namespace av {
struct Spot { float u0, v0, u1, v1; std::string act; };      // part of the screen, 0..1 from the top left corner
class Touch {
public:
    void put(const std::string& screen, std::vector<Spot> s) { std::lock_guard<std::mutex> l(m_); spots_[screen] = std::move(s); }
    std::string at(const std::string& screen, double u, double v) const { std::lock_guard<std::mutex> l(m_); auto i = spots_.find(screen); if (i == spots_.end()) return ""; for (size_t k = i->second.size(); k-- > 0;) { const Spot& s = i->second[k]; if (u >= s.u0 && u <= s.u1 && v >= s.v0 && v <= s.v1) return s.act; } return ""; }      // the last one drawn lies on top
    bool find(const std::string& screen, const std::string& act, double& u, double& v) const { std::lock_guard<std::mutex> l(m_); auto i = spots_.find(screen); if (i == spots_.end()) return false; for (size_t k = i->second.size(); k-- > 0;) if (const Spot& s = i->second[k]; s.act == act) { u = (s.u0 + s.u1) / 2; v = (s.v0 + s.v1) / 2; return true; } return false; }
    bool any(const std::string& screen) const { std::lock_guard<std::mutex> l(m_); auto i = spots_.find(screen); return i != spots_.end() && !i->second.empty(); }
    std::string list(const std::string& screen) const { std::lock_guard<std::mutex> l(m_); std::string r; auto i = spots_.find(screen); if (i != spots_.end()) for (auto& s : i->second) r += s.act + "\n"; return r; }
    void push(const std::string& act) { std::lock_guard<std::mutex> l(m_); if (q_.size() < 64) q_.push_back(act); }
    bool pop(std::string& act) { std::lock_guard<std::mutex> l(m_); if (q_.empty()) return false; act = q_.front(); q_.erase(q_.begin()); return true; }
    void typing(bool on) { std::lock_guard<std::mutex> l(m_); typing_ = on; } bool typing() const { std::lock_guard<std::mutex> l(m_); return typing_; }       // a field waits for text: the keyboard belongs to it
private:
    mutable std::mutex m_; std::map<std::string, std::vector<Spot>> spots_; std::vector<std::string> q_; bool typing_ = false;
};
} // namespace av
