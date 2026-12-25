#pragma once
// Aircraft pictures packed for the graphics chip (ASTC, all sizes): a quarter to a ninth of the memory, and no unpacking at the start.
// Files: data/cache/tex/<name>.atx, made once by tools/bake_textures.sh. A picture without such a file is loaded as it is.
#include "Common.h"
#include <vector>
#include <cstdint>
namespace texcache {
struct Pic { int w=0,h=0,block=0,mips=0; std::vector<uint8_t> data; std::shared_ptr<const uint8_t> map; /*the file itself, read by the system as needed*/ const uint8_t* bytes()const{return map?map.get()+24:data.data();} std::vector<size_t> off; bool ok()const{return block>0;} };
std::string fileFor(const std::string& root,const std::string& picture,size_t bytes,bool srgb);     // picture: path inside the game folder (plus #number for one inside a model file)
bool load(const std::string& file,Pic& p);
bool baking();                                                                                     // SKY_BAKE=1
bool bake(const std::string& file,const uint8_t* rgba,int w,int h,bool srgb,bool fine,Pic& p);      // packs and saves; picks the smallest format that still looks the same (fine: also from close by)
id<MTLTexture> texture(Ctx& c,const Pic& p,bool srgb);
id<MTLTexture> layers(Ctx& c,const std::string& bin,int w,int h,int mips,int n,bool srgb,int block);  // a file of raw RGBA pictures, all sizes of layer 0, then of layer 1, ... ; packed when tools/bake_textures.sh has seen it
}
