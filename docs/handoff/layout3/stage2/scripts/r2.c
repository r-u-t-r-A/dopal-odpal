#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>
#define NL 3
#define MAXN 220
#define MC 8
typedef unsigned char u8;
static int W,H,N; static double X0,Y0,R; static int nn;
static double CN,CF; // clearance near/far
typedef struct{char name[64];double hn,hf,vn,vf,dn,df;int plane,skip,prio;int tc,vc;}Net; static Net net[MAXN];
static u8*nearr; static float*s1[NL],*s2[NL];static short*n1[NL],*n2[NL]; static float*hd,*sp,*mul[NL]; static short*zb[NL];static u8*zv;
static short*cop[NL];static u8*hol;static u8*padc[NL];
static int ntc,nvc;static double TC[MC][2],VC[MC][2];
static u8*tcnt[MC][NL],*vcnt[MC];static float*hist[NL],*vh;
typedef struct{int*c;int n,cap;}Vec;static void push(Vec*v,int x){if(v->n==v->cap){v->cap=v->cap?v->cap*2:256;v->c=realloc(v->c,v->cap*4);}v->c[v->n++]=x;}
static Vec path[MAXN];/*cells in order; negative marks via/new path*/ static Vec touch[MAXN];
static Vec viaat[MAXN];
static double psd(double px,double py,double ax,double ay,double bx,double by){double dx=bx-ax,dy=by-ay,l=dx*dx+dy*dy,u=l==0?0:((px-ax)*dx+(py-ay)*dy)/l;if(u<0)u=0;if(u>1)u=1;return hypot(px-ax-u*dx,py-ay-u*dy);}
static double poly(double x,double y,double*p,int n){int c=0;double d=1e9;for(int i=0,j=n-1;i<n;j=i++){double xi=p[2*i],yi=p[2*i+1],xj=p[2*j],yj=p[2*j+1];if((yi>y)!=(yj>y)&&x<(xj-xi)*(y-yi)/(yj-yi)+xi)c=!c;double q=psd(x,y,xi,yi,xj,yj);if(q<d)d=q;}return c?-d:d;}
static void upd(int l,int i,float s,int n){if(n==n1[l][i]){if(s<s1[l][i])s1[l][i]=s;return;}if(s<s1[l][i]){s2[l][i]=s1[l][i];n2[l][i]=n1[l][i];s1[l][i]=s;n1[l][i]=n;}else if(s<s2[l][i]||n2[l][i]==n){if(n2[l][i]!=n||s<s2[l][i]){s2[l][i]=s;n2[l][i]=n;}}}
static inline float slack(int l,int i,int n){return n1[l][i]==n?s2[l][i]:s1[l][i];}
static void item(int mask,int n,double xc,int hole,double hr,int ispad,double*p,int np,double hw){
 // hw>=0: polyline/segment(circle if np==1) with half width; hw<0 polygon
 double bx0=1e9,by0=1e9,bx1=-1e9,by1=-1e9;for(int i=0;i<np;i++){if(p[2*i]<bx0)bx0=p[2*i];if(p[2*i]>bx1)bx1=p[2*i];if(p[2*i+1]<by0)by0=p[2*i+1];if(p[2*i+1]>by1)by1=p[2*i+1];}
 double m=1.3+(hw>0?hw:0);int i0=(bx0-m-X0)/R,i1=(bx1+m-X0)/R+1,j0=(by0-m-Y0)/R,j1=(by1+m-Y0)/R+1;if(i0<0)i0=0;if(j0<0)j0=0;if(i1>=W)i1=W-1;if(j1>=H)j1=H-1;
 for(int j=j0;j<=j1;j++)for(int i=i0;i<=i1;i++){double x=X0+i*R,y=Y0+j*R;double d=hw<0?poly(x,y,p,np):(np==1?hypot(x-p[0],y-p[1]):psd(x,y,p[0],p[1],p[2],p[3]))-hw;int k=j*W+i;
  double c=(nearr[k]?CN:CF)+.006;if(xc>c)c=xc;if(hr>0){double hc=hypot(x-p[0],y-p[1]);if(np==1&&hc-hr<hd[k])hd[k]=hc-hr;}
  for(int l=0;l<NL;l++)if(mask>>l&1){upd(l,k,(d<0?0:d)-c,n);if(n>0&&d<=0.001){cop[l][k]=n;if(ispad)padc[l][k]=1;if(hole)hol[k]=1;}}
  if(ispad&&!hole&&d<sp[k])sp[k]=d<0?0:d;}
}

static double PC=60,HF=.25,SPM=.03;static double pf=.5,VCOST=4,BEND=.35,JOIN=.5;
static u8*ray[NL],*port[NL];          /* ray: 1 horizontal 2 vertical 4 restricted (inside own pad); port: 1 pad 2 via/track end 4 pour */
static float*g;static int*par,*seen;static u8*tgt;static int tick=0;
typedef struct{float f;int v;}HE;static HE*hp;static int hn,hcap;
static void hpush(float f,int v){if(hn==hcap){hcap=hcap?hcap*2:1<<20;hp=realloc(hp,hcap*sizeof(HE));}int i=hn++;while(i){int q=(i-1)/2;if(hp[q].f<=f)break;hp[i]=hp[q];i=q;}hp[i].f=f;hp[i].v=v;}
static HE hpop(){HE r=hp[0],x=hp[--hn];int i=0;for(;;){int c=2*i+1;if(c>=hn)break;if(c+1<hn&&hp[c+1].f<hp[c].f)c++;if(hp[c].f>=x.f)break;hp[i]=hp[c];i=c;}hp[i]=x;return r;}
static int DX[8]={1,1,0,-1,-1,-1,0,1},DY[8]={0,1,1,1,0,-1,-1,-1};
static int hard=0;
static int viaok(int k,int n){int nr=nearr[k];double r=nr?net[n].vn:net[n].vf,dr=nr?net[n].dn:net[n].df;for(int l=0;l<NL;l++)if(slack(l,k,n)<r-1e-6)return 0;if(hd[k]<.2+dr/2-1e-6)return 0;if(sp[k]<r+SPM)return 0;if(zv[k])for(int l=0;l<NL;l++)if(zb[l][k]&&zb[l][k]!=n&&zv[k]>>l&1)return 0;return 1;}
static double vcost(int k,int n){int c=vcnt[net[n].vc][k];if(hard&&c)return -1;return VCOST*(1+vh[k])*(1+pf*2*c);}
static double bx0,by0,bx1,by1;
static inline float heur(int i,int j){double dx=i<bx0?bx0-i:i>bx1?i-bx1:0,dy=j<by0?by0-j:j>by1?j-by1:0;return 1.06f*(dx>dy?dx+.4142*dy:dy+.4142*dx);}
/* one unit step; returns cost or -1 */
static inline double step(int n,int l,int i,int j,int d){int a=i+DX[d],b=j+DY[d];if(a<0||b<0||a>=W||b>=H)return -1;int k=j*W+i,kk=b*W+a;Net*q=&net[n];
 double hw=(nearr[kk]&&nearr[k])?q->hn:q->hf;if(slack(l,kk,n)<hw-1e-6)return -1;if(zb[l][kk]&&zb[l][kk]!=n)return -1;
 int ax=(d&1)?0:(d&2)?2:1;
 if(cop[l][kk]==n&&(ray[l][kk]&4)&&!(ray[l][kk]&ax))return -1;if(cop[l][kk]!=n&&(ray[l][kk]&4)&&!(ray[l][kk]&ax&&padc[l][kk]==0&&n==n1[l][kk]))if(n1[l][kk]==n||n2[l][kk]==n)return -1;
 if((ray[l][k]&4)&&(n1[l][k]==n||n2[l][k]==n)&&!(ray[l][k]&ax))return -1;
 int c=tcnt[q->tc][l][kk];if(hard&&c)return -1;return (d&1?1.4142:1)*mul[l][kk]*(1+hist[l][kk])*(1+pf*c);}
/* state = cell*9+dir; dir 8 = fresh start (pad, via) */
static int search(int n,Vec*src,u8*jnn){
 tick++;hn=0;for(int i=0;i<src->n;i++){int v=src->c[i];int s=v*9+8;if(seen[s]==tick)continue;seen[s]=tick;g[s]=jnn&&jnn[v]?JOIN/R:0;par[s]=-1;int k=v%N;hpush(g[s]+heur(k%W,k/W),s);}
 while(hn){HE e=hpop();int s=e.v,v=s/9,pd=s%9;int l=v/N,k=v%N,i=k%W,j=k/W;float gv=g[s];if(e.f>gv+heur(i,j)+1e-3+(0))continue;
  if(tgt[v]&&par[s]>=0)return s;if(tgt[v]&&par[s]<0)return s;
  for(int d=0;d<8;d++){int m=1;double c=0;if(pd==8)m=(d&1)?3:4;else{int t=abs(d-pd);if(t>4)t=8-t;if(t>1)continue;if(t==1){m=(d&1)?3:5;c=BEND/R;}}
   int a=i,b=j,ok=1,hit=0;for(int q=0;q<m;q++){double st=step(n,l,a,b,d);if(st<0){ok=0;break;}c+=st;a+=DX[d];b+=DY[d];if(tgt[l*N+b*W+a]&&(m==1||q+1>=((d&1)?3:4))){hit=1;break;}}
   if(!ok)continue;int vv=l*N+b*W+a,ss=vv*9+d;float ng=gv+c;if(tgt[vv]==2)ng+=JOIN/R;if(seen[ss]!=tick||ng<g[ss]-1e-5){seen[ss]=tick;g[ss]=ng;par[ss]=s;hpush(ng+heur(a,b),ss);}}
  if(!(ray[l][k]&4)&&viaok(k,n)){double vc=vcost(k,n);if(vc>=0){vc/=R;for(int m=0;m<NL;m++)if(m!=l){if(zb[m][k]&&zb[m][k]!=n)continue;int ss=(m*N+k)*9+8;float ng=gv+vc;if(seen[ss]!=tick||ng<g[ss]-1e-5){seen[ss]=tick;g[ss]=ng;par[ss]=s;hpush(ng+heur(i,j),ss);}}}}
 }
 return -1;}
static int*mk;static int mktick=0;
static int mapsz(){return (ntc*NL+nvc)*N;}
static u8*mapp(int id){int m=id/N,k=id%N;if(m<ntc*NL)return &tcnt[m/NL][m%NL][k];return &vcnt[m-ntc*NL][k];}
static double OX=0,OY=0;static void stampc(int n,int l,int k,double r,int via){int i=k%W,j=k/W;int rr=(int)((r+CF+.4)/R)+1;for(int b=-rr;b<=rr;b++)for(int a=-rr;a<=rr;a++){int x=i+a,y=j+b;if(x<0||y<0||x>=W||y>=H)continue;int kk=y*W+x;double d=hypot(a-OX,b-OY)*R;double c=(nearr[k]||nearr[kk])?CN:CF;int nr=nearr[kk];double need=r+c;if(d>=need+.4)continue;
  for(int t=0;t<ntc;t++)if(d<need+TC[t][!nr]-1e-6){for(int m=0;m<NL;m++)if(via||m==l){int id=(t*NL+m)*N+kk;if(mk[id]!=mktick){mk[id]=mktick;push(&touch[n],id);++*mapp(id);}}}
  for(int t=0;t<nvc;t++){if(d<need+VC[t][!nr]-1e-6){int id=(ntc*NL+t)*N+kk;if(mk[id]!=mktick){mk[id]=mktick;push(&touch[n],id);++*mapp(id);}}}}}
static void unstamp(int n){for(int i=0;i<touch[n].n;i++)--*mapp(touch[n].c[i]);touch[n].n=0;}
static void stamp(int n){mktick++;for(int i=0;i<path[n].n;i++){int v=path[n].c[i];if(v<0)continue;int l=v/N,k=v%N;stampc(n,l,k,nearr[k]?net[n].hn:net[n].hf,0);if(i+1<path[n].n&&path[n].c[i+1]>=0&&path[n].c[i+1]/N==l){int k2=path[n].c[i+1]%N;int ex=k2%W-k%W,ey=k2/W-k/W;if(ex&&ey){OX=ex*.5;OY=ey*.5;stampc(n,l,k,(nearr[k]&&nearr[k2])?net[n].hn:net[n].hf,0);OX=OY=0;}}}for(int i=0;i<viaat[n].n;i++){int k=viaat[n].c[i];stampc(n,0,k,nearr[k]?net[n].vn:net[n].vf,1);}}
static int*cid;static Vec*comps;static int*compnet,*comphole,*comppad;static int nc=0;
static void components(){cid=malloc(sizeof(int)*NL*N);for(int i=0;i<NL*N;i++)cid[i]=-1;int cap=4000;comps=calloc(cap,sizeof(Vec));compnet=calloc(cap,4);comphole=calloc(cap,4);comppad=calloc(cap,4);
 for(int s=0;s<NL*N;s++){int n=cop[s/N][s%N];if(n<=0||cid[s]>=0)continue;if(nc>=cap){fprintf(stderr,"too many comps\n");exit(1);}Vec*v=&comps[nc];push(v,s);cid[s]=nc;compnet[nc]=n;for(int h=0;h<v->n;h++){int u=v->c[h],l=u/N,k=u%N,i=k%W,j=k/W;if(hol[k])comphole[nc]=1;if(padc[l][k])comppad[nc]=1;for(int d=0;d<8;d++){int a=i+DX[d],b=j+DY[d];if(a<0||b<0||a>=W||b>=H)continue;int w=l*N+b*W+a;if(cop[l][b*W+a]==n&&cid[w]<0){cid[w]=nc;push(v,w);}}if(hol[k])for(int m=0;m<NL;m++)if(cop[m][k]==n&&cid[m*N+k]<0){cid[m*N+k]=nc;push(v,m*N+k);}}nc++;}
 for(int c=0;c<nc;c++){} }

static int fails;static u8*jnn;
static void route(int n){path[n].n=viaat[n].n=0;static int todo[8000];int nt=0;for(int c=0;c<nc;c++)if(compnet[c]==n&&comppad[c])todo[nt++]=c;
 if(nt<2||net[n].plane)return;
 static Vec tree;tree.n=0;int left=nt-1;static u8 done[4000];memset(done,0,sizeof done);
 int st=0;for(int a=1;a<nt;a++)if(comps[todo[a]].n<comps[todo[st]].n)st=a;
 #define ADD(C) for(int i=0;i<comps[C].n;i++)if(port[comps[C].c[i]/N][comps[C].c[i]%N])push(&tree,comps[C].c[i]);
 done[st]=1;ADD(todo[st]);static Vec jl;jl.n=0;
 while(left){bx0=by0=1e9;bx1=by1=-1e9;for(int a=0;a<nt;a++)if(!done[a]){Vec*v=&comps[todo[a]];for(int i=0;i<v->n;i++){int u=v->c[i];if(!port[u/N][u%N])continue;tgt[u]=1;int k=u%N;int x=k%W,y=k/W;if(x<bx0)bx0=x;if(x>bx1)bx1=x;if(y<by0)by0=y;if(y>by1)by1=y;}}
  int e=search(n,&tree,jnn);for(int a=0;a<nt;a++)if(!done[a]){Vec*v=&comps[todo[a]];for(int i=0;i<v->n;i++)tgt[v->c[i]]=0;}
  if(e<0){fails++;if(getenv("FL")){char nm[200];char*b=strrchr(net[n].name,47);sprintf(nm,"w/fl_%s.txt",b?b+1:net[n].name);FILE*z=fopen(nm,"w");for(int v=0;v<NL*N;v++){int ok=0;for(int d=0;d<9;d++)if(seen[v*9+d]==tick)ok=1;if(ok)fprintf(z,"%d %.2f %.2f\n",v/N,X0+(v%N%W)*R,Y0+(v%N/W)*R);}fclose(z);}if(hard||pf>30||getenv("V")){int k=0;for(int a=0;a<nt;a++)if(!done[a]){k=comps[todo[a]].c[0];break;}fprintf(stderr,"FAIL %s at %.2f %.2f L%d\n",net[n].name,X0+(k%N%W)*R,Y0+(k%N/W)*R,k/N);}
   break;}
  int c=cid[e/9];push(&path[n],-1);int s=e;while(s>=0){int v=s/9;push(&path[n],v);push(&tree,v);if(!jnn[v]){jnn[v]=1;push(&jl,v);}int p=par[s];
   if(p>=0){int pv=p/9;if(pv/N!=v/N){push(&viaat[n],v%N);for(int m=0;m<NL;m++){push(&tree,m*N+v%N);}}else{int i0=v%N%W,j0=v%N/W,i1=pv%N%W,j1=pv%N/W;int L=abs(i1-i0)>abs(j1-j0)?abs(i1-i0):abs(j1-j0);int sx=(i1>i0)-(i1<i0),sy=(j1>j0)-(j1<j0);for(int q=1;q<L;q++){int u=v/N*N+(j0+sy*q)*W+i0+sx*q;push(&path[n],u);push(&tree,u);if(!jnn[u]){jnn[u]=1;push(&jl,u);}}}}
   s=p;}
  for(int a=0;a<nt;a++)if(todo[a]==c){done[a]=1;left--;ADD(c);}
 }
 for(int i=0;i<jl.n;i++)jnn[jl.c[i]]=0;}
static int conflict(int n,int addh,double hf){int c=0;for(int i=0;i<path[n].n;i++){int v=path[n].c[i];if(v<0)continue;int l=v/N,k=v%N;if(slack(l,k,n)<(nearr[k]?net[n].hn:net[n].hf)-1e-6)continue;if(tcnt[net[n].tc][l][k]>1){c++;if(addh)hist[l][k]+=hf;}}for(int i=0;i<viaat[n].n;i++){int k=viaat[n].c[i];if(vcnt[net[n].vc][k]>1){c+=3;if(addh)vh[k]+=hf;}}return c;}
int main(int ac,char**av){FILE*f=fopen(av[1],"r");int iters=ac>3?atoi(av[3]):60;{int sd=ac>4?atoi(av[4]):1;srand(sd);double pc[4]={60,20,30,40},hf[4]={.25,.4,.6,1};PC=pc[sd%4];HF=hf[sd%4];}char t[32];double*p=malloc(16*20000);
 if(fscanf(f,"%lf %lf %d %d %lf %lf %lf",&X0,&Y0,&W,&H,&R,&CN,&CF)!=7)return 1;N=W*H;nearr=calloc(N,1);hd=malloc(4*N);sp=malloc(4*N);zv=calloc(N,1);hol=calloc(N,1);vh=calloc(N,4);
 for(int i=0;i<N;i++)hd[i]=sp[i]=9;for(int l=0;l<NL;l++){s1[l]=malloc(4*N);s2[l]=malloc(4*N);n1[l]=malloc(2*N);n2[l]=malloc(2*N);mul[l]=malloc(4*N);zb[l]=calloc(N,2);cop[l]=calloc(N,2);padc[l]=calloc(N,1);hist[l]=calloc(N,4);for(int i=0;i<N;i++){s1[l][i]=s2[l][i]=9;n1[l][i]=n2[l][i]=-9;mul[l][i]=l==1?1.05:1;}}
 g=malloc(36L*NL*N);par=malloc(36L*NL*N);seen=calloc(9L*NL*N,4);tgt=calloc(NL*N+1,1);jnn=calloc(NL*N+1,1);for(int l=0;l<NL;l++){ray[l]=calloc(N,1);port[l]=calloc(N,1);}nn=1;
 while(fscanf(f,"%31s",t)==1){
  if(t[0]=='N'){Net*q=&net[nn++];if(fscanf(f,"%63s %lf %lf %lf %lf %lf %lf %d %d",q->name,&q->hn,&q->hf,&q->vn,&q->vf,&q->dn,&q->df,&q->plane,&q->skip)!=9)return 2;
   int i;for(i=0;i<ntc;i++)if(TC[i][0]==q->hn&&TC[i][1]==q->hf)break;if(i==ntc){TC[i][0]=q->hn;TC[i][1]=q->hf;ntc++;}q->tc=i;for(i=0;i<nvc;i++)if(VC[i][0]==q->vn&&VC[i][1]==q->vf)break;if(i==nvc){VC[i][0]=q->vn;VC[i][1]=q->vf;nvc++;}q->vc=i;if(ntc>MC||nvc>MC)return 9;}
  else if(t[0]=='A'){double a,b,c,d;if(fscanf(f,"%lf %lf %lf %lf",&a,&b,&c,&d)!=4)return 3;for(int k=0;k<N;k++){double x=X0+(k%W)*R,y=Y0+(k/W)*R;if(x>=a&&x<=c&&y>=b&&y<=d)nearr[k]=1;}}
  else if(t[0]=='P'){int m,n,h,np;double xc,hr;if(fscanf(f,"%d %d %lf %d %lf %d",&m,&n,&xc,&h,&hr,&np)!=6)return 4;for(int i=0;i<2*np;i++)if(fscanf(f,"%lf",p+i)!=1)return 4;item(m,n,xc,h,0,1,p,np,-1);if(hr>0){/*hole centre given by following H*/}}
  else if(t[0]=='H'){int n;double x,y,r,c;if(fscanf(f,"%d %lf %lf %lf %lf",&n,&x,&y,&r,&c)!=5)return 5;p[0]=x;p[1]=y;item(7,n,c,0,r,0,p,1,r);}
  else if(t[0]=='S'){int m,n;double hw,xc;if(fscanf(f,"%d %d %lf %lf %lf %lf %lf %lf",&m,&n,&xc,&hw,p,p+1,p+2,p+3)!=8)return 6;item(m,n,xc,0,0,0,p,2,hw);if(n>0)for(int l=0;l<NL;l++)if(m>>l&1)for(int q=0;q<2;q++){int i=lround((p[2*q]-X0)/R),j=lround((p[2*q+1]-Y0)/R);if(i>=0&&j>=0&&i<W&&j<H)port[l][j*W+i]|=2;}}
  else if(t[0]=='V'){int n;double r,hr,xc;if(fscanf(f,"%d %lf %lf %lf %lf %lf",&n,&r,&hr,p,p+1,&xc)!=6)return 7;item(7,n,xc,1,hr,0,p,1,r);if(n>0){int i=lround((p[0]-X0)/R),j=lround((p[1]-Y0)/R);for(int l=0;l<NL;l++)port[l][j*W+i]=2;}}
  else if(t[0]=='R'){int m,bits;double a,b,mg;if(fscanf(f,"%d %d %lf %lf %lf %lf %lf",&m,&bits,p,p+1,&a,&b,&mg)!=7)return 11;int ci=lround((p[0]-X0)/R),cj=lround((p[1]-Y0)/R);for(int l=0;l<NL;l++)if(m>>l&1){for(int j=0;j<H;j++){double y=Y0+j*R;if(fabs(y-p[1])>b+mg)continue;for(int i=0;i<W;i++){double x=X0+i*R;if(fabs(x-p[0])>a+mg)continue;int k=j*W+i;int q=4;if((bits&1)&&j==cj)q|=1;if((bits&2)&&i==ci)q|=2;ray[l][k]|=q;}}if(ci>=0&&cj>=0&&ci<W&&cj<H)port[l][cj*W+ci]=1;}}
  else if(t[0]=='Z'){int l,n,v,np;if(fscanf(f,"%d %d %d %d",&l,&n,&v,&np)!=4)return 8;for(int i=0;i<2*np;i++)if(fscanf(f,"%lf",p+i)!=1)return 8;for(int k=0;k<N;k++){double x=X0+(k%W)*R,y=Y0+(k/W)*R;double d=poly(x,y,p,np);if(d<=.05){if(!zb[l][k]||zb[l][k]==n||d<=0)zb[l][k]=n;if(v)zv[k]|=1<<l;}if(d<=-.08&&slack(l,k,n)>.05&&cop[l][k]==0)cop[l][k]=n;if(d<=-.15&&cop[l][k]==n)port[l][k]|=4;}}
  else if(t[0]=='C'){int m;double a,b,c,d,mu;if(fscanf(f,"%d %lf %lf %lf %lf %lf",&m,&a,&b,&c,&d,&mu)!=6)return 10;for(int k=0;k<N;k++){double x=X0+(k%W)*R,y=Y0+(k/W)*R;if(x>=a&&x<=c&&y>=b&&y<=d)for(int l=0;l<NL;l++)if(m>>l&1){if(mu>=2000){int G=0;for(int q=1;q<nn;q++)if(!strcmp(net[q].name,"GND"))G=q;zb[l][k]=G;zv[k]|=1<<l;}else if(mu>=1000)zb[l][k]=-1,zv[k]|=1<<l;else mul[l][k]*=mu;}}}
 }
 for(int i=0;i<ntc;i++)for(int l=0;l<NL;l++)tcnt[i][l]=calloc(N,1);for(int i=0;i<nvc;i++)vcnt[i]=calloc(N,1);mk=calloc(mapsz(),4);components();
 int nterm=0;for(int c=0;c<nc;c++)if(comppad[c]&&!(net[compnet[c]].plane&&comphole[c])&&!net[compnet[c]].skip)nterm++;fprintf(stderr,"nets %d comps %d terminals %d tc %d vc %d\n",nn-1,nc,nterm,ntc,nvc);
 int ord[MAXN],no=0;for(int n=1;n<nn;n++)if(!net[n].skip)ord[no++]=n;
 if(getenv("DIAG")){pf=0;for(int a=0;a<no;a++){route(ord[a]);path[ord[a]].n=viaat[ord[a]].n=0;}fprintf(stderr,"static fails %d\n",fails);return 0;}
 int best=1<<30;
 for(int it=0;it<iters;it++){pf=it==0?0.3:fmin(.6*pow(1.13,it),PC);for(int i=no-1;i>0;i--){int j=rand()%(i+1);int x=ord[i];ord[i]=ord[j];ord[j]=x;}
  int rer=0;fails=0;for(int a=0;a<no;a++){int n=ord[a];if(it&&!conflict(n,0,0)&&rand()%12)continue;unstamp(n);route(n);stamp(n);rer++;}
  int cf=0,cn=0;char names[2000]="";for(int a=0;a<no;a++){int c=conflict(ord[a],1,HF);if(c){cf+=c;cn++;if(strlen(names)<900){strcat(names,net[ord[a]].name);strcat(names," ");}}}
  if(it%5==0||cf==0||it==iters-1)fprintf(stderr,"it %d pf %.2f rerouted %d conflictcells %d nets %d fails %d %s\n",it,pf,rer,cf,cn,fails,cn<14?names:"");if(cf<best)best=cf;if(cf==0&&it>1)break;}

 hard=1;for(int l=0;l<NL;l++)memset(hist[l],0,4*N);memset(vh,0,4*N);int KP=ac>5?atoi(av[5]):4;
 for(int a=0;a<no;a++)if(conflict(ord[a],0,0)){int n=ord[a];unstamp(n);path[n].n=viaat[n].n=0;}
 for(int ps=0;ps<KP;ps++){fails=0;for(int a=0;a<no;a++){int n=ord[a];unstamp(n);route(n);stamp(n);}fprintf(stderr,"clean %d fails %d\n",ps,fails);}
 {double L=0;int nv=0;for(int n=1;n<nn;n++){nv+=viaat[n].n;for(int i=0;i+1<path[n].n;i++){int a=path[n].c[i],b=path[n].c[i+1];if(a<0||b<0||a/N!=b/N)continue;L+=hypot(a%N%W-b%N%W,a%N/W-b%N/W)*R;}}fprintf(stderr,"len %.1f sigvias %d score %.1f\n",L,nv,L+nv);}
 FILE*o=fopen(av[2],"w");for(int n=1;n<nn;n++){Vec*v=&path[n];int i=0;while(i<v->n){if(v->c[i]<0){fprintf(o,"B %s\n",net[n].name);i++;continue;}int a=v->c[i];int j=i+1;if(j>=v->n||v->c[j]<0){i=j;continue;}int b=v->c[j];if(b/N!=a/N){i=j;continue;}int dx=b%N%W-a%N%W,dy=b%N/W-a%N/W;while(j+1<v->n&&v->c[j+1]>=0&&v->c[j+1]/N==a/N&&v->c[j+1]%N%W-v->c[j]%N%W==dx&&v->c[j+1]%N/W-v->c[j]%N/W==dy)j++;b=v->c[j];int nr=0;for(int q=i;q<=j;q++)nr+=nearr[v->c[q]%N];fprintf(o,"T %s %d %.4f %.4f %.4f %.4f %.4f\n",net[n].name,a/N,2*(nr?net[n].hn:net[n].hf),X0+(a%N%W)*R,Y0+(a%N/W)*R,X0+(b%N%W)*R,Y0+(b%N/W)*R);i=j;}
  for(i=0;i<viaat[n].n;i++){int k=viaat[n].c[i];int nr=nearr[k];fprintf(o,"V %s %.4f %.4f %.4f %.4f\n",net[n].name,X0+(k%W)*R,Y0+(k/W)*R,2*(nr?net[n].vn:net[n].vf),nr?net[n].dn:net[n].df);}}
 fclose(o);return 0;}
