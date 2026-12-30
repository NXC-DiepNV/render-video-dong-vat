#pragma once
#include <cstdio>
#include <cmath>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <algorithm>
#include <string>
using namespace std;
struct CT; struct Surf;
extern "C" {
Surf *cairo_image_surface_create(int,int,int);
int cairo_surface_write_to_png(Surf*,const char*);
int cairo_status(CT*); CT *cairo_create(Surf*); void cairo_destroy(CT*);void cairo_surface_destroy(Surf*);
void cairo_surface_flush(Surf*);
unsigned char *cairo_image_surface_get_data(Surf*);
void cairo_set_line_width(CT*,double); void cairo_set_line_cap(CT*,int);void cairo_set_line_join(CT*,int);
void cairo_move_to(CT*,double,double);void cairo_line_to(CT*,double,double);
void cairo_curve_to(CT*,double,double,double,double,double,double);void cairo_close_path(CT*);void cairo_new_path(CT*);void cairo_new_sub_path(CT*);
void cairo_arc(CT*,double,double,double,double,double);
void cairo_rectangle(CT*,double,double,double,double);
void cairo_set_source_rgba(CT*,double,double,double,double);void cairo_set_source_surface(CT*,Surf*,double,double);
void cairo_paint(CT*);void cairo_fill(CT*);void cairo_fill_preserve(CT*);void cairo_stroke_preserve(CT*);void cairo_stroke(CT*);
void cairo_save(CT*);void cairo_restore(CT*);void cairo_clip(CT*);void cairo_clip_preserve(CT*);
void cairo_translate(CT*,double,double);void cairo_scale(CT*,double,double);void cairo_rotate(CT*,double);
}
CT *c;const double pi=3.14159265358979323846, tau=pi*2;
const int ink=0x203839,tea=0x1e5352,eggWhite=0xfff7dc,light=0xfff6d8, mud=0xe5ad61, aqua=0x55b3ac,white=0xfffef1;
double T,U,D,L; int sc,frame;
double sat(double x){return min(1.,max(0.,x));}
double e(double x){x=sat(x);return x*x*(3-2*x);}
double sm(double a,double b,double t){return e((t-a)/(b-a));}
double step(double a,double b){return sm(a,b,U);}
double mix(double a,double b,double t){return a+(b-a)*t;}
double wave(double x){return sin(x*tau);}
double sq(double x){return x*x;}
double g(double t,double t0,double w){return exp(-sq((t-t0)/w));}
struct Random{unsigned s;Random(unsigned q=83):s(q){} double operator()(double a=0,double b=1){s^=s<<13;s^=s>>17;s^=s<<5;return a+(b-a)*(s/4294967296.);}};
void col(int n,double a=1){cairo_set_source_rgba(c,((n>>16)&255)/255.,((n>>8)&255)/255.,(n&255)/255.,a);}
void sv(){cairo_save(c);}void rs(){cairo_restore(c);}
void tr(double x,double y){cairo_translate(c,x,y);}void scale(double z){cairo_scale(c,z,z);}
void scl(double x,double y){cairo_scale(c,x,y);}void rot(double r){cairo_rotate(c,r);}
void M(double x,double y){cairo_move_to(c,x,y);}void P(double x,double y){cairo_line_to(c,x,y);}
void C(double a,double b,double d,double f,double h,double i){cairo_curve_to(c,a,b,d,f,h,i);}
void Z(){cairo_close_path(c);}void N(){cairo_new_path(c);}
void W(double w){cairo_set_line_width(c,w);}
void fill(int n,double a=1){col(n,a);cairo_fill(c);}
void stroke(int n,double w,double a=1){col(n,a);W(w);cairo_stroke(c);}
void out(int n,int ln=ink,double w=4,double a=1){col(n,a);cairo_fill_preserve(c);stroke(ln,w);}
void sp(int n,double w,double a=1){col(n,a);W(w);cairo_stroke_preserve(c);}
void clip(){cairo_clip(c);}
void rect(double x,double y,double w,double h,int k,double a=1){cairo_rectangle(c,x,y,w,h);fill(k,a);}
void oval(double x,double y,double w,double h,double r=0){sv();tr(x,y);if(r)rot(r);scl(w,h);cairo_new_sub_path(c);cairo_arc(c,0,0,1,0,tau);Z();rs();}
void dot(double x,double y,double w,double h,int color,double a=1,double rot=0){oval(x,y,w,h,rot);fill(color,a);}
void circ(double x,double y,double r,int n,double a=1){cairo_new_sub_path(c);cairo_arc(c,x,y,r,0,tau);fill(n,a);}
void ln(double x,double y,double xx,double yy,int n,double w,double a=1){M(x,y);P(xx,yy);stroke(n,w,a);}
void prep(){cairo_set_line_join(c,1);cairo_set_line_cap(c,1);}
void cam(double x,double y,double z){tr(540,872);scale(z);tr(-x,-y);}
