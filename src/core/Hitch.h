#pragma once
// Finds what makes the picture stutter. SKY_HITCH=<ms>: every picture that comes later than that after the one before is reported with the steps that took
// the time, and a second thread writes down where the main thread stood while it was late. lap("name") books the time since the last lap under that name.
#include <QuartzCore/QuartzCore.h>
#include <atomic>
#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <dlfcn.h>
#include <mach/mach.h>
#include <thread>
#include <vector>
namespace hitch {
struct Lap { const char* n; double s, cpu; };
inline double limit = getenv("SKY_HITCH") ? atof(getenv("SKY_HITCH")) : 0, last = 0, lastCpu = 0, first = 0; inline std::atomic<double> gpu{0}, start{0}; inline std::vector<Lap> laps;
inline double cpuNow() { timespec t; clock_gettime(CLOCK_THREAD_CPUTIME_ID, &t); return t.tv_sec + t.tv_nsec * 1e-9; }
inline void lap(const char* n) { if (limit <= 0) return; const double t = CACurrentMediaTime(), c = cpuNow(); laps.push_back({n, t - last, c - lastCpu}); last = t; lastCpu = c; }
inline void watch(thread_t main) {
    double seen = 0; int shots = 0;
    for (;;) {
        usleep(4000); const double s = start.load(), late = (CACurrentMediaTime() - s) * 1e3; if (s != seen) { seen = s; shots = 0; } if (s <= 0 || late < limit * (1 + shots * .8) || shots > 4) continue; shots++;
        uintptr_t pc[24]; int n = 0; if (thread_suspend(main) != KERN_SUCCESS) continue; arm_thread_state64_t st; mach_msg_type_number_t c = ARM_THREAD_STATE64_COUNT;
        if (thread_get_state(main, ARM_THREAD_STATE64, (thread_state_t)&st, &c) == KERN_SUCCESS) {
            pc[n++] = (uintptr_t)arm_thread_state64_get_pc(st); pc[n++] = (uintptr_t)arm_thread_state64_get_lr(st); uintptr_t fp = (uintptr_t)arm_thread_state64_get_fp(st), v[2]; vm_size_t got = 0;
            while (n < 24 && fp && vm_read_overwrite(mach_task_self(), fp, 16, (vm_address_t)v, &got) == KERN_SUCCESS && v[0] > fp) { pc[n++] = v[1] & 0x7fffffffffffULL; fp = v[0]; }
        }
        thread_resume(main); printf("  LATE %.0f ms at", late); for (int i = 0; i < n; i++) { Dl_info d{}; if (dladdr((void*)pc[i], &d) && d.dli_sname) printf(" < %.70s", d.dli_sname); else printf(" < %p", (void*)(pc[i] - (uintptr_t)d.dli_fbase)); } printf("\n"); fflush(stdout);
    }
}
inline void begin() {
    if (limit <= 0) return; const double t = CACurrentMediaTime(), gap = (t - start) * 1e3; if (first == 0) { first = t; std::thread(watch, mach_thread_self()).detach(); }
    if (start > 0 && gap > limit) { { time_t w = time(nullptr); printf("%.8s HITCH %.0f ms at %.1f s:", ctime(&w) + 11, gap, t - first); } for (auto& l : laps) if (l.s > .0015) printf("  %s %.1f (cpu %.1f)", l.n, l.s * 1e3, l.cpu * 1e3); printf("  then outside %.1f (cpu %.1f)  gpu %.1f\n", (t - last) * 1e3, (cpuNow() - lastCpu) * 1e3, gpu.load() * 1e3); fflush(stdout); }
    start = last = t; lastCpu = cpuNow(); laps.clear();
}
}  // namespace hitch
