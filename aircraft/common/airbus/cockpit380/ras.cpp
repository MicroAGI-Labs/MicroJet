// CPU preview for pv.py --cpu: z-buffer picture of the same scene file, without shadows (for checking shapes and lettering while the GPU is busy).
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <thread>
#include <vector>
struct V3 { float x, y, z; }; static V3 operator-(V3 a, V3 b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; } static float dot(V3 a, V3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
struct Tex { int w, h; bool s; const uint8_t* d; }; struct Mat { float base[4], em[4], pb[4]; int t[4], k[4]; };
int main(int, char** a) {
    std::ifstream in(a[1], std::ios::binary); std::vector<char> b((std::istreambuf_iterator<char>(in)), {}); const int* h = (int*)b.data(); const int nV = h[0], nI = h[1], nM = h[2], nT = h[3]; const float* pr = (float*)(b.data() + 32); V3 eye{pr[0], pr[1], pr[2]}, r{pr[4], pr[5], pr[6]}, u{pr[8], pr[9], pr[10]}, f{pr[12], pr[13], pr[14]}; const int W = ((int*)pr)[24], H = ((int*)pr)[25], S = 3, w = W * S, hh = H * S;
    size_t o = 32 + 912; auto take = [&](size_t n) { const char* p = b.data() + o; o += (n + 15) / 16 * 16; return p; }; const V3* P = (V3*)take(12ul * nV); const V3* N = (V3*)take(12ul * nV); const float* U = (float*)take(8ul * nV); const uint32_t* I = (uint32_t*)take(12ul * nI); const uint16_t* T = (uint16_t*)take(2ul * nI); const Mat* M = (Mat*)take(80ul * nM); std::vector<Tex> X; for (int i = 0; i < nT; i++) { const int* q = (int*)(b.data() + o); o += 16; X.push_back({q[0], q[1], q[2] != 0, (uint8_t*)b.data() + o}); o += 4ul * q[0] * q[1]; }
    const float rr = dot(r, r), uu = dot(u, u); std::vector<float> z(size_t(w) * hh, 1e9f), c(size_t(w) * hh * 3, .75f); auto lin = [](float v) { return v <= .04045f ? v / 12.92f : std::pow((v + .055f) / 1.055f, 2.4f); }; float LUT[256]; for (int i = 0; i < 256; i++) LUT[i] = lin(i / 255.f);
    auto samp = [&](int t, float x, float y, float* q) { const Tex& e = X[t]; int i = int((x - std::floor(x)) * e.w) % e.w, j = int((y - std::floor(y)) * e.h) % e.h; const uint8_t* d = e.d + 4 * (size_t(j) * e.w + i); for (int k = 0; k < 3; k++) q[k] = e.s ? LUT[d[k]] : d[k] / 255.f; };
    auto band = [&](int y0, int y1) {
        for (int t = 0; t < nI; t++) {
            const Mat& m = M[T[t]]; if (m.pb[3] < .5f || m.k[0]) continue; V3 q[3]; float sx[3], sy[3], iz[3]; bool ok = true; for (int k = 0; k < 3; k++) { V3 d = P[I[3 * t + k]] - eye; q[k] = d; float zz = dot(d, f); if (zz < .03f) { ok = false; break; } iz[k] = 1 / zz; sx[k] = (dot(d, r) / rr * iz[k] * .5f + .5f) * w; sy[k] = (.5f - dot(d, u) / uu * iz[k] * .5f) * hh; } if (!ok) continue;
            const float A = (sx[1] - sx[0]) * (sy[2] - sy[0]) - (sx[2] - sx[0]) * (sy[1] - sy[0]); if (std::fabs(A) < 1e-9f) continue; const int xa = std::max(0, (int)std::floor(std::min({sx[0], sx[1], sx[2]}))), xb = std::min(w - 1, (int)std::ceil(std::max({sx[0], sx[1], sx[2]}))), ya = std::max(y0, (int)std::floor(std::min({sy[0], sy[1], sy[2]}))), yb = std::min(y1 - 1, (int)std::ceil(std::max({sy[0], sy[1], sy[2]})));
            for (int y = ya; y <= yb; y++) for (int x = xa; x <= xb; x++) {
                const float px = x + .5f, py = y + .5f; float l1 = ((px - sx[0]) * (sy[2] - sy[0]) - (sx[2] - sx[0]) * (py - sy[0])) / A, l2 = ((sx[1] - sx[0]) * (py - sy[0]) - (px - sx[0]) * (sy[1] - sy[0])) / A, l0 = 1 - l1 - l2; if (l0 < 0 || l1 < 0 || l2 < 0) continue; const float w_ = l0 * iz[0] + l1 * iz[1] + l2 * iz[2], d = 1 / w_; const size_t i = size_t(y) * w + x; if (d >= z[i]) continue; z[i] = d;
                const float k0 = l0 * iz[0] * d, k1 = l1 * iz[1] * d, k2 = l2 * iz[2] * d; const uint32_t *v = I + 3 * t; V3 n{N[v[0]].x * k0 + N[v[1]].x * k1 + N[v[2]].x * k2, N[v[0]].y * k0 + N[v[1]].y * k1 + N[v[2]].y * k2, N[v[0]].z * k0 + N[v[1]].z * k1 + N[v[2]].z * k2}; const float nl = 1 / std::sqrt(dot(n, n) + 1e-20f); n = {n.x * nl, n.y * nl, n.z * nl}; if (V3 e{q[0].x * k0 + q[1].x * k1 + q[2].x * k2, q[0].y * k0 + q[1].y * k1 + q[2].y * k2, q[0].z * k0 + q[1].z * k1 + q[2].z * k2}; dot(n, e) > 0) n = {-n.x, -n.y, -n.z};
                const float tu = U[2 * v[0]] * k0 + U[2 * v[1]] * k1 + U[2 * v[2]] * k2, tv = U[2 * v[0] + 1] * k0 + U[2 * v[1] + 1] * k1 + U[2 * v[2] + 1] * k2; float al[3] = {1, 1, 1}, em[3] = {1, 1, 1}; if (m.t[0] >= 0) samp(m.t[0], tu, tv, al); if (m.t[3] >= 0) samp(m.t[3], tu, tv, em);
                const float L = .16f + .12f * n.z + .30f * std::max(0.f, -.25f * n.x + .9f * n.z + .1f * n.y) + .22f * std::max(0.f, .85f * n.x - .3f * n.z + .1f * n.y); for (int k = 0; k < 3; k++) c[3 * i + k] = al[k] * m.base[k] * L * (m.pb[1] > .5f ? 1.3f : 1.f) + em[k] * m.em[k];
            }
        }
    };
    std::vector<std::thread> th; for (int k = 0; k < 4; k++) th.emplace_back(band, hh * k / 4, hh * (k + 1) / 4); for (auto& t : th) t.join(); std::vector<float> out(size_t(W) * H * 4, 1.f); for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) for (int k = 0; k < 3; k++) { float s = 0; for (int j = 0; j < S; j++) for (int i = 0; i < S; i++) s += std::min(1.5f, c[3 * (size_t(y * S + j) * w + x * S + i) + k]); out[4 * (size_t(y) * W + x) + k] = s / (S * S); }
    std::ofstream(a[2], std::ios::binary).write((char*)out.data(), out.size() * 4);
}
