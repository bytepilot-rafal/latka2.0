// Dzienne niebo z cumulusami liczone promień po promieniu. Wejście: czyste niebo (float32 RGB, W x H, górna półkula, wiersz 0 = horyzont),
// wyjście: to samo z chmurami. Azymut: kolumna W/2 = północ, dalej na wschód. gcc -O3 -march=native -fopenmp niebo.c -lm -o niebo
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define N 128
static float A[N][N][N], B[N][N][N];
static unsigned hs(int x,int y,int z,int s){ unsigned h = x*374761393u+y*668265263u+z*2147483647u*3u+s*1274126177u; h = (h^(h>>13))*1274126177u; h ^= h>>16; h = (h^(h>>13))*2654435761u; return h^(h>>15); }
static float r1(int x,int y,int z,int s){ return (hs(x,y,z,s)&0xffffff)/16777216.f; }
static float gr(int x,int y,int z,int s,float fx,float fy,float fz){ float a = r1(x,y,z,s)*6.2831853f, b = r1(x,y,z,s+7)*2-1, q = sqrtf(1-b*b); return cosf(a)*q*fx+sinf(a)*q*fy+b*fz; }
static float fad(float t){ return t*t*t*(t*(t*6-15)+10); }
static float perl(float x,float y,float z,int p,int s){ int i=floorf(x),j=floorf(y),k=floorf(z); float u=x-i,v=y-j,w=z-k,U=fad(u),V=fad(v),W=fad(w),r=0; for(int a=0;a<2;a++)for(int b=0;b<2;b++)for(int c=0;c<2;c++) r += (a?U:1-U)*(b?V:1-V)*(c?W:1-W)*gr(((i+a)%p+p)%p,((j+b)%p+p)%p,((k+c)%p+p)%p,s,u-a,v-b,w-c); return r; }
static float worl(float x,float y,float z,int p,int s){ int i=floorf(x),j=floorf(y),k=floorf(z); float m=9; for(int a=-1;a<2;a++)for(int b=-1;b<2;b++)for(int c=-1;c<2;c++){ int X=((i+a)%p+p)%p,Y=((j+b)%p+p)%p,Z=((k+c)%p+p)%p; float dx=i+a+r1(X,Y,Z,s)-x,dy=j+b+r1(X,Y,Z,s+1)-y,dz=k+c+r1(X,Y,Z,s+2)-z,d=dx*dx+dy*dy+dz*dz; if(d<m)m=d; } return 1-fminf(1,sqrtf(m)); }
static float sam(float T[N][N][N],float x,float y,float z){ x=(x-floorf(x))*N; y=(y-floorf(y))*N; z=(z-floorf(z))*N; int i=x,j=y,k=z; float u=x-i,v=y-j,w=z-k; i&=N-1;j&=N-1;k&=N-1; int I=(i+1)&(N-1),J=(j+1)&(N-1),K=(k+1)&(N-1);
  #define L(a,b,t) ((a)+((b)-(a))*(t))
  return L(L(L(T[i][j][k],T[I][j][k],u),L(T[i][J][k],T[I][J][k],u),v),L(L(T[i][j][K],T[I][j][K],u),L(T[i][J][K],T[I][J][K],u),v),w); }
static float ss(float a,float b,float x){ x=(x-a)/(b-a); x=x<0?0:x>1?1:x; return x*x*(3-2*x); }
static const float Z0=1100, Z1=2700; static float KR=.52f, OX=0, OY=0;
static float gest(float x,float y,float z,int dokl){ x+=OX; y+=OY; float h=(z-Z0)/(Z1-Z0); if(h<=0||h>=1) return 0;
  float pk = sam(A,x/14000+.13f,y/14000+.37f,.31f)*.65f+sam(A,x/5200+.6f,y/5200+.2f,.77f)*.35f; // gdzie w ogóle rosną chmury
  float wys = .16f+.95f*ss(.45f,.80f,pk);  float prof = ss(0,.07f,h)*ss(wys,wys*.35f,h);
  float b = sam(A,x/3600,y/3600,z/3600), cov = ss(.44f,.74f,pk);
  float d = b*prof-(1-cov*KR*1.25f)*.62f; if(d<=0) return 0; 
  if(dokl){ float e = sam(B,x/1150,y/1150,z/1150+.4f)*.50f+sam(B,x/370,y/370,z/370)*.31f+sam(B,x/130,y/130,z/130)*.19f; float k = h<.18f?1-e:e; d -= (1-k)*.26f*(1-.60f*ss(.0f,.38f,d)); } return d>0?fminf(d*3.2f,1):0; }
static float hg(float c,float g){ return (1-g*g)/powf(1+g*g-2*g*c,1.5f)*.0795775f; }
int main(int n,char**a){ int W=atoi(a[3]),H=atoi(a[4]); float S[3]={atof(a[5]),atof(a[6]),atof(a[7])}; if(n>8) KR=atof(a[8]); if(n>10){ OX=atof(a[9]); OY=atof(a[10]); } float *I=malloc(W*H*12L); FILE*f=fopen(a[1],"rb"); if(!f||fread(I,12,(long)W*H,f)!=(size_t)W*H) return 1; fclose(f);
  #pragma omp parallel for schedule(dynamic)
  for(int i=0;i<N;i++)for(int j=0;j<N;j++)for(int k=0;k<N;k++){ float x=i/(float)N,y=j/(float)N,z=k/(float)N; float p=0,am=1,q=4; for(int o=0;o<4;o++){ p+=perl(x*q,y*q,z*q,q,o*31)*am; am*=.5f; q*=2; } p=p*.62f+.5f; float w=worl(x*4,y*4,z*4,4,201)*.625f+worl(x*8,y*8,z*8,8,202)*.25f+worl(x*16,y*16,z*16,16,203)*.125f; float r=(p-(w-1)*1.f)/(1-(w-1)*1.f); r = p+(w-.45f)*.55f; A[i][j][k]=r<0?0:r>1?1:r; float e=worl(x*6,y*6,z*6,6,301)*.55f+worl(x*12,y*12,z*12,12,302)*.3f+worl(x*24,y*24,z*24,24,303)*.15f; B[i][j][k]=e; }
  const float SL[3]={5.2f,4.75f,4.15f}, SIG=.030f; float zen[3]={0,0,0}; for(int i=0;i<W;i++)for(int c=0;c<3;c++) zen[c]+=I[((long)(H*.6)*W+i)*3+c]/W;
  #pragma omp parallel for schedule(dynamic,4)
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){ float el=(j+.5f)/H*1.5707963f, az=((i+.5f)/W-.5f)*6.2831853f, D[3]={sinf(az)*cosf(el),cosf(az)*cosf(el),sinf(el)}; float *o=I+((long)j*W+i)*3; if(D[2]<.012f) continue;
    float R=6371000.f, b=R*D[2], t0=-b+sqrtf(b*b+2*R*Z0+Z0*Z0), t1=-b+sqrtf(b*b+2*R*Z1+Z1*Z1); if(t0>70000) continue; float c_=D[0]*S[0]+D[1]*S[1]+D[2]*S[2]; float ph=hg(c_,.62f)*.55f+hg(c_,-.15f)*.45f; ph=ph*3.4f+.18f;
    int M=t1-t0>6000?170:120; float dt=(t1-t0)/M, tr=1, L[3]={0,0,0}, tw=0, ws=0, jit=r1(i,j,3,9);
    for(int k=0;k<M&&tr>.01f;k++){ float t=t0+(k+jit)*dt, x=D[0]*t,y=D[1]*t,z=D[2]*t+t*t*(1-D[2]*D[2])/(2*R); float d=gest(x,y,z,1); if(d<=0) continue; float od=0, st=45; for(int m=0;m<7;m++){ float q=st*.5f+ (m?0:0); static const float P[7]={25,75,150,270,440,700,1100}, V[7]={50,50,100,130,210,300,460}; (void)q; od+=gest(x+S[0]*P[m],y+S[1]*P[m],z+S[2]*P[m],m<3)*V[m]; }
      float h=(z-Z0)/(Z1-Z0), be=expf(-od*SIG*.55f)*.72f+expf(-od*SIG*.12f)*.28f, pr=1-.55f*expf(-d*9.f)*(c_<.3f?1:.4f); float al=1-expf(-d*SIG*dt*1.1f); for(int c=0;c<3;c++){ float am=(zen[c]*(.75f+.8f*ss(0,.6f,h))+.16f*SL[c]*.32f*(1-h*.5f)); L[c]+=tr*al*(SL[c]*be*pr*ph*1.55f+am*(.55f+.45f*expf(-d*1.5f))); } tw+=tr*al*t; ws+=tr*al; tr*=1-al; }
    if(ws>0){ float od=tw/ws, za=expf(-od/42000.f), k=1-tr; for(int c=0;c<3;c++) o[c]=o[c]*(1-k*za)+L[c]*za; } }
  f=fopen(a[2],"wb"); fwrite(I,12,(long)W*H,f); fclose(f); return 0; }
