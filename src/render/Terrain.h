#pragma once
#include <atomic>
#include <dispatch/dispatch.h>
#include <unordered_set>
#include "Common.h"
#include <thread>
#include <mutex>
#include <condition_variable>
#include <atomic>
#include <list>
#include <queue>
struct TileKey{uint64_t k;static uint64_t mk(int typ,int L,uint32_t x,uint32_t y){return ((uint64_t)typ<<62)|((uint64_t)L<<56)|((uint64_t)x<<28)|y;}};
struct TileLoc{uint32_t file;uint32_t size;uint64_t off;};
struct TileSlot{int slot=-1;uint32_t lastUse=0;int state=0;/*0 none 1 queued 2 ready*/float base=0,scale=0,hmin=0,hmax=0;};
class TileStore{ public: // index of baked tiles + raw reads
    bool open(const std::string&dir);bool has(int typ,int L,uint32_t x,uint32_t y)const{return idx.count(TileKey::mk(typ,L,x,y))>0;}
    bool read(int typ,int L,uint32_t x,uint32_t y,std::vector<uint8_t>&out)const;static bool decodeGeo(const std::vector<uint8_t>&in,float hdr[4],std::vector<uint16_t>&h,std::vector<uint8_t>&attr,bool wantAttr);size_t count()const{return idx.size();}
    std::unordered_map<uint64_t,TileLoc> idx;std::vector<std::string> files;mutable std::vector<int> fds;mutable std::mutex mx;std::string dir;std::unordered_set<uint64_t> aptAt;/*tiles of every level with an airport in them (it has the finest photos)*/std::unordered_map<uint64_t,float> peak;/*light scenery: highest point of level 4 ground tiles that were left out*/bool airport(int L,uint32_t x,uint32_t y)const{return aptAt.count(TileKey::mk(0,L,x,y))>0;}
    struct Deck{float x0,y0,x1,y1,hw,clr;};std::vector<Deck> deck;std::unordered_map<uint64_t,std::vector<uint32_t>> deckAt;/*bridge decks by level 5 tile*/void clearDecks(int L,uint32_t x,uint32_t y,std::vector<uint8_t>&attr)const;/*no trees through bridges*/ };
struct HeightQuery{ // CPU terrain for physics & cameras (own small cache; a tile that is missing is read at once, which takes a few ms, so ask for it ahead of time with want())
    explicit HeightQuery(const TileStore&s):st(s){} ~HeightQuery(){quit=true;dispatch_sync(q,^{});} void want(double e,double n,int L=3);/*read in the background*/ struct T{float base,scale;std::vector<uint16_t> h;std::vector<uint8_t> a;uint64_t use;};
    bool sample(double e,double n,double&z,double nrm[3],float attr[4],int finest=3/*51.2 m*2^level a tile, .2 m*2^level a point*/);const TileStore&st;std::unordered_map<uint64_t,T> c;uint64_t tick=0;std::mutex mx;private:bool fetch(int L,uint32_t x,uint32_t y,T&)const;std::unordered_map<uint64_t,T>::iterator put(uint64_t k,T&&);std::unordered_set<uint64_t> coming;std::atomic<bool> quit{false};dispatch_queue_t q=dispatch_queue_create("heights",dispatch_queue_attr_make_with_qos_class(DISPATCH_QUEUE_SERIAL,QOS_CLASS_UTILITY,0)); };
class Terrain{ public:
    static constexpr int NIMG=2048*2, NGEO=2048;               // cache slots (img split over two arrays)
    Terrain(Ctx&,const std::string&worldDir);~Terrain();
    void update(double3 cam,const float4 planes[5],uint32_t frame,float detail);   // select nodes, request tiles
    void drawGBuffer(id<MTLRenderCommandEncoder>,id<MTLBuffer> frameBuf,size_t off,id<MTLTexture> dc,id<MTLTexture> dn,id<MTLBuffer> dmean);
    std::vector<TerrainInst> vis,clipNodes; TileStore store; HeightQuery hq; id<MTLTexture> img=nil,geoH=nil,geoA=nil; int pending=0; 
    struct Ready{int L;uint32_t x,y;}; 
  static constexpr float kGeoFull=256.f/(259*8);/*geoUV.z of a tile that has its own height map (they lie 8 x 8 in one sheet); half of it: from the level above, and so on*/
    bool geoSlot(int L,uint32_t x,uint32_t y,TerrainInst&t,int ph=0/*coarsest photo level that will do*/);   // fills geo+img fields for a node from best available ancestors
    std::vector<float> rel;id<MTLTexture> relT=nil;void buildRelief();double reliefAt(double e,double n)const;/*terrain height averaged over about 15 km, for the weather*/double cloudLift(double e,double n,double base,double cover)const{double x=reliefAt(e,n)+1000-base,k=1-.55*std::min(1.0,std::max(0.0,(cover-.75)/.2));return k*(x>400?x:x<-400?0:(x+400)*(x+400)/1600);}
    double reliefMax(double3 cam,double r,double base)const;/*largest cloud lift within r*/
    float distToBox(double3 cam,double ox,double oy,double s,float lo,float hi)const; size_t instCount=0,nFine=0;/*the first nFine nodes need every grid point*/float nearest=0;/*distance to the nearest land*/ id<MTLBuffer> instB[3]; int ib=0;
private:
    Ctx&c;void rec(int L,uint32_t x,uint32_t y,double3 cam,const float4 pl[5],bool inside,float detail,bool drawOnly);TileSlot*find(int typ,int L,uint32_t x,uint32_t y);void request(int typ,int L,uint32_t x,uint32_t y,float prio);void worker();int alloc(int typ);
    std::unordered_map<uint64_t,TileSlot> slots[2];std::vector<uint64_t> owner[2];std::vector<int> freeS[2];uint32_t fr=0;
    struct Job{float prio;uint64_t key;int typ,L;uint32_t x,y;int slot;bool operator<(const Job&o)const{return prio<o.prio;}};struct Done{uint64_t key;int typ;float hdr[4];bool ok;};
    std::vector<Job> want;std::priority_queue<Job> jobs;std::vector<Done> done;std::mutex mx;std::condition_variable cv;std::vector<std::thread> th;std::atomic<bool> quit{false};id<MTLBuffer> grid,gidx,gidx2;uint32_t nIdx=0,nIdx2=0;id<MTLRenderPipelineState> ps;id<MTLDepthStencilState> ds;
};
