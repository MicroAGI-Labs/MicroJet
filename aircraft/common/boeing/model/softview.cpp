// Picture of a triangle model on the CPU (no graphics chip): z-buffer, sun with shadow map, sky light, textures with normal maps.  Called from softview.py through ctypes.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <thread>
#include <vector>
using std::max; using std::min;
struct V { float x, y, z; };
static V operator+(V a, V b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
static V operator-(V a, V b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
static V operator*(V a, float k) { return {a.x * k, a.y * k, a.z * k}; }
static V operator*(V a, V b) { return {a.x * b.x, a.y * b.y, a.z * b.z}; }
static float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static V cross(V a, V b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
static V norm(V a) { float l = std::sqrt(dot(a, a)); return l > 0 ? a * (1 / l) : a; }
static V mix(V a, V b, float t) { return a * (1 - t) + b * t; }
extern "C" {
struct Mat { float c[4], mr[2], em[3]; int32_t tb, tm, tn, flags; };                                   // flags: 1 = cut out by alpha, 2 = blend
struct Tex { const uint8_t* p; int32_t w, h; };
struct Cam { float eye[3], s[3], u[3], f[3], tanh, asp, ortho; float sun[3], gz; int32_t w, h, mode, ground; };
}
static V sky(V d, float r) { float h = d.z; V z{.17f, .34f, .71f}, hz{.83f, .92f, 1.03f}, g{.30f, .29f, .27f}; V s = mix(hz, z, std::pow(min(max(h, 0.f), 1.f), .45f)); float k = .015f + .485f * r, t = min(max((h + k) / (2 * k), 0.f), 1.f); t = t * t * (3 - 2 * t); return mix(g, s, t); }
static V tex(const Tex& t, float u, float v) {
    u -= std::floor(u); v -= std::floor(v); float x = u * t.w - .5f, y = v * t.h - .5f; int x0 = (int)std::floor(x), y0 = (int)std::floor(y); float a = x - x0, b = y - y0; auto g = [&](int i, int j) { i = (i + t.w) % t.w; j = (j + t.h) % t.h; const uint8_t* q = t.p + 4 * (size_t(j) * t.w + i); return V{q[0] / 255.f, q[1] / 255.f, q[2] / 255.f}; };
    return mix(mix(g(x0, y0), g(x0 + 1, y0), a), mix(g(x0, y0 + 1), g(x0 + 1, y0 + 1), a), b);
}
static float texa(const Tex& t, float u, float v) { u -= std::floor(u); v -= std::floor(v); int i = min(int(u * t.w), t.w - 1), j = min(int(v * t.h), t.h - 1); return t.p[4 * (size_t(j) * t.w + i) + 3] / 255.f; }
template <class F> static void par(int n, F f) { int k = 6; std::vector<std::thread> T; for (int i = 0; i < k; i++) T.emplace_back([=] { f(n * i / k, n * (i + 1) / k); }); for (auto& t : T) t.join(); }
// P,N: 3 floats a vertex, UV 2; I: 3 indices; mi: material of each triangle; out: rgb float (h, w, 3)
extern "C" void render(const float* P, const float* N, const float* UV, int nv, const uint32_t* I, const int32_t* mi, int nt, const Mat* M, const Tex* T, const Cam* cam, float* out) {
    const Cam& C = *cam; int W = C.w, H = C.h; V eye{C.eye[0], C.eye[1], C.eye[2]}, S{C.s[0], C.s[1], C.s[2]}, U{C.u[0], C.u[1], C.u[2]}, D{C.f[0], C.f[1], C.f[2]}, sun = norm({C.sun[0], C.sun[1], C.sun[2]});
    auto v3 = [&](const float* A, uint32_t i) { return V{A[3 * i], A[3 * i + 1], A[3 * i + 2]}; };
    // shadow map, orthographic along the sun
    V a = norm(cross(sun, {0, 0, 1})), b = cross(a, sun); float lo[2] = {1e9, 1e9}, hi[2] = {-1e9, -1e9}; std::vector<V> L(nv); for (int i = 0; i < nv; i++) { V p = v3(P, i); L[i] = {dot(p, a), dot(p, b), dot(p, sun)}; lo[0] = min(lo[0], L[i].x); hi[0] = max(hi[0], L[i].x); lo[1] = min(lo[1], L[i].y); hi[1] = max(hi[1], L[i].y); }
    const int K = 6000; float sk = (K - 4) / max(hi[0] - lo[0], hi[1] - lo[1]); std::vector<float> sm(size_t(K) * K, -1e9f);
    par(K, [&](int y0, int y1) { for (int t = 0; t < nt; t++) { if (M[mi[t]].c[3] < .9f) continue; V q[3]; for (int k = 0; k < 3; k++) { V l = L[I[3 * t + k]]; q[k] = {(l.x - lo[0]) * sk + 2, (l.y - lo[1]) * sk + 2, l.z}; } float mny = min(q[0].y, min(q[1].y, q[2].y)), mxy = max(q[0].y, max(q[1].y, q[2].y)); if (mxy < y0 || mny > y1) continue; float mnx = min(q[0].x, min(q[1].x, q[2].x)), mxx = max(q[0].x, max(q[1].x, q[2].x)); float ar = (q[1].x - q[0].x) * (q[2].y - q[0].y) - (q[2].x - q[0].x) * (q[1].y - q[0].y); if (std::fabs(ar) < 1e-9f) continue;
        for (int y = max(y0, int(mny)); y <= min(y1 - 1, int(mxy) + 1); y++) for (int x = max(0, int(mnx)); x <= min(K - 1, int(mxx) + 1); x++) { float w1 = ((x + .5f - q[0].x) * (q[2].y - q[0].y) - (q[2].x - q[0].x) * (y + .5f - q[0].y)) / ar, w2 = ((q[1].x - q[0].x) * (y + .5f - q[0].y) - (x + .5f - q[0].x) * (q[1].y - q[0].y)) / ar; if (w1 < 0 || w2 < 0 || w1 + w2 > 1) continue; float z = q[0].z + w1 * (q[1].z - q[0].z) + w2 * (q[2].z - q[0].z); float& s = sm[size_t(y) * K + x]; if (z > s) s = z; } } });
    auto shade = [&](V p) { float x = (dot(p, a) - lo[0]) * sk + 2, y = (dot(p, b) - lo[1]) * sk + 2, z = dot(p, sun); float s = 0; for (int j = -2; j <= 2; j++) for (int i = -2; i <= 2; i++) { int u = int(x + i * 1.3f), v = int(y + j * 1.3f); s += (u < 0 || v < 0 || u >= K || v >= K || sm[size_t(v) * K + u] < z + .012f) ? 1.f : 0.f; } return s / 25; };
    std::vector<float> zb(size_t(W) * H, 1e9f); std::vector<V> col(size_t(W) * H); float fy = .5f * H / C.tanh, fx = fy, cx = .5f * W, cy = .5f * H;
    std::vector<V> Q(nv); for (int i = 0; i < nv; i++) { V p = v3(P, i) - eye; float z = dot(p, D), k = C.ortho > 0 ? .5f * H / C.ortho : (z > 1e-4f ? fy / z : 0); Q[i] = {cx + dot(p, S) * k, cy - dot(p, U) * k, z}; }
    auto lit = [&](V n, V v, V p, V c, float m, float r, float sh) { V F0 = mix({.04f, .04f, .04f}, c, m), df = c * (1 - m); float k = .5f + .5f * n.z; V amb = mix({.35f, .34f, .31f}, {.48f, .55f, .67f}, k); V sc{2.75f, 2.58f, 2.38f}; float nl = max(dot(n, sun), 0.f); V o = df * (amb + sc * (nl * sh)); V h = norm(sun + v); float al = r * r, a2 = al * al, nh = max(dot(n, h), 0.f), nv_ = max(dot(n, v), 1e-3f), d = nh * nh * (a2 - 1) + 1, Dg = a2 / (3.14159f * d * d), kk = al * .5f, G = 1 / ((nv_ * (1 - kk) + kk) * (nl * (1 - kk) + kk) * 4); o = o + sc * F0 * (min(Dg * G, 40.f) * nl * sh);
        V R = n * (2 * dot(n, v)) - v; float f5 = std::pow(1 - nv_, 5.f); V Fe = F0 + (V{max(1 - r, F0.x), max(1 - r, F0.y), max(1 - r, F0.z)} - F0) * f5; return o + sky(R, r) * Fe; };
    for (int pass = 0; pass < 2; pass++) par(H, [&](int y0, int y1) { for (int t = 0; t < nt; t++) {
        const Mat& m = M[mi[t]]; bool bl = m.c[3] < .9f || (m.flags & 2); if (bl != (pass == 1)) continue; uint32_t i0 = I[3 * t], i1 = I[3 * t + 1], i2 = I[3 * t + 2]; V q0 = Q[i0], q1 = Q[i1], q2 = Q[i2]; if (q0.z < .02f || q1.z < .02f || q2.z < .02f) continue;
        float mny = min(q0.y, min(q1.y, q2.y)), mxy = max(q0.y, max(q1.y, q2.y)); if (mxy < y0 || mny >= y1) continue; float mnx = min(q0.x, min(q1.x, q2.x)), mxx = max(q0.x, max(q1.x, q2.x)); if (mxx < 0 || mnx >= W) continue; float ar = (q1.x - q0.x) * (q2.y - q0.y) - (q2.x - q0.x) * (q1.y - q0.y); if (std::fabs(ar) < 1e-9f) continue;
        V p0 = v3(P, i0), p1 = v3(P, i1), p2 = v3(P, i2); bool pe = C.ortho <= 0; V Tg{0, 0, 0}, Bt{0, 0, 0}; if (m.tn >= 0) { float u1 = UV[2 * i1] - UV[2 * i0], v1 = UV[2 * i1 + 1] - UV[2 * i0 + 1], u2 = UV[2 * i2] - UV[2 * i0], v2 = UV[2 * i2 + 1] - UV[2 * i0 + 1], d = u1 * v2 - u2 * v1; if (std::fabs(d) > 1e-14f) { Tg = ((p1 - p0) * v2 - (p2 - p0) * v1) * (1 / d); Bt = ((p2 - p0) * u1 - (p1 - p0) * u2) * (1 / d); } }
        for (int y = max(y0, int(mny)); y <= min(y1 - 1, int(mxy) + 1); y++) for (int x = max(0, int(mnx)); x <= min(W - 1, int(mxx) + 1); x++) {
            float w1 = ((x + .5f - q0.x) * (q2.y - q0.y) - (q2.x - q0.x) * (y + .5f - q0.y)) / ar, w2 = ((q1.x - q0.x) * (y + .5f - q0.y) - (x + .5f - q0.x) * (q1.y - q0.y)) / ar, w0 = 1 - w1 - w2; if (w1 < 0 || w2 < 0 || w0 < 0) continue;
            float z; if (pe) { float a0 = w0 / q0.z, a1 = w1 / q1.z, a2 = w2 / q2.z; z = 1 / (a0 + a1 + a2); w0 = a0 * z; w1 = a1 * z; w2 = a2 * z; } else z = w0 * q0.z + w1 * q1.z + w2 * q2.z; size_t ix = size_t(y) * W + x; if (z >= zb[ix]) continue;
            float u = w0 * UV[2 * i0] + w1 * UV[2 * i1] + w2 * UV[2 * i2], v = w0 * UV[2 * i0 + 1] + w1 * UV[2 * i1 + 1] + w2 * UV[2 * i2 + 1]; V c{m.c[0], m.c[1], m.c[2]}; float al = m.c[3]; if (m.tb >= 0) { V k = tex(T[m.tb], u, v); c = c * V{std::pow(k.x, 2.2f), std::pow(k.y, 2.2f), std::pow(k.z, 2.2f)}; if (m.flags) al *= texa(T[m.tb], u, v); if ((m.flags & 1) && al < .5f) continue; }
            V p = p0 * w0 + p1 * w1 + p2 * w2, n = norm(v3(N, i0) * w0 + v3(N, i1) * w1 + v3(N, i2) * w2), vw = pe ? norm(eye - p) : D * -1.f; float met = m.mr[0], ro = m.mr[1]; V gn = norm(cross(p1 - p0, p2 - p0)); bool back = dot(gn, vw) < 0;
            if (C.mode == 2) { float k = .35f + .6f * std::fabs(dot(n, vw)); zb[ix] = z; col[ix] = back ? V{1, 0, 0} : dot(n, vw) < -.15f ? V{1, 0, 1} : V{k, k, k}; continue; }                                                   // red: seen from behind, violet: normal points away
            if (dot(n, vw) < 0 && back) n = n * -1.f; if (m.tm >= 0) { V k = tex(T[m.tm], u, v); ro *= k.y; met *= k.z; } if (m.tn >= 0 && dot(Tg, Tg) > 0) { V k = tex(T[m.tn], u, v) * 2.f - V{1, 1, 1}; V tt = norm(Tg - n * dot(Tg, n)), bb = norm(Bt - n * dot(Bt, n)); n = norm(tt * k.x + bb * k.y + n * k.z); }
            ro = max(ro, .06f); if (C.mode == 1) { zb[ix] = z; col[ix] = c * (.35f + .65f * std::fabs(dot(n, vw))); continue; }
            V o = lit(n, vw, p, c, met, ro, shade(p + gn * (back ? -.012f : .012f))) + V{m.em[0], m.em[1], m.em[2]}; if (pass == 0) { zb[ix] = z; col[ix] = o; } else if (z < zb[ix]) col[ix] = mix(col[ix], o, min(1.f, al + .25f * std::pow(1 - std::fabs(dot(n, vw)), 5.f)));
        } }
        if (pass == 0) for (int y = y0; y < y1; y++) for (int x = 0; x < W; x++) { size_t ix = size_t(y) * W + x; if (zb[ix] < 1e8f) continue; V d = C.ortho > 0 ? D : norm(D * (fy) + S * (x + .5f - cx) - U * (y + .5f - cy)); V e = C.ortho > 0 ? eye + S * ((x + .5f - cx) * 2 * C.ortho / H) - U * ((y + .5f - cy) * 2 * C.ortho / H) : eye; if (C.mode) { col[ix] = {1, 1, 1}; continue; } if (C.ground && d.z * (C.gz - e.z) > 0 && std::fabs(d.z) > 1e-5f) { float t = (C.gz - e.z) / d.z; V p = e + d * t; float s = shade(p + V{0, 0, .01f}); float f = min(1.f, t / 900); float tl = (std::fabs(p.x - std::round(p.x / 5) * 5) < .02f || std::fabs(p.y - std::round(p.y / 5) * 5) < .02f) ? .8f : 1.f; col[ix] = mix(V{.42f, .42f, .41f} * ((.35f + .75f * s) * tl), {.72f, .80f, .9f}, f); } else col[ix] = sky(d, 0); } });
    for (size_t i = 0; i < col.size(); i++) { out[3 * i] = col[i].x; out[3 * i + 1] = col[i].y; out[3 * i + 2] = col[i].z; }
}
