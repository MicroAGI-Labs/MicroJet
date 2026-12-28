#import <Foundation/Foundation.h>
#import <ImageIO/ImageIO.h>
#import <CoreGraphics/CoreGraphics.h>
#include "PackedWorld.h"
#include "../../third_party/astc-encoder/Source/astcenc.h"
#include <compression.h>
#include <algorithm>
#include <cmath>
#include <cstring>
#include <memory>
namespace pw {
static const int W=528,N=259;
static CGColorSpaceRef srgb(){static CGColorSpaceRef c=CGColorSpaceCreateWithName(kCGColorSpaceSRGB);return c;}
static Bytes lz(const Bytes&in){Bytes o(in.size()+in.size()/8+4096);const size_t n=compression_encode_buffer(o.data(),o.size(),in.data(),in.size(),nullptr,COMPRESSION_LZMA);o.resize(n);return o;}
static bool unlz(const uint8_t*p,size_t n,uint8_t*out,size_t want){return compression_decode_buffer(out,want,p,n,nullptr,COMPRESSION_LZMA)==want;}
static void put32(Bytes&b,uint32_t v){b.insert(b.end(),(uint8_t*)&v,(uint8_t*)&v+4);}
static uint32_t get32(const uint8_t*p){uint32_t v;memcpy(&v,p,4);return v;}
// ---- photos
bool isPhoto(const Bytes&b){return b.size()>12&&!memcmp(&b[4],"ftyp",4);}
Bytes packPhoto(const uint8_t*rgba,double q){@autoreleasepool{CGContextRef c=CGBitmapContextCreate((void*)rgba,W,W,8,W*4,srgb(),(CGBitmapInfo)kCGImageAlphaNoneSkipLast);CGImageRef i=CGBitmapContextCreateImage(c);NSMutableData*d=[NSMutableData new];CGImageDestinationRef o=CGImageDestinationCreateWithData((__bridge CFMutableDataRef)d,CFSTR("public.heic"),1,nil);bool ok=o!=nil;
  if(o){CGImageDestinationAddImage(o,i,(__bridge CFDictionaryRef)@{(id)kCGImageDestinationLossyCompressionQuality:@(q)});ok=CGImageDestinationFinalize(o);CFRelease(o);}CGImageRelease(i);CGContextRelease(c);if(!ok)return {};return Bytes((const uint8_t*)d.bytes,(const uint8_t*)d.bytes+d.length);}}
struct Enc{astcenc_context*c=nullptr;Enc(bool far){astcenc_config g{};if(astcenc_config_init(ASTCENC_PRF_LDR_SRGB,6,6,1,ASTCENC_PRE_FASTEST,0,&g)==ASTCENC_SUCCESS){if(far){/*land far away: a third less work, .6 dB*/g.tune_partition_count_limit=1;g.tune_candidate_limit=1;g.tune_refinement_limit=1;g.tune_block_mode_limit=25;}astcenc_context_alloc(&g,1,&c,nullptr);}}~Enc(){if(c)astcenc_context_free(c);}};
bool photo(const Bytes&in,Bytes&out,bool far){thread_local std::unique_ptr<Enc> E2[2];auto&E=E2[far];thread_local Bytes px;if(!E)E=std::make_unique<Enc>(far);if(!E->c)return false;px.resize((size_t)W*W*4);
  @autoreleasepool{NSData*d=[NSData dataWithBytesNoCopy:(void*)in.data() length:in.size() freeWhenDone:NO];CGImageSourceRef s=CGImageSourceCreateWithData((__bridge CFDataRef)d,(__bridge CFDictionaryRef)@{(id)kCGImageSourceShouldCache:@NO});if(!s)return false;CGImageRef i=CGImageSourceCreateImageAtIndex(s,0,(__bridge CFDictionaryRef)@{(id)kCGImageSourceShouldCache:@NO});CFRelease(s);if(!i)return false;
    CGContextRef c=CGBitmapContextCreate(px.data(),W,W,8,W*4,srgb(),(CGBitmapInfo)kCGImageAlphaNoneSkipLast);if(c){CGContextSetBlendMode(c,kCGBlendModeCopy);CGContextSetInterpolationQuality(c,kCGInterpolationNone);CGContextDrawImage(c,CGRectMake(0,0,W,W),i);CGContextRelease(c);}CGImageRelease(i);if(!c)return false;}
  size_t tot=0;for(int m=0,w=W;m<4;m++,w/=2)tot+=(size_t)((w+5)/6)*((w+5)/6)*16;out.resize(tot);size_t at=0;const astcenc_swizzle z{ASTCENC_SWZ_R,ASTCENC_SWZ_G,ASTCENC_SWZ_B,ASTCENC_SWZ_1};
  for(int m=0,w=W;m<4;m++,w/=2){if(m){/*half the size, in place*/uint8_t*p=px.data();const int o=w*2;for(int y=0;y<w;y++)for(int x=0;x<w;x++)for(int k=0;k<4;k++){const uint8_t*a=p+((size_t)y*2*o+x*2)*4+k;p[((size_t)y*w+x)*4+k]=(uint8_t)((a[0]+a[4]+a[o*4]+a[o*4+4]+2)>>2);}}
    void*d=px.data();astcenc_image im{};im.dim_x=im.dim_y=(unsigned)w;im.dim_z=1;im.data_type=ASTCENC_TYPE_U8;im.data=&d;const size_t n=(size_t)((w+5)/6)*((w+5)/6)*16;const bool ok=astcenc_compress_image(E->c,&im,&z,&out[at],n,0)==ASTCENC_SUCCESS;astcenc_compress_reset(E->c);if(!ok)return false;at+=n;}
  return true;}
// ---- ground. b: hdr (4 floats, as in the large scenery), length of the heights with the top bit set, length of the land cover, step, lowest step, cover step
static const uint32_t FLAG=0x80000000u;static const size_t HEAD=16+4+4+4+4+4;
static int guess(const int32_t*q,int x,int y){if(!y)return x?q[x-1]:0;const int b=q[(y-1)*N+x];if(!x)return b;const int a=q[y*N+x-1],c=q[(y-1)*N+x-1];return std::clamp(a+b-c,std::min(a,b),std::max(a,b));}
bool isGround(const Bytes&b){return b.size()>HEAD&&(get32(&b[16])&FLAG);}
Bytes packGround(const float hdr[4],const std::vector<uint16_t>&h,const std::vector<uint8_t>&at,float step,int cs){std::vector<int32_t> q(N*N);int32_t lo=INT32_MAX;for(int i=0;i<N*N;i++){q[i]=(int32_t)lrint(((double)hdr[0]+(double)hdr[1]*h[i])/step);lo=std::min(lo,q[i]);}for(auto&v:q)v-=lo;
  Bytes a(N*N*2);for(int y=0;y<N;y++)for(int x=0;x<N;x++){const int r=q[y*N+x]-guess(q.data(),x,y);const uint16_t u=(uint16_t)((r<<1)^(r>>31));a[y*N+x]=(uint8_t)u;a[N*N+y*N+x]=(uint8_t)(u>>8);}
  Bytes c(N*N*4);std::vector<int32_t> v(N*N);for(int i=0;i<N*N;i++){const int k=at[i*4];v[i]=k?std::max(1,(k+cs/2)/cs):0;}for(int y=0;y<N;y++)for(int x=0;x<N;x++)c[y*N+x]=(uint8_t)(v[y*N+x]-guess(v.data(),x,y));for(int k=1;k<4;k++)for(int i=0;i<N*N;i++)c[k*N*N+i]=at[i*4+k];
  const Bytes A=lz(a),C=lz(c);Bytes o((const uint8_t*)hdr,(const uint8_t*)hdr+16);put32(o,(uint32_t)A.size()|FLAG);put32(o,(uint32_t)C.size());o.insert(o.end(),(uint8_t*)&step,(uint8_t*)&step+4);put32(o,(uint32_t)lo);put32(o,(uint32_t)cs);o.insert(o.end(),A.begin(),A.end());o.insert(o.end(),C.begin(),C.end());return o;}
bool ground(const Bytes&b,float hdr[4],std::vector<uint16_t>&h,std::vector<uint8_t>&at,bool wa){if(!isGround(b))return false;memcpy(hdr,b.data(),16);const size_t la=get32(&b[16])&~FLAG,lc=get32(&b[20]);float step;memcpy(&step,&b[24],4);const int32_t lo=(int32_t)get32(&b[28]);const int cs=(int)get32(&b[32]);if(HEAD+la+lc>b.size()||step<=0||cs<1)return false;
  thread_local Bytes t;t.resize(N*N*4);if(!unlz(&b[HEAD],la,t.data(),N*N*2))return false;thread_local std::vector<int32_t> q;thread_local std::vector<float> z,w;q.resize(N*N);z.resize(N*N);w.resize(N*N);
  for(int y=0;y<N;y++)for(int x=0;x<N;x++){const uint16_t u=(uint16_t)(t[y*N+x]|t[N*N+y*N+x]<<8);q[y*N+x]=guess(q.data(),x,y)+((u>>1)^-(int)(u&1));}
  /*smooth the steps away again: every point may move by half a step, so gentle slopes become even while anything larger stays*/for(int i=0;i<N*N;i++)z[i]=(float)q[i];for(int k=0;k<4;k++){w=z;for(int y=0;y<N;y++){const int u=y?y-1:y,d=y<N-1?y+1:y;for(int x=0;x<N;x++){const int l=x?x-1:x,r=x<N-1?x+1:x;const float s=(w[u*N+x]+w[d*N+x]+w[y*N+l]+w[y*N+r])*.2f+w[y*N+x]*.2f,c=(float)q[y*N+x];z[y*N+x]=std::clamp(s,c-.5f,c+.5f);}}}
  float mn=1e9f,mx=-1e9f;for(float v:z){mn=std::min(mn,v);mx=std::max(mx,v);}const float sc=std::max(mx-mn,1e-3f)/65535;hdr[0]=(float)(((double)lo+mn)*step);hdr[1]=sc*step;h.resize(N*N);for(int i=0;i<N*N;i++)h[i]=(uint16_t)std::clamp((int)lrintf((z[i]-mn)/sc),0,65535);
  if(wa){if(!unlz(&b[HEAD+la],lc,t.data(),N*N*4))return false;at.resize(N*N*4);for(int y=0;y<N;y++)for(int x=0;x<N;x++){const int i=y*N+x;q[i]=(uint8_t)(t[i]+guess(q.data(),x,y));at[i*4]=(uint8_t)std::min(255,q[i]*cs);}for(int c=1;c<4;c++)for(int i=0;i<N*N;i++)at[i*4+c]=t[c*N*N+i];}return true;}
// ---- buildings, lights
Bytes packRecords(const uint8_t*head,size_t nh,const uint8_t*rec,size_t size,size_t n){Bytes t(size*n);for(size_t k=0;k<size;k++)for(size_t i=0;i<n;i++)t[k*n+i]=rec[i*size+k];const Bytes z=n?lz(t):Bytes{};Bytes o(head,head+nh);put32(o,(uint32_t)n);o.insert(o.end(),z.begin(),z.end());return o;}
bool records(const uint8_t*b,size_t nb,size_t nh,size_t size,uint8_t*head,Bytes&rec){if(nb<nh+4)return false;memcpy(head,b,nh);const size_t n=get32(b+nh);if(n>(1u<<28)/size)return false;rec.resize(n*size);if(!n)return true;Bytes t(n*size);if(!unlz(b+nh+4,nb-nh-4,t.data(),t.size()))return false;for(size_t k=0;k<size;k++){const uint8_t*q=&t[k*n];uint8_t*p=&rec[k];for(size_t i=0;i<n;i++)p[i*size]=q[i];}return true;}
}
