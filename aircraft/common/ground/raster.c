// Tiny depth/ID rasteriser (CPU). cc -O3 -shared -fPIC raster.c -o raster.dylib    t: n*3*3 floats already in view space (x,y pixels, z depth: larger = nearer)
void raster(const float* t,int n,int w,int h,float* z,int* id){
  for(int k=0;k<n;k++){ const float* a=t+k*9; float ax=a[0],ay=a[1],az=a[2],bx=a[3],by=a[4],bz=a[5],cx=a[6],cy=a[7],cz=a[8]; float A=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax); if(A>-1e-9f&&A<1e-9f) continue;
    float x0=ax<bx?ax:bx,x1=ax>bx?ax:bx,y0=ay<by?ay:by,y1=ay>by?ay:by; if(cx<x0)x0=cx; if(cx>x1)x1=cx; if(cy<y0)y0=cy; if(cy>y1)y1=cy;
    int X0=(int)x0,X1=(int)x1+1,Y0=(int)y0,Y1=(int)y1+1; if(X0<0)X0=0; if(Y0<0)Y0=0; if(X1>w)X1=w; if(Y1>h)Y1=h;
    for(int y=Y0;y<Y1;y++) for(int x=X0;x<X1;x++){ float px=x+.5f,py=y+.5f; float u=((bx-px)*(cy-py)-(by-py)*(cx-px))/A,v=((cx-px)*(ay-py)-(cy-py)*(ax-px))/A,q=1-u-v; if(u<0||v<0||q<0) continue; float d=u*az+v*bz+q*cz; int i=y*w+x; if(d>z[i]){ z[i]=d; id[i]=k; } } } }
