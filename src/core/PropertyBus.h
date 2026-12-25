#pragma once
#include <string>
#include <unordered_map>
#include <vector>
// Name -> value store shared by every module (see docs/ARCHITECTURE.md). Single-threaded access (sim thread == main thread).
class PropertyBus {
public:
    int id(const std::string& n) {
        auto it = map_.find(n);
        if (it != map_.end()) return it->second;
        int i = (int)val_.size(); map_.emplace(n, i); val_.push_back(0.0); names_.push_back(n); return i;
    }
    double get(int i) const { return val_[(size_t)i]; }
    void set(int i, double v) { val_[(size_t)i] = v; }
    double get(const std::string& n) const { auto it = map_.find(n); return it == map_.end() ? 0.0 : val_[(size_t)it->second]; }
    void set(const std::string& n, double v) { val_[(size_t)id(n)] = v; }
    std::string str(const std::string& n) const { auto it = smap_.find(n); return it == smap_.end() ? std::string() : it->second; }
    void setStr(const std::string& n, const std::string& v) { smap_[n] = v; }
    bool has(const std::string& n) const { return map_.count(n) > 0; }
    void syncFrom(const PropertyBus& o) { if (o.names_.size() != names_.size()) { map_ = o.map_; names_ = o.names_; } val_ = o.val_; smap_ = o.smap_; }   // snapshot for another thread (ids identical)
    const std::vector<std::string>& names() const { return names_; }
    const std::unordered_map<std::string, std::string>& strings() const { return smap_; }
private:
    std::unordered_map<std::string, int> map_;
    std::vector<double> val_;
    std::vector<std::string> names_;
    std::unordered_map<std::string, std::string> smap_;
};
