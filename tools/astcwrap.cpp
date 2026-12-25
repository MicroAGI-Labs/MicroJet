#include "../third_party/astc-encoder/Source/astcenc.h"
#include <cstdint>
#include <cstdlib>
static thread_local astcenc_context* C[2][13]; 
extern "C" long astc_size(int w,int h,int b){ return (long)((w+b-1)/b)*((h+b-1)/b)*16; }
extern "C" int astc_enc(const uint8_t* rgba,int w,int h,int b,int srgb,float q,uint8_t* out){
  auto& c=C[srgb][b]; if(!c){ astcenc_config cfg{}; if(astcenc_config_init(srgb?ASTCENC_PRF_LDR_SRGB:ASTCENC_PRF_LDR,b,b,1,q,0,&cfg)) return 1; if(astcenc_context_alloc(&cfg,1,&c,nullptr)) return 2; }
  void* d=(void*)rgba; astcenc_image im{}; im.dim_x=w;im.dim_y=h;im.dim_z=1;im.data_type=ASTCENC_TYPE_U8;im.data=&d; im.row_stride=0;
  astcenc_swizzle s{ASTCENC_SWZ_R,ASTCENC_SWZ_G,ASTCENC_SWZ_B,ASTCENC_SWZ_A};
  int e=astcenc_compress_image(c,&im,&s,out,astc_size(w,h,b),0); astcenc_compress_reset(c); return e; }
extern "C" int astc_dec(const uint8_t* in,int w,int h,int b,int srgb,uint8_t* rgba){
  static thread_local astcenc_context* D[2][13]; auto& c=D[srgb][b]; if(!c){ astcenc_config cfg{}; if(astcenc_config_init(srgb?ASTCENC_PRF_LDR_SRGB:ASTCENC_PRF_LDR,b,b,1,60,ASTCENC_FLG_DECOMPRESS_ONLY,&cfg)) return 1; if(astcenc_context_alloc(&cfg,1,&c,nullptr)) return 2; }
  void* d=rgba; astcenc_image im{}; im.dim_x=w;im.dim_y=h;im.dim_z=1;im.data_type=ASTCENC_TYPE_U8;im.data=&d; im.row_stride=0;
  astcenc_swizzle s{ASTCENC_SWZ_R,ASTCENC_SWZ_G,ASTCENC_SWZ_B,ASTCENC_SWZ_A}; int e=astcenc_decompress_image(c,in,astc_size(w,h,b),&im,&s,0); astcenc_decompress_reset(c); return e; }
