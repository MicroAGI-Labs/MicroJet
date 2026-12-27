// Library of tools/phone_world.py: packs photos and ground of the small scenery again, more strongly.
#import <Foundation/Foundation.h>
#import <ImageIO/ImageIO.h>
#import <CoreGraphics/CoreGraphics.h>
#include "../src/render/PackedWorld.h"
#include <compression.h>
#include <cstring>
using pw::Bytes;
static size_t give(const Bytes&o,uint8_t*out,size_t cap){if(o.empty()||o.size()>cap)return 0;memcpy(out,o.data(),o.size());return o.size();}
static bool raw(const Bytes&in,float hdr[4],std::vector<uint16_t>&h,std::vector<uint8_t>&at){const int N=259*259;if(in.size()<24)return false;memcpy(hdr,in.data(),16);uint32_t lh,la;memcpy(&lh,&in[16],4);memcpy(&la,&in[20],4);Bytes t(N*4);if(24ull+lh+la>in.size()||compression_decode_buffer(t.data(),N*2,&in[24],lh,nullptr,COMPRESSION_ZLIB)!=(size_t)N*2)return false;h.resize(N);for(int i=0;i<N;i++)h[i]=(uint16_t)(t[i]|t[N+i]<<8);
  for(int y=1;y<259;y++)h[y*259]=(uint16_t)(h[y*259]+h[(y-1)*259]);for(int y=0;y<259;y++)for(int x=1;x<259;x++)h[y*259+x]=(uint16_t)(h[y*259+x]+h[y*259+x-1]);if(compression_decode_buffer(t.data(),N*4,&in[24+lh],la,nullptr,COMPRESSION_ZLIB)!=(size_t)N*4)return false;at.resize(N*4);for(int i=0;i<N;i++)for(int c=0;c<4;c++)at[i*4+c]=t[c*N+i];return true;}
extern "C" size_t re_photo(const uint8_t*in,size_t n,double q,uint8_t*out,size_t cap){@autoreleasepool{NSData*d=[NSData dataWithBytesNoCopy:(void*)in length:n freeWhenDone:NO];CGImageSourceRef s=CGImageSourceCreateWithData((__bridge CFDataRef)d,nullptr);if(!s)return 0;CGImageRef i=CGImageSourceCreateImageAtIndex(s,0,nullptr);CFRelease(s);if(!i)return 0;Bytes p(528*528*4);CGColorSpaceRef cs=CGColorSpaceCreateWithName(kCGColorSpaceSRGB);
  CGContextRef c=CGBitmapContextCreate(p.data(),528,528,8,528*4,cs,(CGBitmapInfo)kCGImageAlphaNoneSkipLast);CGContextSetBlendMode(c,kCGBlendModeCopy);CGContextSetInterpolationQuality(c,kCGInterpolationNone);CGContextDrawImage(c,CGRectMake(0,0,528,528),i);CGContextRelease(c);CGColorSpaceRelease(cs);CGImageRelease(i);return give(pw::packPhoto(p.data(),q),out,cap);}}
extern "C" size_t re_ground(const uint8_t*in,size_t n,double step,int cover,uint8_t*out,size_t cap){const Bytes b(in,in+n);float hd[4];std::vector<uint16_t> h;std::vector<uint8_t> at;if(!(pw::isGround(b)?pw::ground(b,hd,h,at,true):raw(b,hd,h,at)))return 0;const float r=hd[1]*65535;return give(pw::packGround(hd,h,at,std::max((float)step,r/30000),cover),out,cap);}
