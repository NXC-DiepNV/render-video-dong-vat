// One invocation per shot. BGR0 is the native little-endian Cairo RGB24 layout.
#include "drawing.hpp"
#include "film.cpp"
#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#endif
int main(int argc,char**argv){
#ifdef _WIN32
 _setmode(_fileno(stdout), _O_BINARY);
#endif
 if(argc!=6)return 2;
 sc=atoi(argv[1]);
 int start=atoi(argv[2]),len=atoi(argv[3]),w=atoi(argv[4]),h=w*16/9,one=atoi(argv[5]);
 if(sc<1||sc>16||start<0||len<2||start+len>3600||one>=len||w<180||w>1080||w%9)return 2;
 Surf *img=cairo_image_surface_create(1,w,h);
 c=cairo_create(img);prep();
 D=len/30.;
 for(int k=one<0?0:one;k<len;k++){
  frame=start+k; T=frame/30.; L=k/30.; U=double(k)/(len-1);
  sv();scale(w/1080.);rect(0,0,1080,1920,0xffedc9);draw();rs();
  if(cairo_status(c)){fprintf(stderr,"Cairo error at frame %d\n",frame);return 1;}
  cairo_surface_flush(img);
  if(fwrite(cairo_image_surface_get_data(img),4*w,h,stdout)!=(size_t)h)return 3;
  if(one>=0)break;
 }
 cairo_destroy(c);cairo_surface_destroy(img);
}
