/* Small contours restore a coherent action; same full-photo renderer and white caption style. */
const previousHybridArt=art;
function hybridLeaf(x,y,k,p){ctx.save();ctx.translate(x,y);ctx.scale(k,k);stroke('M-16 20 Q-25 -8 17 -24 Q29 8 -16 20 M-16 20 L12 -17 M-7 9 l-8 -7 M2 -3 l12 2',p,2.7);ctx.restore()}
function hybridPaw(x,y,k,p){ctx.save();ctx.translate(x,y);ctx.scale(k,k);stroke('M-13 9 C-15 -1 -6 -10 0 -7 C7 -10 16 -1 13 9 C9 16 6 10 0 12 C-6 10 -9 16 -13 9 M-20 -7 a5 7 0 1 0 10 0 a5 7 0 1 0 -10 0 M-9 -18 a5 7 0 1 0 10 0 a5 7 0 1 0 -10 0 M3 -17 a5 7 0 1 0 10 0 a5 7 0 1 0 -10 0 M14 -5 a5 7 0 1 0 10 0 a5 7 0 1 0 -10 0',p,3.2/k);ctx.restore()}
function hybridScooter(x,y,k,t,p){ctx.save();ctx.translate(x,y);ctx.scale(k,k);const push=Math.sin(t*4.2),leg=push*11;
stroke('M-11 -105 C-15 -125 15 -125 11 -105 C8 -90 -8 -90 -11 -105 M-13 -110 Q-25 -124 -28 -108 Q-23 -99 -15 -105 M13 -110 Q25 -124 28 -108 Q23 -99 15 -105 M-7 -113 Q0 -120 9 -112 M-4 -105 h1 M5 -105 h1 M-4 -98 q5 4 9 -1',p,2.7);
stroke('M-8 -87 Q-17 -77 -13 -64 L-24 -47 Q0 -38 22 -47 L12 -65 Q15 -78 8 -87 M-8 -86 Q0 -77 8 -86 M-12 -76 L-24 -64 L-6 -57 M12 -77 L28 -67 L48 -68 M-13 -63 L12 -63',p,2.8);
stroke('M-13 -46 L-10 -25 L-17 -2 L-5 0',p,3);
stroke(`M10 -45 L${16+leg*.35} -26 L${30+leg} ${-5-Math.max(0,push)*11} L${40+leg} ${-4-Math.max(0,push)*11}`,p,3);
stroke('M-25 1 H51 L56 -2 M50 0 L46 -69 M36 -69 H58 M-29 10 A7 7 0 1 1 -15 10 A7 7 0 1 1 -29 10 M45 10 A7 7 0 1 1 59 10 A7 7 0 1 1 45 10',p,3);ctx.restore()}
art=function(a,t){
 if(!['scooter-story','forest-story','paw-story'].includes(a.kind))return previousHybridArt(a,t);
 const u=t+(a.offset||0),p=ease((u-.35)/.8);if(u<.35)return;
 if(a.kind==='scooter-story'){
  const q=ease((u-.6)/7.6),x=210+q*480,y=646-q*107,k=.86-q*.31;
  stroke('M165 655 Q310 649 425 595 T705 534',ease((u-.8)/4),2.6);
  hybridScooter(x,y,k,u,p);
 }
 if(a.kind==='forest-story'){
  stroke('M525 720 Q550 622 575 550 T655 435',ease((u-.8)/3),3.7);
  for(const [x,y,k,s]of[[210,390,.95,.5],[920,460,1.1,1.8],[820,310,.9,3]])hybridLeaf(x,y,k,ease((u-s)/.8));
 }
 if(a.kind==='paw-story'){
  for(let n=0;n<8;n++){const age=u-.65-n*.58;if(age<0)continue;const q=n/7,x=450+q*235+(n%2?10:-10),y=690-q*235,k=1.05-q*.5;ctx.save();ctx.globalAlpha=ease(age/.25)*Math.max(.4,1-age/6);hybridPaw(x,y,k,1);ctx.restore();}
  const hp=ease((u-5.8)/.9);ctx.save();ctx.translate(850,282);ctx.scale(1.05,1.05);stroke('M0 22 C-75 -25 -33 -65 0 -26 C33 -65 75 -25 0 22 Z',hp,3);ctx.restore();
 }
};
