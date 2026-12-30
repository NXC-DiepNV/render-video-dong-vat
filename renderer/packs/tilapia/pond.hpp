// Pond at the edge of a rice field. Cache the detailed bank once per camera.
#pragma once
struct Pat;
extern "C" {
Pat *cairo_pattern_create_linear(double,double,double,double);
void cairo_pattern_add_color_stop_rgba(Pat*,double,double,double,double,double);
void cairo_set_source(CT*,Pat*);
void cairo_pattern_destroy(Pat*);
void cairo_paint_with_alpha(CT*,double);
}
void stopcol(Pat*p,double u,int rgb,double a=1){
 cairo_pattern_add_color_stop_rgba(p,u,((rgb>>16)&255)/255.,((rgb>>8)&255)/255.,(rgb&255)/255.,a);
}
void fadepaint(double x,double y,double xx,double yy,int a,int b,int d,int edge=0,double w=0,double opacity=1,double end=1){
 Pat*p=cairo_pattern_create_linear(x,y,xx,yy);
 stopcol(p,0,a,opacity);stopcol(p,.49,b,.5*(end+opacity));stopcol(p,1,d,end);cairo_set_source(c,p);
 if(w){cairo_fill_preserve(c);stroke(edge,w);}else cairo_fill(c);cairo_pattern_destroy(p);
}
void fadev(double y,double h,int a,int b,int d,int edge=0,double w=0){
 fadepaint(0,y,0,h,a,b,d,edge,w);
}
void blade(double x,double y,double len,double dx,double w,int a,int b,int k=0x334421){
 sv(); tr(x,y);
 double s=sin(dx+len)*len*.15, v=dx*.28+s;
 M(-w*.3,1);C(v-w,-.38*len,dx-s-w,-.68*len,dx,-len);
 C(dx-s+w,-.64*len,v+w,-.36*len,.3*w,2);Z();
 fadev(-len,0,a,b,k,k,min(2.,w*.15));
 M(0,0);C(v,-.38*len,dx-s,-.68*len,dx,-len);stroke(0xf5ed92,min(2.,w*.11),.78);
 rs();
}
void spray(double x,double y,double h,int seed,double lean=0,bool front=false){
 Random r(seed);
 sv();tr(x,y);rot(lean);
 for(int i=0;i<16;i++){
  double l=h*r(.44,1.08),dx=r(-.42,.42)*l;
  blade(r(-52,52),0,l,dx,h*r(.018,.046),front?0xe2ed61:0xcbdd67,
    i%3==0?0x447835:i%3==1?0x87ac37:0xbaad36);
 }
 for(int j=0;j<24;j++){
  double d=r(-88,88),dd=r(-43,43),h0=r(30,130);
  M(dd,0);C(dd+d*.25,26,d+dd-14,h0*.36,d+dd,h0);stroke(0xe9c484,r(.6,2.6),.7);
 }
 rs();
}
void sprig(double x,double y,double length,double bend,int seed){
 Random r(seed);
 sv();tr(x,y);rot(bend);
 M(0,0);C(23,-length*.5,-15,-length*.78,0,-length);stroke(0xacb554,4);
 for(int i=0;i<23;i++){
  double z=i/23.,a=11*sin(z*5),b=-length*z;
  for(int j:{-1,1}){
   sv();tr(a,b);rot(j*r(.45,1.3));double h=(.14-.06*z)*length;
   oval(0,-h*.46,h*.175,h*.5);fadev(-h,0,0xdad851,i%2?0x7fb043:0x479351,0x356839,0x2b5630,1.7);
   ln(0,0,0,-h*.8,0xd9df75,1.25);rs();
  }
 }rs();
}
void leafpad(double x,double y,double z,double a){
 sv();tr(x,y);scale(z);rot(a);
 M(0,0);P(76,-23);C(-45,-55,-182,2,-83,25);C(-19,43,125,21,95,-10);Z();
 fadev(-28,25,0xcece5b,0x97b938,0x446625,0x45512b,2.5);
 for(int i=0;i<10;i++){double t=i*.51;M(0,1);P(87*cos(t),26*sin(t));stroke(0xd1d976,1.8,.81);}
 rs();
}
void lilies(double x,double y,double z){
 sv();tr(x,y);scale(z);Random r(3270);
 for(int i=0;i<35;i++){
  double u=r(-42,42),h=r(45,244),d=r(-50,50);
  M(u,3);C(u+d*.45,h*.3,d*2+u-8,h*.68,u+d,h);stroke(0x4c3826,r(1,4),.73);
  M(u+2,3);C(u+d*.45,h*.3,d*2+u-6,h*.68,u+d,h);stroke(0xeaca82,1.1,.76);
 }
 for(int i=-2;i<=2;i++){
  double xx=i*41,yy=-28-97*(1-abs(i)*.36);
  M(0,6);C(0,-36,xx*.58,yy,xx,yy);sp(0x51632c,10);stroke(0xb4bb45,4);
  sv();tr(xx,yy);rot(i*.44);oval(0,-16,29,44);
  fadev(-52,17,0xe0ee83,0x94b438,0x395826,0x424a21,2);
  M(0,25);P(0,-52);stroke(0xeaf67e,2);rs();
 }
 leafpad(-58,-7,.85,-.12);leafpad(47,5,.97,-.06);
 rs();
}
double bank(double x){return 1437+13*sin(.014*x)+7*cos(x*.032)+3*sin(x*.087)+124*g(x,540,205);}
void bankPath(){M(-100,bank(-100));for(int x=-94;x<=1180;x+=6)P(x,bank(x)); P(1178,1970);P(-100,1970);Z();}
void landscape(){
 Random r(722);
 cairo_rectangle(c,-100,-48,1300,2100);fadev(0,328,0xffe4ad,0xffefb9,0xf6c35e);
 circ(804,108,63,0xfffce1);
 for(int i=0;i<3;i++){
  M(-5,79+i*45);
  for(int j=-8;j<1140;j+=5)P(j,83+46*i+27*sin(j*.01+5*i)+r(-3,4)-g(j,80,460)*48);
  P(1160,400);P(-10,400);Z();fill(i==0?0xd0bd79:i==1?0x989c5d:0x606936);
 }
 for(int j=0;j<220;j++)dot(r(-60,1170),r(150,184),r(12,55),r(10,34),j%4?0x667536:0x94933b,.67);
 for(int x:{57,189,983}){
  ln(x,239,x+3,59,0x584825,10);
  for(int i=0;i<12;i++){double h=r(-82,48),d=r(-78,73);
   M(x+2,65);C(x+d*.28,8+h*.31,x+d*.9,38+h*.2,x+d,60+h*.49);sp(0x344627,9);stroke(0x6c7a2c,5);
  }
 }
 rect(-60,189,1210,182,0xd29938);
 for(int i=0;i<590;i++){
  double x=r(-23,1130),y=r(202,330),l=r(40,105)*(.35+(y-200)/157);
  for(int j=0;j<4;j++)blade(x,y,l*r(.65,1.5),r(-32,41),r(2,6),0xffdf44,j%3?0xd29b29:0xa29826,0x87501f);
  double a=r(-30,30);
  M(x,y);C(x-2,y-l,x+a,y-l-22,x+2*a,y-l-12);stroke(0x895321,1.65);
  for(int j=0;j<7;j++){
   double b=j/7.;
   dot(x+a*(1.+b),y-l-15+12*b*b,2.3,5.3,j%3==1?0xbc7018:0xffca38,1,.25+a*.02);
  }
 }
 cairo_rectangle(c,-100,313,1290,1608);fadev(320,1490,0x7bceae,0x299781,0x0f5352);
 for(int i=0;i<24;i++){
  double x=r(-45,1150),y=r(440,1400);
  M(x-46,y);C(x-20,y-8,x+35,y+3,x+86,y-5);stroke(i%2?0x124e46:0xc6efdc,4,.13);
 }
 for(int i=0;i<170;i++){
  double x=r(-20,1120),y=1610,l=r(279,792)*(1-.66*g(x,540,292));
  M(x,y);C(x+56,y-153,x-45,y-l*.71,x+12,y-l);C(x-81,y-l*.51,x+44,y-159,x-30,y);fill(0x123d34,r(.035,.15));
 }
 bankPath();fadev(1430,1920,0xb8763c,0x854421,0x402014,0x301c12,5);
 sv();bankPath();clip();
 for(int j=0;j<180;j++){
  double x=r(-59,1140),y=r(1430,1950);
  dot(x,y,r(15,67),r(17,42),j%2?0x391911:0xcf8644,r(.08,.35),r(-.7,.7));
 }
 for(int j=0;j<1350;j++){
  double x=r(-25,1110),y=r(1442,1944),z=r(.35,4.);
  dot(x,y,z,z*.64,j%2?0x321c14:0xd79654,r(.28,.89),r(-1,1));
 }
 for(int j=0;j<92;j++){
  double x=r(-24,1111),y=r(1470,1990),l=r(3,29);
  oval(x,y,l,l*r(.44,.9),r(-.9,.9));fadev(y-l*.68,y+l*.7,0xd8a776,0x855939,0x452717,0x4f2818,2.);
  dot(x-3,y-l*.33,l*.3,l*.09,0xffdfad,.47,-.22);
 }
 for(int k=0;k<90;k++){
  double x=r(0,1080),y=bank(x),w=r(10,90),h=r(60,389);
  M(x,y);C(x-w,y+.36*h,x+w,y+.52*h,x-16,y+h);
  stroke(0xefd09b,r(.55,3.8),.45);
 }
 rs();
 for(int j=0;j<330;j++){
  double x=r(-18,1120),y=bank(x)+r(3,28);
  dot(x,y,r(1,5),r(.7,3),j%2?0xffd494:0x402114,.82);
 }
 spray(-7,1445,675,769,.04);spray(1116,1450,569,501,-.09);
 spray(948,1440,361,870,-.22);spray(185,1452,372,752,.05);
 spray(12,1441,375,179,.14);spray(1006,1445,364,63,-.23);
 sprig(116,1449,374,.11,45);sprig(958,1444,516,-.34,352);sprig(996,1440,321,-.32,82);
}
void pond(){
 static Surf*bg=nullptr; double q=1.18;
 if(!bg){
  auto* orig=c;
  bg=cairo_image_surface_create(1,1280,2272);c=cairo_create(bg);prep();scale(q);landscape();cairo_destroy(c);c=orig;
 }
 sv();scale(1/q);cairo_set_source_surface(c,bg,0,0);cairo_paint(c);rs();
 for(int j=-1;j<9;j++){
  double x=j*173+33*sin(.73*T+j*.87),y=316;
  M(x,y);P(x+16+42*sq(sin(5*j+.5)),y);P(x-172,1370);P(x-309,1370);Z();
  fadepaint(0,y,0,1380,0xfffbd0,0xa9efcc,0x66d3d2,0,0,.13,0);
 }
 auto surface=[](double x){return 313+6*sin(.014*x+T*.7)+3*sin(.029*x-T*1.25);};
 M(-10,323);for(int x=-10;x<1104;x+=7)P(x,surface(x));
 sp(0x4d7550,10,.65);stroke(0xf8ffe4,5.5);
 lilies(831+4*sin(T*.52),surface(842),.92);
 leafpad(188+6*sin(T*.79),surface(190),.82,.027*sin(T*2));
 for(int i=0;i<14;i++){
  double x=30+fmod(i*611+19*T,1142.),y=366+fmod(i*481.,992.)+6*sin(T*.9+i);
  M(x,y);C(x+23,y+2,x+61,y-9,x+131,y);stroke(0xc6fff4,3,.12);
 }
 for(int i=1;i<=123;i++){
  double x=fmod(953*i+19*sin(T*.82+i*1.7),1132.),y=1425-fmod(643.2*i+T*(13+i%16),1080.);
  circ(x,y,.8+1.34*(i%3),0xdcffdd,.2+.12*sin(T+i));
 }
}
void plants(){
 sprig(1021,bank(1021),510,-.11+.034*sin(T*1.28),23);
 spray(1039,bank(1039),631,342,-.017+.031*sin(T*1.27),true);
 sprig(974,bank(974),429,-.16+.053*sin(T*1.03),2);
 spray(42,bank(42),416,876,.009+.044*sin(T*1.25+.9),true);
 sprig(52,bank(52),526,.056+.061*sin(T*.88+.1),4);
}
void puff(double x,double y,double phase,int n=6,double size=1){
 Random r(36);
 for(int j=0;j<n;j++){
  double u=phase-j*.051;if(u<0||u>1)continue;
  double xx=x+r(-46,54)*u+8*sin(9*u+2*j),yy=y-u*r(150,270),w=r(4,13)*size*(.5+.5*sin(pi*u)),a=1-e(2*u-1);
  oval(xx,yy,w,w*.95);stroke(0xc6fff1,1.75*size,a*.7);
  dot(xx-w*.29,yy-w*.45,w*.32,w*.16,white,a*.88,-.61);
 }
}
