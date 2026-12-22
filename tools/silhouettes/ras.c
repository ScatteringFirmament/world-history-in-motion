// 正交投影光栅化：输入 (n,3,3) 像素坐标+深度，输出深度与三角形编号
#include <math.h>
void ras(const float*t,int n,int W,int H,float*Z,int*I){
 for(int i=0;i<n;i++){const float*a=t+i*9,*b=a+3,*c=a+6;
  float A=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]); 
  float x0=fminf(a[0],fminf(b[0],c[0])),x1=fmaxf(a[0],fmaxf(b[0],c[0])),y0=fminf(a[1],fminf(b[1],c[1])),y1=fmaxf(a[1],fmaxf(b[1],c[1]));
  int X0=x0<0?0:(int)x0,X1=x1>W-1?W-1:(int)x1+1,Y0=y0<0?0:(int)y0,Y1=y1>H-1?H-1:(int)y1+1; if(X1>W-1)X1=W-1; if(Y1>H-1)Y1=H-1;
  if(fabsf(A)<1e-6f)continue;
  for(int y=Y0;y<=Y1;y++)for(int x=X0;x<=X1;x++){float u=((x-a[0])*(c[1]-a[1])-(c[0]-a[0])*(y-a[1]))/A,v=((b[0]-a[0])*(y-a[1])-(x-a[0])*(b[1]-a[1]))/A;
   if(u<-1e-4f||v<-1e-4f||u+v>1.0002f)continue; float z=a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]); int k=y*W+x; if(z>Z[k]){Z[k]=z;I[k]=i;}}}
}
