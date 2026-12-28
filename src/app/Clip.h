#pragma once
// Clips. The flight recorder notes the last minutes of a flight all the time: every value of the property bus that changes, the exact pose, weather and the other aircraft. From it
// "the last N seconds" can be watched again in 3D, from every camera, at any speed, or kept as a small file (.mjclip) and watched later. The flight itself stands still meanwhile and goes
// on exactly where it was. Nothing is computed anew by the flight model: a replay shows what happened. Smoke, sparks, contrails and the pieces of a wreck are made again from the noted
// values, so their single puffs differ a little.
#include <functional>
#include <memory>
#include <string>
#include <unordered_map>
#include <vector>
#include <simd/simd.h>
struct Tape;
struct ClipInfo{std::string file,title,plane,planeName;double secs=0,when=0/*seconds since 1970*/,bytes=0;bool crash=false;};
struct Replay{
  std::shared_ptr<Tape> tape;std::string title,file;/*empty: this flight, not kept yet*/bool own=true;/*of the flight that is on*/
  double t0=0,t1=0,t=0,speed=1,dt=0;/*seconds of flight since the last picture*/bool play=true,ended=false,drag=false/*the time line is being dragged*/,wait=true/*for the scenery*/;double waitT=0,hurt=-1/*first damage*/;bool hurtFirst=false;
  /*where the reading is*/size_t c=0,i=0;std::vector<double> a;std::vector<int> map,smap;std::vector<uint8_t> kind;std::vector<std::shared_ptr<const std::string>> s;bool dmg=false;/*something broke in this step*/
  std::vector<std::pair<int,int>> spin;/*angle, speed*/std::vector<double> spinK;std::shared_ptr<void> live;/*the flight that waits, Sim::LiveFlight*/std::string kept;/*file it was kept in*/std::string video;/*made of it*/
};
namespace clips{
  std::string folder();std::string movies();                        // where clips and videos are kept (made when needed)
  std::vector<ClipInfo> list();                                     // newest first
  bool info(const std::string&file,ClipInfo&);void remove(const std::string&file);
  void wait(double sec);                                            // for clips that are still being written: before the program ends
  void tidy(const std::string&folder);                              // removes files that were never finished
  std::string video(const std::string&file);                        // the video made of it, on a tablet or phone
  std::string picture(const std::string&file);                      // path of its small picture
}
