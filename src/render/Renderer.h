#pragma once
#include <array>
#include <memory>
#include <mutex>
#include "Scenery.h"
#include "Model.h"
#include "Props.h"
struct StormGfx{double x,y;float R,base,top,body,anvil,rain;};
struct Weather{struct{double x=0,y=0,hx=0,hy=1,L=0,W=0,z0=0,z1=0,k=0,kCam=0,light=1;}ash;/*volcanic ash cloud: k = extinction 1/m, 0 none*/std::vector<StormGfx> cells;float stormBase=1300;simd_double3 flashAt={0,0,0};float cover=.38f,base=1900,top=3300,density=1,cirrus=.45f,haze=1,fog=0,fogH=.35f,precip=0,wet=0,snowLine=9000,storm=0,lightning=0;double windE=2,windN=1;simd_float4 season={0,0,0,0};};
struct Camera{double3 pos;double3 r,u,f;double fovY=.9;bool interior=false;};
struct Knob{float x,y,w,h,r;simd_float4 c;};/*a rounded box over the picture: middle, size and corner in points of the interface; colour with its strength*/
struct SceneIn{id<MTLTexture> hudTex=nil;/*head-up display over the whole picture (view without a cockpit): 44 degrees wide, boresight at 42 % of its height*/float hudGain=1;std::vector<Knob> knobs;std::function<void(id<MTLCommandBuffer>,id<MTLTexture>)> grab;/*gets the finished picture without the interface; that is laid over it afterwards*/float uiPt=2;/*picture points per point of the interface*/Camera cam;Camera ext[3];int extOn=0;std::vector<std::array<double,4>> runways;/*ends of the nearest runways, world metres*//*external cameras in use: bit 0 fin, bit 1 belly*/AircraftModel*ac=nullptr;double3 acPos;simd_double3x3 acRot;bool drawAircraft=true;bool drawInterior=true;Weather wx;double time=0,dt=0;float hour=12;/*local clock, for the road traffic*/double3 sunDir,moonDir;float moonPhase=1;std::vector<LightGPU> lights;/*pos cam-relative*/std::vector<PointLight> sprites;std::vector<Vapor> vapor;struct Other{int id;double3 pos;simd_double3x3 rot;const AircraftModel::Pose*pose=nullptr;bool shadow=false;bool moves=false;/*throws a shadow and is not parked*/};std::vector<Other> traffic;/*other aircraft, drawn with the outside model of ac*/std::vector<Scar> scars;simd_float4 crack={0,0,0,0};bool heat=false;double3 rainOff,rainVel;float scour=0,elmo=0;/*sandblasted glass, St. Elmo's fire*/float clearing=0;/*metres around a wreck on the ground without trees*/float rainAir=0,rainGlass=0,fogGlass=0,airspeed=0;bool snowing=false;struct{double3 pivot,axis,tip;float swing=0,phase=0,period=1,on=0,r0=0,r1=0,shed=0;/*rain repellent on the pane*/}wip[2];float cabin=0,edr=1,gdim=0,red=0;id<MTLTexture> ui=nil;const PropertyBus*bus=nullptr;float exposureBias=0;bool cut=false;};
struct GpuTimes{double gpuMs=0;};
class Renderer{ public:
    Renderer(Ctx&,const std::string&world);
    void resize(int outW,int outH,float scale,int uiW,int uiH);
    void render(id<MTLCommandBuffer>,id<MTLTexture> target,const SceneIn&);
    Terrain terrain;Scenery scenery;Props props;int rw=0,rh=0,ow=0,oh=0;float detail=3.0f;float exposure=2.5f;bool freezeExposure=false;double gpuMs=0;bool lightClouds=false;/*longer steps through the clouds: tablet, and the cool setting of the computer*/float calm=0;/*how much of the distant scenery the upscaler keeps although the newest sample missed it (taau.metal); 0 on the tablet*/id<MTLTexture> outTex=nil;int dbg=0;bool taa=true;void debugPrint();float wxCover=-1;
    /*latest pictures of the external cameras, RGBA 640 x 400*/std::shared_ptr<const std::vector<uint8_t>> camPic[3];std::mutex camMx;static constexpr int CW=640,CH=400;
private: Ctx&c;AircraftModel::Cull cull{};void external(id<MTLCommandBuffer>,const SceneIn&,const Frame&,const simd_float4x4&M,bool hasAc);struct ExtCam{id<MTLTexture> depth,g[4],rt[3],rtR,rtG,ao,cl,cld,lit;id<MTLBuffer> fb[3],fg[3],lb[3],pic[3],st[3];float exp[3]={1,1,1};bool have[3]={false,false,false};int next=0;uint32_t seen[3]={0,0,0};}xc;id<MTLBuffer> fb[3],lb[3],hist[3],shB[3],mb[3][2],mbS[3];int k=0;uint32_t fr=0,warm=0;float wb[3]={1,1,1};
    id<MTLTexture> trans,ms,skyv,aS,aT,env,envArr,noiseB,noiseD,noiseW,weather,cshadow,cshBack,clipH,clipA,shBack,shFront,csm,dcol,dnrm;id<MTLBuffer> dmean;bool noiseDone=false;
    id<MTLTexture> depth,g0,g1,g2,g3,rtI,rtR,rtG,rtN[2],rrH[2],rtH[2],rtT[2],pdepth,ao,cl,cld,clH[2],lit,bloom[8],bloomU[8];id<MTLTexture> hisT[2];int hisI=0;float preEPrev=0;
    Clip clip[NCLIP],shClip[NCLIP];double3 clipC[NCLIP],shC[NCLIP];bool clipOk[NCLIP]={},shOk[NCLIP]={};struct{int level=-1;uint32_t y=0;double3 c;simd_float4 sun;}job;int jobNext=1;
    /*what the ground maps, sun horizons and sky tables were last made from: they are only redone when that changed*/uint64_t clipHave[NCLIP]={};uint32_t clipVer[NCLIP]={},shVer[NCLIP]={},jobVer=0;simd_float4 shSun[NCLIP];std::vector<TerrainInst> clipLast;double3 clipLastC;bool clipDirty[NCLIP]={};double3 cshPos={0,0,0},cshNext={0,0,0};simd_double2 cshW={0,0},cshNextW={0,0};uint32_t cshY=0;simd_float3 cshWx={0,0,0};uint32_t cascAt[NCASC]={};float skM[3]={-1,-1,-1},skV[9]={};
    id<MTLBuffer> clipInst[3];
    struct Casc{double3 cen;simd_double3 r,u,s;float rad=0;float zr=0;bool ok=false;}casc[NCASC];double3 prevCam;simd_double3 pr,pu,pf;float4x4 prevVP;simd_float4x4 prevM;simd_float2 prevJ;simd_double2 wind={0,0};float sh[9][4]={};bool shInit=false;float preE=2.5f;
    id<MTLRenderPipelineState> psM,psG,psHud,psHudV,psScreen,psClip,psPost,psMsh,psV,psR;id<MTLTexture> litC;id<MTLBuffer> vb_[3];id<MTLDepthStencilState> dsW,dsR;
    void drawModel(id<MTLRenderCommandEncoder>,const SceneIn&,bool interior,bool transp,int slot,const simd_float4x4&M,const simd_float4x4*Mprev=nullptr,const AircraftModel::Pose*po=nullptr);std::unordered_map<int,simd_float4x4> prevT;
};
void sunMoon(double jd,double latDeg,double lonDeg,double3&sunENU,double3&moonENU,float&phase);
