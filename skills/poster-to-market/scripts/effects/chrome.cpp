// g++ -std=c++17 -Ofast -march=native -fopenmp chrome.cpp -lz -o chrome
// ./chrome                => still.png + violet.png
// mkdir -p frames && ./chrome 0 240 4   => frames numbered 0000..0239, four concurrent threads
#include <cmath>
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <zlib.h>
#include <omp.h>
using namespace std;
constexpr int W=1080,H=1350,S=2,A=W*S,B=H*S;
constexpr float tau=6.2831853f;
using byte_t=unsigned char;
struct V{
 float x,y,z;
 V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
 V operator*(float a)const{return{x*a,y*a,z*a};}
 float dot(V b)const{return x*b.x+y*b.y+z*b.z;}
 V cross(V b)const{return{y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
 V unit()const{return *this*(1/sqrtf(dot(*this)+1e-15f));}
};
float sat(float a){return clamp(a,0.f,1.f);}
float fade(float l,float h,float v){float t=sat((v-l)/(h-l));return t*t*(3-2*t);}
V mix(V a,V b,float w){return a+(b-a)*w;}
void putint(FILE*f,unsigned v){v=__builtin_bswap32(v);fwrite(&v,4,1,f);}
void chunk(FILE*f,const char*name,byte_t*data,int n){
 putint(f,n);fwrite(name,1,4,f);if(n)fwrite(data,1,n,f);
 unsigned c=crc32(0,(Bytef*)name,4);putint(f,n?crc32(c,data,n):c);
}
void png(const char*file,vector<byte_t>&raw){
 FILE*f=fopen(file,"wb");if(!f)abort();
 fwrite("\211PNG\r\n\032\n",1,8,f);
 byte_t head[]={0,0,W>>8,W&255,0,0,H>>8,H&255,8,6,0,0,0};
 chunk(f,"IHDR",head,13);
 vector<byte_t> delta(raw.size());
 for(int y=0;y<H;y++){
  int p=y*(W*4+1);delta[p]=1;
  for(int i=1;i<=W*4;i++)delta[p+i]=raw[p+i]-(i>4?raw[p+i-4]:0);
 }
 unsigned long len=compressBound(raw.size());vector<byte_t> buf(len);
 compress2(buf.data(),&len,delta.data(),raw.size(),1);
 chunk(f,"IDAT",buf.data(),len);chunk(f,"IEND",nullptr,0);fclose(f);
}
struct Vertex{V pos,n;};
struct Pixel{float z;V n;};
struct Knot{V p;float r;};
Knot path[]={
 {{1470,530,-90},60},{{1200,417,-42},78},{{933,391,2},72},
 {{782,433,56},66},{{746,525,78},63},{{845,614,68},65},
 {{979,663,28},72},{{1061,733,7},73},{{1035,836,-26},74},
 {{882,871,-62},76},{{618,740,-79},79},{{373,663,-40},78},
 {{154,685,10},79},{{46,799,40},78},{{78,982,109},84},
 {{199,1084,142},80},{{381,1148,128},69},{{444,1274,93},68},
 {{353,1486,37},84},{{173,1660,0},81}};
constexpr int countP=sizeof(path)/sizeof(*path);
struct Render{
 float phase,s,c;
 vector<Pixel> data;
 Knot ctrl[countP];
 Render(int f):phase(f*tau/240),s(sinf(phase)),c(cosf(phase)),data(A*B){
  for(int i=0;i<countP;i++){
   ctrl[i]=path[i];
   if(i>0&&i<countP-1)ctrl[i].p=ctrl[i].p+(path[i].p*2-path[i+1].p-path[i-1].p)*.12f;
   ctrl[i].p=ctrl[i].p+V{12*sinf(phase+i*.76f),11*cosf(phase+i*.63f),18*sinf(phase+i*.91f)};
   ctrl[i].r+=2.7f*cosf(phase+i*.75f);
  }
 }
 Knot curve(float x){
  int i=min(int(x),countP-3);float t=x-i,t2=t*t,t3=t*t2;
  float b[]={(1-3*t+3*t2-t3)/6,(4-6*t2+3*t3)/6,(1+3*t+3*t2-3*t3)/6,t3/6};
  Knot p={};for(int k=0;k<4;k++){p.p=p.p+ctrl[i+k].p*b[k];p.r+=ctrl[i+k].r*b[k];}
  return p;
 }
 void triangle(Vertex a,Vertex b,Vertex d){
  V o=a.pos,l=b.pos-o,r=d.pos-o;
  float det=l.x*r.y-r.x*l.y;
  if(det<=1e-6f)return;
  int x0=max(0,int(min({o.x,b.pos.x,d.pos.x}))),x1=min(A-1,int(max({o.x,b.pos.x,d.pos.x})));
  int y0=max(0,int(min({o.y,b.pos.y,d.pos.y}))),y1=min(B-1,int(max({o.y,b.pos.y,d.pos.y})));
  float f=1/det;
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
   float dx=x+.5f-o.x,dy=y+.5f-o.y;
   float u=(dx*r.y-dy*r.x)*f,v=(dy*l.x-dx*l.y)*f;
   if(u>=-1e-5f&&v>=-1e-5f&&u+v<=1.00001f){
    float z=o.z+l.z*u+r.z*v;
    Pixel& pix=data[y*A+x];if(pix.z<z)pix={z,a.n*(1-u-v)+b.n*u+d.n*v};
   }
  }
 }
 void mesh(){
  constexpr int N=128,M=(countP-3)*72;
  Vertex buf[2][N+1];
  for(int j=0;j<=M;j++){
   float t=1.f*j/72;Knot p=curve(t),a=curve(t-.001f),b=curve(t+.001f);
   V axis=(b.p-a.p).unit(),side=axis.cross({0,0,1}).unit(),up=axis.cross(side);
   float dr=(b.r-a.r)/(b.p-a.p).dot(axis);
   auto q=buf[j%2],v=buf[1-j%2];
   for(int k=0;k<=N;k++){
    float w=(k%N)*tau/N;
    V n=side*cosf(w)+up*sinf(w);
    q[k]={(p.p+n*p.r)*S+V{0,0,1000},(n-axis*dr).unit()};
    if(j&&k){
     triangle(v[k-1],v[k],q[k]);
     triangle(v[k-1],q[k],q[k-1]);
    }
   }
  }
 }
 V shade(V n,float px,float py,float z){
  n=n.unit();V r=n*(2*n.z)-V{0,0,1};
  float x=r.x,y=r.y,h=r.z;
  float u=.76f*(py/H-.5f),v=.63f*(px/W-.5f);
  float level=-.8f*y+.31f*x+.13f*h+(.15f*s-.12f)*h*x+.18f*s*x-.12f*c*h-u*.8f+v*.41f+.14f*x*x-.11f;
  V dark{10,10,26},white{255,255,255},ice{199,219,255},blue{66,37,245},lime{211,255,52};
  V col=mix({13,7,43},{105,69,255},sat(-.22f-level*.94f));
  col=mix(col,{22,16,68},fade(-.7f,-.85f,level));
  col=mix(col,{123,107,254},fade(-.52f,-.31f,level));
  col=mix(col,{236,238,255},fade(-.35f,-.245f,level));
  col=mix(col,{19,18,34},fade(-.241f,-.23f,level));
  col=mix(col,{84,86,112},fade(-.22f,-.12f,level));
  col=mix(col,dark,fade(-.121f,-.075f,level));
  col=mix(col,ice,fade(-.025f,.021f,level));
  col=mix(col,white,fade(.021f,.09f,level));
  col=mix(col,{125,129,151},fade(.13f,.39f,level));
  col=mix(col,{39,39,61},fade(.39f,.6f,level));
  col=mix(col,{239,246,255},fade(.592f,.616f,level));
  col=mix(col,{156,157,178},fade(.631f,.88f,level));
  float pane=.85f*x+.25f*y-.49f*h+v*.45f+u*.18f+.12f*c;
  float rim=fade(.54f,.56f,pane);
  col=mix(col,mix({6,5,14},{141,144,171},fade(.6f,1.1f,pane)),rim*.89f);
  col=mix(col,white,fade(.48f,.51f,pane)*fade(.545f,.53f,pane));
  col=mix(col,ice,fade(-.39f,-.71f,pane)*.68f);
  col=mix(col,{30,26,56},fade(-.69f,-.735f,pane));
  col=mix(col,white,fade(-.74f,-1.06f,pane));
  float strip=.17f*x+.51f*y+.78f*h+v*.48f+.2f*u+.13f*s;
  col=mix(col,white,fade(.764f,.789f,strip)*fade(.89f,.842f,strip)*.86f);
  float line=level+.43f-.12f*pane-.06f*s;
  col=mix(col,lime,fade(-.088f,-.072f,line)*fade(.046f,.015f,line)*fade(-.4f,.22f,pane));
  col=mix(col,blue,fade(-.48f,-.84f,h)*.78f);
  col=mix(col,ice,fade(-.81f,-.934f,h)*.96f);
  col=mix(col,dark,fade(-.935f,-.983f,h));
  col=mix(col,blue,fade(-.985f,-1.f,h));
  return col;
 }
 void out(const char*file,bool preview){
  mesh();vector<byte_t> out((W*4+1)*H);
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){
   V col{};int count=0;
   for(int dy=0;dy<S;dy++)for(int dx=0;dx<S;dx++){
    Pixel& p=data[(y*S+dy)*A+x*S+dx];if(p.z>0){col=col+shade(p.n,x,y,p.z);count++;}
   }
   if(!count)continue;
   col=col*(1.f/count);
   auto b=&out[(W*4+1)*y+4*x+1];
   b[0]=col.x+.5f;b[1]=col.y+.5f;b[2]=col.z+.5f;b[3]=count*255/(S*S);
  }
  png(file,out);
  if(preview){
   for(int y=0;y<H;y++)for(int x=0;x<W;x++){
    auto b=&out[(W*4+1)*y+4*x+1];
    V rgb=mix({67,40,236},{float(b[0]),float(b[1]),float(b[2])},b[3]/255.f);
    b[0]=rgb.x;b[1]=rgb.y;b[2]=rgb.z;b[3]=255;
   }
   png("violet.png",out);
  }
 }
};
int main(int argc,char**argv){
 if(argc==1){Render(0).out("still.png",true);return 0;}
 omp_set_num_threads(argc>3?atoi(argv[3]):3);
 int start=atoi(argv[1]),end=argc>2?atoi(argv[2]):start+1;
 #pragma omp parallel for schedule(dynamic)
 for(int i=start;i<end;i++){
  char name[100];sprintf(name,"frames/%04d.png",i);Render(i).out(name,false);
 }
}
