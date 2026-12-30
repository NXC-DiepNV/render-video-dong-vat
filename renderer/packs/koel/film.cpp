// Male Asian koel perched in a fruit garden. Timed shapes are diagrams, not audio analysis.
void leaf(double x,double y,double size,double a,int color){
 sv();tr(x,y);rot(a+.06*sin(T*1.84+x*.007+y*.01));scale(size);
 M(0,0);C(28,-44,101,-40,140,-10);C(85,35,39,32,0,0);Z();out(color,0x264d42,3);
 M(5,0);C(49,-6,83,-1,129,-9);stroke(0xc2d793,2.7,.82);
 for(int j=0;j<4;j++){
   double u=14+21*j;ln(u,-4,u+14,-24+1.7*j,0xc2d793,1.9,.6);
   ln(u,-2,u+15,13-j,0xe2e2a2,1.7,.48);}
 rs();
}
void spray(double x,double y,double r,double a,int seed){
 Random rand(seed);sv();tr(x,y);rot(a+.017*sin(1.7*T+x*.04));scale(r);
 M(0,0);C(123,-50,164,7,296,-32);sp(ink,12);stroke(0xa67045,7);
 for(int j=0;j<9;j++){
   double q=35+28*j;
   leaf(q,-12-j*1.2,rand(.69,1.15),(j%2?1:-1)*rand(.46,1.54),j%3==0?0x638950:(j%2?0x89a757:0x477b54));
 }
 for(int j=0;j<3;j++){
   double a=rand(126,170),b=rand(52,134)*(x>850?-1:1);
   ln(145,-17,a,b,0x574326,3);
   oval(a,b,22,26);out(j%2?0xe5953f:0xde6244,0x63432e,3);dot(a-8,b-9,5,8,0xffc461);
 }
 rs();
}
void koel(double sing,double look,double swish){
 int k=0x162c36;
 sv();tr(510,941);
 for(int j:{-1,1}){
   double a=28*j;
   M(a-21,-54);P(a-7,-19);P(a+3,-4);P(a+18,2);sp(k,9);stroke(0x9eab97,4.5);
   for(int i=0;i<3;i++){M(a-2,-6);C(a+24-i*14,-4,a+26-i*14,-2,a+24-i*14,13);sp(k,6);stroke(0x879a8f,2.6);}
 }
 sv();tr(-76,-81);rot(.07*sin(1.4*T)+swish);
 for(int j=0;j<5;j++){
   sv();rot(.047*j-.1);
   M(0,-23);C(-61,-12,-212,64,-241,84);C(-248,96,-230,112,-216,111);C(-156,83,-23,39,6,26);Z();out(j%2?0x1f394c:0x294961,k,4);
   ln(-21,-3,-209,94,0x769895,2.2,.41);rs();}
 rs();
 sv();tr(3,-83);scl(1,1+.025*sin(T*3.9)+.048*sing);
 M(-136,15);C(-90,-39,-86,-91,5,-99);C(65,-111,104,-134,104,-97);
 C(123,-24,75,58,15,58);C(-55,59,-70,27,-136,15);Z();out(0x1d3344,k,5);
 M(-97,18);C(-11,42,69,50,99,-44);C(86,70,6,85,-97,18);Z();fill(0x304b59);
 sv();rot(.041*sin(1.1*T)-.041*sing);
 M(39,-61);C(9,-90,-61,-85,-110,-24);P(-176,28);
 C(-71,22,21,12,48,-35);C(60,-53,53,-57,39,-61);Z();out(0x233f57,k,4.2);
 M(27,-65);C(-4,-70,-47,-60,-101,-7);C(-55,-32,-27,-41,27,-65);Z();fill(0x477488);
 for(int j=0;j<6;j++){M(-11-j*5,-42+j*7);C(-59,-21+j*8,-86,-1+j*4,-139-j*4,8+j*3);stroke(0x759696,2,.52);}
 rs();rs();
 sv();tr(58,-148);rot(look-.23*sing);
 M(-50,-6);C(-44,-93,58,-106,67,-37);C(73,-2,61,37,24,49);
 C(4,60,-39,27,-50,-6);Z();out(0x223848,k,4);
 M(-46,-37);C(-32,-77,22,-95,43,-62);C(3,-74,-20,-53,-46,-37);Z();fill(0x527e87);
 oval(21,-44,15,15);out(0xc34225,0x0d222e,3);circ(21,-44,7.5,0x101d29);circ(23,-47,3,0xfffcea);
 if(fmod(T+.21,5.)<.116)ln(7,-43,36,-44,0x597b78,9);
 sv();tr(57,-23);rot(sing*.33);
 M(1,0);P(58,3);C(47,14,29,16,-2,7);Z();out(0xa6b687,k,3);rs();
 M(-1+57,-39);C(86,-40,118,-32,121,-13);C(98,-22,88,-17,54,-21);Z();out(0xd4dfa1,k,3);
 dot(74,-32,5,2,k);
 for(int j=0;j<4;j++)ln(-3+8*j,7,4+8*j,17,0x53727e,2);
 rs();rs();
}
void draw(){
 // The same branch, breeze and anatomy are used in all shots.
 double z[]={.74,.84,1.02,1.09,.91,.99,.90,.81,.93,1.04,.88,.79,.74};
 double a[]={496,540,480,535,552,612,590,522,483,480,532,510,496};
 double pan=e(U);
 sv();cam(mix(a[sc-1],a[sc],pan),870+23*sin(.12*T),mix(z[sc-1],z[sc],pan));
 rect(-460,-850,2230,3650,0xffedc7);
 circ(728,319,135,0xf2ab55);circ(728,319,126,0xffc068);
 for(int j=0;j<31;j++){
   double u=j*tau/31;ln(728+149*cos(u),319+149*sin(u),728+174*cos(u),319+174*sin(u),0xe69346,3);}
 for(int j=0;j<5;j++){
   double q=-273+396*j+T*2.45;
   dot(q,388+31*cos(j),125,12,white,.77);
   dot(q-13,379+31*cos(j),65,23,white,.87);}
 for(int j=0;j<4;j++){
   int cols[]={0xc5ca94,0x92b28b,0x6ca283,0x518679};
   M(-600,2140);
   for(int i=-600;i<1880;i+=12)P(i,587+160*j+85*sin(i*.008+j*2.6)+27*cos(i*.028+j)+8*sin(i*.081));
   P(1900,2460);P(-600,2460);Z();fill(cols[j]);}
 Random r(93);
 for(int j=0;j<86;j++){
   double x=r(-230,1530),y=r(1140,2230);
   dot(x,y,r(9,78),r(4,19),j%2?0xadc271:0x246462,.46);}
 for(int j=0;j<2;j++){
   double x=j?1195:-66;
   M(x,2490);C(x-97,1254,x+164,717,x-48,-684);sp(ink,138);sp(0x83553a,126);stroke(0xab7143,93);
   for(int k=0;k<15;k++)ln(x+6*sin(k),k*113,x-13,k*113+79,0x553a29,3,.66);}
 for(int j=-1;j<5;j++){
   bool flip=j%2==0;
   spray(flip?1190:-23,182+j*275,j==2?.76:1.3,flip?3.22:.07,j+33);}
 M(-41,1105);C(96,1101,291,994,451,966);C(664,934,961,976,1211,805);
 sp(ink,64);sp(0x895634,56);stroke(0xc18a4c,33);
 for(int j=0;j<9;j++)dot(448+41*j,965-j*2.5,14,5,0x845130,.64);
 double cycle=fmod(T*1.05,2.35);
 double sing=(sc==4||sc==5||sc==6||sc==9||sc==10||sc==12)?g(cycle,.52,.125)+g(cycle,1.06,.204):0;
 koel(sing,.13*sin(T*.91)+.21*sin(T*.32),.057*sin(T*1.64));
 if(sc==4||sc==5||sc==6){
   for(int j=0;j<2;j++){
    double t=cycle-.44-.53*j;
    if(t>=0&&t<.85){
     double x=720+j*76+43*t,y=716-j*74-41*t;
     oval(x,y,14+27*t,14+27*t);out(0xf4b956,ink,3,.9*(1-t/.85));
    }
   }
 }
 spray(-106,1366,1.9,-.12,771);spray(1206,1516,2.1,3.44,991);
 spray(1037,7,1.56,3.,293);
 spray(-92,126,1.91,-.23,61);
 rs();
}
