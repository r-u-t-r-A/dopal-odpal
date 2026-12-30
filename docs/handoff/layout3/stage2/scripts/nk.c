#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
// stdin mask W*H bytes; args W H res x0 y0 then pairs ax ay bx by ; prints widest path width and choke
int W,H;unsigned char*m;float*d;double R,X0,Y0;
static void edt1(float*f,int n,int s){static float g[20000];static int v[20000];static double z[20001];int k=0;v[0]=0;z[0]=-1e18;z[1]=1e18;for(int q=1;q<n;q++){double t;for(;;){t=((f[q*s]+(double)q*q)-(f[v[k]*s]+(double)v[k]*v[k]))/(2.*q-2.*v[k]);if(t<=z[k]&&k>0)k--;else break;}if(t<=z[k])t=z[k];k++;v[k]=q;z[k]=t;z[k+1]=1e18;}k=0;for(int q=0;q<n;q++){while(z[k+1]<q)k++;g[q]=(q-v[k])*(double)(q-v[k])+f[v[k]*s];}for(int q=0;q<n;q++)f[q*s]=g[q];}
int cmp(const void*a,const void*b){float x=d[*(int*)a],y=d[*(int*)b];return x<y?1:x>y?-1:0;}
int*p;int F(int x){while(p[x]!=x)x=p[x]=p[p[x]];return x;}
int main(int c,char**a){W=atoi(a[1]);H=atoi(a[2]);R=atof(a[3]);X0=atof(a[4]);Y0=atof(a[5]);int N=W*H;m=malloc(N);d=malloc(4*N);if(fread(m,1,N,stdin)!=N)return 1;for(int i=0;i<N;i++)d[i]=m[i]?1e9:0;for(int x=0;x<W;x++)edt1(d+x,H,W);for(int y=0;y<H;y++)edt1(d+y*W,W,1);
 int*o=malloc(4*N),n=0;for(int i=0;i<N;i++)if(m[i])o[n++]=i;qsort(o,n,4,cmp);p=malloc(4*N);
 for(int k=6;k+3<c;k+=4){int A=(int)((atof(a[k])-X0)/R)+(int)((atof(a[k+1])-Y0)/R)*W,B=(int)((atof(a[k+2])-X0)/R)+(int)((atof(a[k+3])-Y0)/R)*W;for(int i=0;i<N;i++)p[i]=-1;int ok=0;if(m[A]&&m[B])for(int i=0;i<n;i++){int u=o[i];p[u]=u;int x=u%W;for(int e=0;e<4;e++){int v=e==0?u-1:e==1?u+1:e==2?u-W:u+W;if(e==0&&x==0||e==1&&x==W-1||v<0||v>=N||p[v]<0)continue;p[F(v)]=F(u);}if(p[A]>=0&&p[B]>=0&&F(A)==F(B)){printf("%.2f %.2f %.2f %d\n",2*sqrt(d[u])*R-R,X0+x*R,Y0+(u/W)*R,u==A||u==B);ok=1;break;}}if(!ok)printf("none 0 0 0\n");}}
