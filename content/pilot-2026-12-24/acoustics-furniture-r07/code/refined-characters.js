// Side-profile adult. Foot trajectories are solved in world coordinates: the
// planted foot stays still while the hip advances, rather than sliding a doll.
function gaitPose(t){
 const period=1.1,speed=28,stance=.62,stride=speed*period*stance,x=166+speed*t;
 const hip=[x,H-18-55-1.0*Math.sin(t/period*4*Math.PI)];
 const legs=[0,.5].map(offset=>{const phase=(t/period+offset)%1,planted=phase<stance;
  const u=planted?phase/stance:(phase-stance)/(1-stance);
  const dx=planted?stride/2-stride*u:-stride/2+stride*ease(u);
  const foot=[x+dx,H-20-(planted?0:12*Math.sin(Math.PI*u))];
  const h=[hip[0]+(offset?2:-2),hip[1]],dx2=foot[0]-h[0],dy2=foot[1]-h[1],dist=Math.hypot(dx2,dy2),L=29;
  const mid=[(h[0]+foot[0])/2,(h[1]+foot[1])/2],bend=Math.sqrt(Math.max(0,L*L-dist*dist/4));
  return{hip:h,knee:[mid[0]+dy2/dist*bend,mid[1]-dx2/dist*bend],foot,planted,phase};
 });return{x,hip,legs,period,speed};
}
function ribbon(points,width,p=1,opacity=1){
 const normals=points.map((a,i)=>{const prev=points[Math.max(0,i-1)],next=points[Math.min(points.length-1,i+1)],dx=next[0]-prev[0],dy=next[1]-prev[1],len=Math.hypot(dx,dy)||1;return[-dy/len,dx/len]});
 const side=sign=>points.map((a,i)=>[a[0]+normals[i][0]*width*sign,a[1]+normals[i][1]*width*sign]);
 const poly=[...side(1),...side(-1).reverse()];g.save();g.globalAlpha*=opacity;
 storyInk('M'+poly.map(q=>q.join(' ')).join(' L')+' Z',p,1.55);g.restore();
}
function storyPerson(x,y,s,mode,t){
 const pose=gaitPose(t),origin=pose.hip,draw=ease(t/.65);
 g.save();g.translate(x,y);g.scale(s,s);g.translate(-origin[0],-(H-18));
 // Far leg, near leg, then the shirt seam. No accidental smiling doll face.
 for(const [i,leg]of pose.legs.entries()){
  ribbon([leg.hip,leg.knee,leg.foot],3.1,draw,i?.95:.63);
  const [fx,fy]=leg.foot;g.save();g.globalAlpha*=i?.95:.63;
  storyInk(`M${fx-3} ${fy-2} Q${fx+3} ${fy-3} ${fx+10} ${fy+1} L${fx+11} ${fy+3} H${fx-4} Z`,draw,1.45);g.restore();
 }
 const hx=origin[0],hy=origin[1],swing=Math.sin(t/pose.period*2*Math.PI),shoulder=[hx+1,hy-34];
 const arm=(side,opacity)=>{const a=swing*side,elbow=[shoulder[0]+a*10+2,shoulder[1]+21],hand=[elbow[0]+8+a*8,elbow[1]+14];ribbon([shoulder,elbow,hand],2.25,draw,opacity);storyInk(`M${hand[0]-2} ${hand[1]-1} q-1 6 3 6 q4 -2 1 -6`,draw,1.35)};
 g.save();g.globalAlpha*=.6;arm(-1,.8);g.restore();
 storyInk(`M${hx-8} ${hy-3} L${hx-9} ${hy-26} Q${hx-10} ${hy-37} ${hx-2} ${hy-40} L${hx+7} ${hy-39} Q${hx+13} ${hy-32} ${hx+10} ${hy-23} L${hx+9} ${hy-2} Q${hx} ${hy+1} ${hx-8} ${hy-3} M${hx-1} ${hy-40} v-5 M${hx+5} ${hy-40} v-5`,draw,1.7);
 // Adult head: one eighth of total height, a restrained profile and hairline.
 storyInk(`M${hx-3} ${hy-45} Q${hx-10} ${hy-49} ${hx-8} ${hy-57} Q${hx-6} ${hy-65} ${hx+3} ${hy-64} Q${hx+10} ${hy-64} ${hx+10} ${hy-57} L${hx+13} ${hy-53} L${hx+10} ${hy-52} Q${hx+11} ${hy-46} ${hx+5} ${hy-45} Z M${hx-8} ${hy-56} Q${hx-1} ${hy-62} ${hx+8} ${hy-58}`,draw,1.6);
 arm(1,1);g.restore();
}
function laptopIntroduction(t){
 g.save();g.translate(440,194);g.lineCap=g.lineJoin='round';
 const p=ease((t-.35)/1.1);
 storyInk('M0 0 V-37 Q0 -40 3 -40 H57 Q60 -40 60 -37 V0 Z M0 0 L-10 13 Q30 18 70 13 L60 0 M22 8 H38',p,1.7);
 for(let i=0;i<9;i++){const h=2+5*Math.abs(Math.sin(i*1.4+t*3));storyInk(`M${9+i*5} ${-20-h} v${2*h}`,ease((t-1.4)*2),1.25)}
 // The original, clear laptop call is the opener; no unsupported seated figure.
 g.restore();
}
const previousStoryScene=technicalScene;
technicalScene=function(n,t,alpha){
 if(film.scenes[n].motif!=='call')return previousStoryScene(n,t,alpha);
 const s=film.scenes[n];g.save();g.globalAlpha=alpha;storyPhoto(s,imgs[n],t);laptopIntroduction(t);storyPill(s,t,alpha);g.restore();
};
