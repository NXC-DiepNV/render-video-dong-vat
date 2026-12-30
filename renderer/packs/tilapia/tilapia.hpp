#pragma once
#include "pond.hpp"
const int line=0x41291b;
void egg(double x,double y,double r){
 oval(x,y,r*.86,r,-.3);
 fadepaint(x-r,y-r,x+r*.5,y+r,0xfffad2,0xffc647,0xe97012,0x954710,.115*r);
 dot(x-r*.18,y-.34*r,r*.35,r*.21,0xfffbcf,.98,-.49);
}
void fry(double x,double y,double s,int dir,double angle=0,double seed=0,double yolk=0){
 sv();tr(x,y);rot(angle);scl(dir*s,s);double d=sin(T*18+seed);
 sv();tr(-20,0);rot(.24*d);scl(.9+.1*d,1);
 M(3,-3);P(-15,-8);C(-18,-3,-18,4,-15,8);P(3,3);Z();out(0xd9a841,line,1.4);rs();
 M(-19,-4);P(-14,-10);P(3,-6);P(-2,0);P(-19,9);Z();out(0xbdb764,line,1);
 M(16,0);C(10,-11,-2,-9,-21,-3);P(-21,3);C(-5,8,10,11,16,0);Z();fadev(-8,8,0x46462a,0xf7c55a,0xfffac6,line,1.55);
 for(int i=0;i<4;i++)ln(-15+5*i,-3,-14+5*i,2,0x554123,1.6);
 circ(7,-1.5,3.55,0x131d1b);circ(8,-2.4,1.1,white);
 if(yolk>.015)egg(0,7,7*yolk);
 rs();
}
// Young with an elongated, pale fin fold and a ventral yolk sac.
void larva(double x,double y,double scale0,double phase,double yolk){
 sv();tr(x,y);scale(scale0);rot(.13*sin(T*3+phase));
 double bend=4.6*sin(T*10+phase);
 M(10,0);C(9,-8,-2,-5,-6,-3);C(-12,-2,-18,-3+bend,-25,bend);
 C(-20,bend+4,-14,1,-7,3);C(2,6,8,5,10,0);
 Z();out(0xffdfa3,0x803e19,.89);
 M(1,0);C(-10,-3,-14,bend+1,-23,bend);stroke(0xb66336,.62);
 if(yolk>.04){
  oval(-.7,4,9*yolk,6.7*yolk,-.16);fadev(-1,10,0xfff4bc,0xffb326,0xf0650d,0xad530d,.74);
  dot(-3,2,2.4*yolk,1.15*yolk,white,.88);
 }
 circ(4.9,-.66,2.85,0x242017);circ(5.76,-1.55,.86,white);
 rs();
}
void cutaway(double down,double phase,double hatch,double yolk,double show){
 if(show<.002)return;
 double bottom=53+down, shift=phase*21;
 sv();tr(-82,42);scale(max(.002,show));tr(82,-42);
 M(-147,11);C(-116,4,-77,9,-24,2);C(-25,51,-46,bottom,-88,bottom+1);
 C(-134,bottom,-151,50,-147,11);Z();sp(0xffe9ba,7);
 fadev(8,bottom,0x481f20,0x8d3f2c,0xcd7860,0x6c3721,2.2);
 for(int i=0;i<5;i++){
  M(-146+3*i,18);C(-131+3*i,25,-148+4*i,41,-133+4*i,48);stroke(0xe79579,1.9);
 }
 Random r(58);
 for(int i=0;i<19;i++){
  double xx=-125+(i%7)*13+(i/7)*5+shift*(1-(i%7)*.14),yy=21+i/7*14.7+r(-3,3)+.29*down+3*sin(T*2.4+i);
  double h=sm(.63*i/18,.63*i/18+.18,hatch);
  if(h<.99)egg(xx,yy,(1-h)*7.68);
  if(h>.01&&i%2==0)larva(xx+2,yy+1,.805*h,i,yolk);
 }
 rs();
}
// Local origin is the mouth. The swim phase is absolute to carry across cuts.
void mother(double x,double y,double z,int dir=1,double tilt=0,double jaw=0,double brood=0,double window=0,double shuffle=0,double hatch=0,double yolk=0,int sex=0,double dash=0){
 sv();tr(x,y);rot(tilt);scl(z*dir,z);
 double k=T*6.2+sex*1.7, flap=sin(k),sweep=sin(k-1.2),lift=23*jaw+brood*(19+2.6*sin(T*4.1)+7*shuffle);
 int base=sex?0x6b6350:0x927c48,red=sex?0xdb4f22:0xc77331;
 // Caudal rays and curved transverse bars.
 sv();tr(-402,4);rot((.092+.12*dash)*sweep);scl(.93+(.065+.08*dash)*cos(k-1),1);
 auto tail=[](){M(27,-37);C(-14,-38,-89,-92,-135,-91);C(-149,-65,-135,-37,-144,-17);C(-139,6,-147,43,-138,74);C(-93,74,-35,41,16,38);Z();};
 tail();fadepaint(-138,0,12,0,red,0xbe9d65,0x6b795c,line,3);
 sv();tail();clip();
 for(int j=0;j<6;j++){double a=-26-19*j;M(a-12,-95);C(a+9,-57,a+5,13,a-12,82);stroke(0x30261e,8,.88);}
 for(int j=-13;j<=12;j++)ln(-2,2.62*j,-148,j*7,0xfbd584,1.5,.62);rs();rs();
 // Spiny dorsal, soft rear lobe and ventral fins.
 sv();tr(-257,-75);scl(1,.933+flap*.034);
 auto spine=[](double x){return -78+48*sq((x-29)/118)-17*g(x,-74,27);};
 M(124,-1);
 for(int i=0;i<23;i++){
  double xx=112-11*i;
  P(xx,spine(xx));P(xx-7,spine(xx)+11);
 }
 C(-175,-57,-191,1,-182,9);P(-40,21);Z();
 fadev(-92,7,red,0xae9f60,0x4a4939,line,3);
 for(int j=0;j<23;j++){
  double xx=112-11*j;
  M(xx,spine(xx));P(xx+23,-1);sp(0x493522,3.3);stroke(0xfae290,1.3);
  if(j>11)for(int i=0;i<4;i++)dot(xx+4*i+5,spine(xx)+19+i*12,2.8,2,0x473a28,.83);
 }
 rs();
 sv();tr(-286,79);rot(.075*flap);
 M(12,0);C(-39,76,-73,62,-142,73);P(-114,-24);Z();fadev(-6,73,0x776c4e,0xc28a4d,red,line,3);
 for(int j=0;j<10;j++)ln(-18-j*8,0,-45-j*10,44+j*3,0x563818,2);rs();
 sv();tr(-156,95);rot(.14*flap);
 M(5,-22);C(-12,49,-67,41,-112,70);C(-79,37,-87,3,-35,-22);Z();fadev(0,69,0x8b683b,red,0xe99c47,line,3);
 for(int j=0;j<7;j++)ln(-8-5*j,-3,-65-j*7,41+j*4,0xffdc89,1.8);rs();
 auto body=[&](){
  M(-4,-6);C(-32,-41,-89,-113,-183,-121);C(-277,-135,-317,-115,-359,-73);
  C(-382,-55,-404,-46,-435,-44);P(-434,45);C(-383,44,-335,104,-237,111);
  C(-171,120,-96,101+lift,-54,64+lift);C(-26,46+lift,-13,22+lift,-4,-6);Z();};
 body();fadev(-128,116,0x3e412e,sex?0x9e996b:0xbead73,0xffeaba,line,4);
 sv();body();clip();
 for(int i=0;i<8;i++){
  double xx=-148-38*i;
  M(xx,-127);C(xx+38,-77,xx+41,22,xx+29,71);P(xx+5,86);
  C(xx+9,16,xx+7,-74,xx-20,-122);Z();fill(0x26352a,.29+.065*cos(i*3));
 }
 Random rand1(1432);
 for(int j=-8;j<=7;j++){
  for(int i=0;i<18;i++){
   double xx=-144-17*i+(j%2)*8.5, yy=j*13.8+8*sin(.011*xx);
   M(xx+7,yy-8);C(xx-9,yy-7,xx-10,yy+5,xx+7,yy+8);sp(0x453822,2.25,.57);stroke(0xf9d883,.67,.72);
   dot(xx-1,yy-4,5,1.8,rand1()>.22?0xfff2ab:0x242822,.34, .22);
  }
 }
 M(-142,-55);C(-244,-86,-298,-56,-344,-30);sp(0x26281b,3,.72);stroke(0xffcd56,1.5,.49);
 M(-340,-13);C(-390,-5,-393,1,-439,-2);stroke(0x3d3324,2);
 rs();
 // Gill cover, scales on the cheek, stripes through the eye.
 M(-11,-13);C(-31,-29,-69,-95,-145,-102);
 C(-137,-65,-186,-46,-155,57);C(-139,88,-81,85+lift*.55,-57,57+lift);P(-24,33);Z();
 fadev(-108,87,0x3c422e,base,0xffda85,0x664729,2);
 M(-141,-69);C(-158,-15,-191,58,-118,76);sp(0x433420,7);stroke(0xffdd93,2.4);
 M(-128,-68);C(-130,-27,-170,43,-103,68);stroke(0x544831,2.8);
 M(-96,-95);P(-69,-69);P(-61,16);P(-87,39);P(-96,-42);Z();fill(0x231b0e,.26);
 for(int i=0;i<45;i++)dot(rand1(-131,-79),rand1(-25,31),rand1(1.1,4),1.4,0xefe6a5,.54,-.24);
 M(-16,-20);C(-32,-30,-48,-57,-70,-65);stroke(0xffe698,3.7);
 // Flipping pectoral fin, hinged at its base.
 sv();tr(-150,29);rot(.32*flap-.035);scl(.88+.1*cos(k),.98);
 M(0,-11);C(-29,-18,-86,-12,-142,39);C(-113,60,-71,66,-33,45);P(0,13);Z();
 fadepaint(-119,45,0,-11,red,0xcea665,0x83773c,line,3,.88,.95);
 for(int i=0;i<12;i++){
  M(-5,-8+1.74*i);C(-35-i*2,-3+3*i,-83+i*3,5+4*i,-132+i*6,39+16*sin(i*.21));
  sp(0x6d452b,2);stroke(0xffdc8c,1.2);
 }
 rs();
 // Throat and lip rotation.
 double a=jaw*25;
 M(-58,9);C(-34,21+lift,-13,8+a,-1,5+a);P(-1,-6-a*.72);C(-15,-12-a,-48,-6,-58,9);Z();
 fadev(-12,12+a,0x2e100d,0x622622,0xb3523b,0x472619,3);
 M(-63,11);C(-28,21+a,-18,11+a,-1,4+a);C(10,3+a,7,17+a,-7,21+a);
 C(-19,49+lift,-74,95+lift,-128,84);C(-97,77,-69,51,-63,11);Z();
 fadev(6,79+lift,0xa77d46,0xeec075,0xffefaf,0x62371e,2.4);
 M(-64,10);C(-39,16+a,-14,8+a,-1,5+a);sp(0x56341d,6);stroke(0xffd287,2.8);
 M(-4,-12-.7*a);C(3,-12-.7*a,9,-5-.7*a,1,0-.76*a);
 C(-22,1-.61*a,-45,1,-57,11);C(-52,-10,-17,-22,-4,-12-.7*a);
 fadev(-14-.72*a,14,0xffdf81,0xba8044,0xe0ab74,line,2.5);
 dot(-27,-25-a*.24,3.6,2.2,line);
 // Gold iris, a black pupil and a small white catchlight.
 double yy=-43,xx=-72;
 circ(xx,yy,25,0x261c11);circ(xx,yy,22.2,0xedc374);
 oval(xx,yy,19.3,19.3);fadev(-61,-25,0xcf5109,0xf48f14,0xffed76);
 for(int j=0;j<21;j++){double r=j*.3;ln(xx+14*cos(r),yy+14*sin(r),xx+19*cos(r),yy+19*sin(r),line,1,.52);}
 circ(xx+3,yy+.5,14,0x0c1716);circ(xx+9,yy-6,4.15,white);circ(xx-3,yy+5,1.8,0x91c2a1);
 cutaway(lift,shuffle,hatch,yolk,window);
 rs();
}

// A front view during a fast turn keeps the eyes and paired fins readable.
void facing(double cx,double cy,double z){
 sv();tr(cx,cy);scale(z);
 for(int side:{-1,1}){
  sv();scl(side,1);tr(41,17);rot(.21*sin(11*T));
  M(0,0);C(25,-11,68,-39,114,-42);C(121,33,40,56,0,20);Z();
  fadev(-42,34,0xd75c2d,0xf4c976,0x765d3b,line,3);
  for(int j=0;j<9;j++)ln(7,9,108-j*2,-36+7*j,line,1.4,.78);
  rs();
 }
 M(-6,-78);P(2,-146);P(12,-95);Z();out(0xbf6426,line,3);
 oval(0,0,84,111);fadev(-105,104,0x534e33,0xad995b,0xffdfab,line,3);
 for(int side:{-1,1}){
  sv();scl(side,1);
  M(13,-91);C(48,-68,67,-28,65,18);stroke(0x382a13,9,.54);
  circ(55,-23,18,line);circ(55,-23,15,0xffae16);circ(52,-23,10,0x1d1a13);circ(55,-28,3.2,white);
  M(63,9);C(64,47,54,67,25,74);stroke(0x80451c,3.6);
  rs();
 }
 oval(0,28,40,18);out(0xc88247,line,3);
 oval(0,28,36,8);fill(0x501f1b);rs();
}
