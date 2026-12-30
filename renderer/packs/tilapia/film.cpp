#include "tilapia.hpp"
void scene(double z=1,double cx=540,double cy=872){
 sv();cam(cx,cy,z);pond();
}
void finish(){plants();rs();}
void scatter(double x,double y,double t){
 Random r(12652);for(int i=0;i<42;i++){
  double u=t-r(0,.27),w=r(1,6),xx=x+r(-166,90)*u,yy=y-u*r(32,176);
  if(u>.0&&u<1)dot(xx,yy,w,w*.72,0xffcf85,.73*sin(pi*u));
 }
}
void group(int count,double ax,double ay,double mx,double my,double begin,double finish,bool incoming,double z=1.04){
 Random r(249);
 for(int i=0;i<count;i++){
  double dx=r(-104,103),dy=r(-109,105),f=r(0,6),sz=z*r(.72,1.15);
  double a=begin+(finish-begin)*.69*i/count,b=a+.34*(finish-begin);
  double u=sm(a,b,U),d=incoming?1-u:u;
  double align=sat(d*9);
  double x=mix(ax+1,mx+dx+7*sin(3*T+f),d),y=mix(ay,my+dy+17*sin(f+2.8*T),d);
  y+=sin(3.14*d)*23*sin(4*f+2*T);
  if(d>.001)fry(x,y,sz*align,incoming?-1:1,atan2(y-ay,x-ax)*.63,f);
 }
}
void lastFish(){
 double reach=step(.05,.5),dash=step(.42,.575),b=step(.54,.63);
 double jaw=.22+.76*step(.06,.29)-.96*b;
 double x=477+13*reach,y=791+4*sin(T*2);
 scene(1.24+.46*step(0,.68),518,807);
 mother(x,y,.93,1,.014*sin(T*1.7),jaw,.39*b);
 if(dash<1)fry(mix(666-71*reach,x-2,dash),mix(810-21*sin(5*U),y,dash),1.67*(1-step(.526,.58)),-1,.17*sin(11*U));
 puff(502,788,(U-.58)*2.5,4,.65);finish();
}
void draw(){
 if(sc==1){
  double a=step(0,.87),b=step(.43,1),t=step(0,1);
  scene(1+.24*t,540-22*t,872-65*t);
  mother(372+105*a,809+4*sin(T*2)-18*a,.63+.30*a,1,.014*sin(T*1.7),.04+.18*b);
  fry(907-241*t,810+(1-t)*37*cos(T*1.6),1.67,-1,.13*sin(T*2.7)*(1-t));
  puff(988,1219,.29*L,8);finish();
 }else if(sc==2||sc==14){lastFish();}
 else if(sc==3){
  double q=step(.29,.73),p=step(.16,.34)-step(.63,.85);
  scene(2.13-.33*step(.49,1),465+84*q,811);
  mother(490,791+4*sin(T*2),.93,1,0,.03+.92*p,.39*(1-q));
  if(U>.29)fry(492+227*q,791-47*q+8*sin(16*U)*q,1.67*step(.29,.35),1,-.23+.11*sin(29*U));
  puff(505,795,(U-.32)*2.3,3,.65);finish();
 }else if(sc==4){
  double a=step(.15,.7),b=step(.62,.84),d=step(.8,1);
  scene(1+.86*a,540,872+481*a);
  // A thin layer of sediment gives way at the final scoop.
  double amt=(1-step(.52,.9))*68;
  if(amt>0){
   M(310,bank(310));
   for(int i=311;i<=760;i+=3)P(i,bank(i)-amt*g(i,540,120));
   for(int i=760;i>=310;i-=3)P(i,bank(i)+16);
   Z();fadev(1484,1580,0xb5753a,0xa56432,0xaa6734);
   for(int j=0;j<40;j++)dot(416+j*6,bank(416+j*6)+5+4*sin(j)-amt*g(416+6*j,540,120),3,1.5,0x402818,.81);
  }
  mother(338+226*a+690*step(.817,1.012),1084+303*a+119*b-141*d-139*step(.89,1),.72,1,.045+.54*a+.13*b-.93*d,.12+.64*g(U,.82,.069),0,0,0,0,0,1);
  scatter(540,1556,(U-.66)*3.2);scatter(578,1547,(U-.79)*3.21);finish();
 }else if(sc==5||sc==6){
  double collect=step(.361,.492),next=step(.544,.687);
  scene(1.86,540,1353);
  if(sc==5){
   double enter=step(0,.215),leave=step(.32,.63),dad=step(.45,1.025);
   mother(214+516*enter+772*leave,1340+46*enter-214*leave,.64,1,-.22*leave);
   mother(1185-1490*dad,1329+21*sin(4*U),.68,-1,-.035,0,0,0,0,0,0,1);
  }
  double x=145+322*step(.014,.367)+138*step(.448,.594)+897*step(.69,.978);
  double y=1215+290*step(.17,.37)-38*g(U,.51,.057)-472*step(.69,.97);
  Random r(31);
  for(int i=0;i<38;i++){
   double xx=r(446,628),yy=bank(xx)-9-r(0,19),v=r(5.3,9);
   double u=sc==5?sm(.18+i*.004,.33+i*.004,U):1.;
   double leave=sc==5?0:sm((xx<538?.34:.523)+i*.002,(xx<538?.429:.613)+i*.002,U);
   if(u>.0&&leave<1)egg(mix(mix(507+i*1.25,xx,u),x,leave),mix(mix(1446,yy,u),y,leave),v*min(sat(u*5),1-leave));
  }
  if(sc==6){
   double open=max(g(U,.415,.061),g(U,.596,.068));
   mother(x,y,.75,1,.1+.57*step(.14,.34)-.98*step(.644,.85),open,.45*collect+.55*next);
   scatter(477,1540,(U-.389)*3);scatter(597,1534,(U-.57)*3);
  }
  finish();
 }else if(sc==7||sc==8||sc==10){
  double z=sc==7?1.58+1.29*step(.06,.63):sc==8?2.87:3.05;
  scene(z,526,848);
  double j=sc==8?g(U,.237,.068)+g(U,.523,.098)+.64*step(.83,1):0;
  double show=sc==7?step(.27,.48):1;
  mother(686,815+3*sin(T*1.31),1.7,1,0,.004,1,show,j,sc==10?.24+.76*step(0,.37):0,sc==10?1-.95*step(.68,1):0);
  finish();
 }else if(sc==9){
  double a=step(0,1);
  scene(1.21-.21*a,540,872);
  mother(493+369*a,752+46*sin(U*pi),.95,1,.06*cos(U*pi),.01,1);
  puff(110,982,L*.36,5);finish();
 }else if(sc==11||sc==12){
  double a=step(.12,.25)-step(.696,.796),p=sc==12?step(.59,.72):0;
  double settle=sc==12?step(.762,1):0;
  double x=506+307*p-204*settle,y=799+5*sin(T*1.32)-95*p+53*settle;
  scene();
  mother(x,y,.829+.101*settle,1,-.22*(p-settle),sc==11?.03+.94*a:.04+(p-settle)*.56,sc==11?1-step(.18,.69):0,0,0,0,0,0,p);
  if(sc==11){
   group(18,x,y,718,825,.163,.699,false);puff(x+26,y,(U-.2)*2.4,6,.7);
  }else{
   double foe=step(.165,.53),leave=step(.673,.94);
   if(leave<.998){
    double turn=step(.65,.795),cx=1420-448*foe+419*leave,cy=629+87*foe-209*leave;
    double h=cos(pi*turn);
    if(abs(h)<.65)facing(cx,cy,.606);
    else{
    sv();tr(cx,cy);scl(sqrt(h*h+.045),1);
    int side=h>0?-1:1;
    mother(160*side,0,.584,side,-.09-.34*leave,.09,0,0,0,0,0,1,p);rs();}
   }
   group(18,506,799,718-23*p+48*settle,825+118*p-32*settle,-2,-1,false);
   puff(810,714,(U-.676)*3.8,7,.86);
  }
  finish();
 }else if(sc==13){
  double a=step(0,.351),b=step(.32,.39)-.798*step(.815,.962),h=step(.07,1);
  scene(1+.24*h,540-22*h,872-65*h);
  double x=609-132*a,y=757+34*a+4*sin(T*2);
  mother(x,y,.93,1,.014*sin(T*1.7),.024+.957*b,.2*step(.45,.872));
  group(17,x,y,743,911,.347,.835,true);
  fry(873-207*step(.596,1),810+46*sin(pi*U),1.67,-1,.11*sin(U*3*pi));finish();
 }else{
  double a=step(.22,.96),p=step(.205,.36)-step(.865,1);
  scene(1.70-.70*a,518+22*a,807+65*a);
  double x=490+17*a,y=791+4*sin(T*2);
  mother(x,y,.93,1,.014*sin(T*1.7),.02+.92*p,.39*(1-a));
  group(18,x,y,764,796,.329,.86,false,1.23);
  puff(x+29,y-4,(U-.41)*1.88,5,.69);finish();
 }
}
