#pragma once
// GPU safety for every program in this project that submits Metal work.
//  * exclusive(): only one off-screen GPU job runs at a time on this Mac (flock on <root>/.gpu.lock)
//  * begin()/end(): a watchdog thread ends the process when a command buffer does not finish in time, long
//    before macOS' own 120 s WindowServer watchdog would restart the computer
//  * pace(): off-screen jobs leave the GPU idle between frames so the desktop always gets its share
#include <algorithm>
#include <atomic>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <string>
#include <mutex>
#include <thread>
#include <time.h>
#include <fcntl.h>
#include <sys/file.h>
#include <unistd.h>
namespace gpuguard {
inline std::atomic<int64_t>& t0(){static std::atomic<int64_t> v{0};return v;}
inline std::atomic<int>& inflight(){static std::atomic<int> v{0};return v;}
inline std::atomic<int>& done(){static std::atomic<int> v{0};return v;}
inline std::atomic<int>& submitted(){static std::atomic<int> v{0};return v;}   // command buffers the GPU is working on
inline std::mutex& mx(){static std::mutex& m=*new std::mutex;return m;}/*never destroyed: the watchdog thread still uses it while the program ends*/   // one change at a time: otherwise a late end() could wipe out the time a new picture has just set, and the watchdog would not see it hang
inline int64_t now(){return (int64_t)(clock_gettime_nsec_np(CLOCK_UPTIME_RAW)/1000000);}   // stands still while the Mac sleeps: closing the lid during a flight is not a hang
inline void watch(double limitSec){static bool on=false;if(on)return;on=true;int64_t lim=(int64_t)(limitSec*1000);std::thread([lim]{for(;;){std::this_thread::sleep_for(std::chrono::milliseconds(200));std::unique_lock<std::mutex> l(mx());const int64_t s=t0().load();if(inflight().load()>0&&s>0&&now()-s>(done().load()<4||submitted().load()==0?std::max<int64_t>(lim,45000):lim)/*first frames, or nothing sent yet: the CPU is compiling shaders or loading, the GPU is idle*/){fprintf(stderr,"GPU WATCHDOG: no progress for %.1f s (%s) - stopping this program to protect the desktop\n",(now()-s)/1000.0,submitted().load()?"waiting for the GPU":"preparing a frame");fflush(stderr);_exit(75);}}}).detach();}
// call right before commit
inline void submit(){std::lock_guard<std::mutex> l(mx());submitted()++;t0().store(now());}
// call right before encoding a frame (encoding can block on the driver as well) and when its command buffer completed
inline void begin(){std::lock_guard<std::mutex> l(mx());if(inflight().fetch_add(1)==0)t0().store(now());}
inline void end(){std::lock_guard<std::mutex> l(mx());if(submitted().load()>0)submitted()--;int n=inflight().fetch_sub(1);t0().store(n>1?now():0);done()++;}
inline void pace(double gpuSec){double s=gpuSec*.4;if(s<.002)s=.002;if(s>.1)s=.1;usleep((useconds_t)(s*1e6));}
// maxWait<0: wait as long as it takes (off-screen jobs); otherwise continue without the lock after maxWait seconds (the game itself)
inline bool exclusive(double limitSec=6,double maxWait=-1){
  std::string f=__FILE__,p=f.substr(0,f.rfind('/'))+"/../../.gpu.lock";int fd=open(p.c_str(),O_CREAT|O_RDWR|O_CLOEXEC,0644);
  if(fd<0){if(maxWait<0){fprintf(stderr,"GPU lock %s unavailable - not starting a GPU job without it\n",p.c_str());_exit(76);}watch(limitSec);return false;}
  bool got=flock(fd,LOCK_EX|LOCK_NB)==0;if(!got){fprintf(stderr,"waiting for another GPU job to finish...\n");if(maxWait<0)got=flock(fd,LOCK_EX)==0;else for(double t=0;t<maxWait&&!got;t+=.1){usleep(100000);got=flock(fd,LOCK_EX|LOCK_NB)==0;}}
  watch(limitSec);return got;}
}
