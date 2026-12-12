#include <cmath>
#include <algorithm>
using namespace std;
constexpr int W=420,H=620;
inline float smooth(float k) {k=clamp(k,0.f,1.f);return k*k*(3-2*k);}
extern "C" void mist(float* dst, float t){
for(int n=0;n<4;n++){
float speed=225+10*n, m=n*8.107f;
for(int j=0;j<H*2+100;j++) {
 float h=.5f*j, u=h/speed, s=h-speed*t, q=s*.0071f+m, e=smooth(h/230), a=smooth(h/440);
 float common=(11+32*e)*sinf(.011*h-1.77*t+.56*sinf(.017*h-3.24*t))+21*a*sinf(.023*h-4.5*t+1);
 float x0=210+common+(n-1.5f)*(18+4*e)+(9+13*e)*sinf(1.38*q+.51*t)+5*cosf(.021*s+m+1.2*t);
 float size=(.12f+.88f*smooth(h/180)), shape=sin(.019f*s+1.2*m+t)*.55f+.7f;
 float amp= (.3f+.7f*shape)*(.7f+.3f*sinf(q*.7f-m+1.2f))*smooth(h/48)*smooth((617-h)/323)*expf(-h*.0021f);
 for(int k=-64;k<=64;k++){
  float z=k/64.f;
  float p= .013f*s+1.13f*t +z*1.6f+m+u*.33f;
  float b= .023f*s+1.52f*t-2.75f*z+.43f*m;
  float c= .035f*s+1.64f*t+3.7f*z+2.13f*m;
  float curl=p+.62f*cosf(b)+.28f*sinf(c);
  float eddy=b+.9f*cosf(c)+.2f*sinf(.051f*s+z*6+m+2.8f*t);
  float sw=.064*s+2.18*t+5*z+.65*m+.55*sinf(eddy);
  float x=x0+z*(17+19*a)+size*(20*sinf(curl)+10*cosf(eddy)+4*sinf(c+.4f*sinf(sw))+2.6f*cosf(sw));
  float y=H-h+size*(24*cosf(curl)+12*sinf(eddy)-4*cosf(c+.4f*sinf(sw))+2.2f*sinf(sw));
  int ix=int(x),iy=int(y);
  if(ix<0||ix>=W-1||iy<0||iy>=H-1)continue;
  float v=amp*(1-z*z)*(1-z*z)*(.75+.25*cosf(2.13f*sw+z*3));
  float fx=x-ix,fy=y-iy;auto pt=dst+W*iy+ix;
  pt[0]+=v*(1-fx)*(1-fy);pt[1]+=v*fx*(1-fy);pt[W]+=v*(1-fx)*fy;pt[W+1]+=v*fx*fy;
 }
}
}
}
