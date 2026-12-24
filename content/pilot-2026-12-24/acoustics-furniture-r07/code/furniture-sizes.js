// All model units are metres. These are selected example product sizes, not
// dimensions measured from the reference photographs or a promise of fit.
const furnishR02=furnish;
furnish=function(s){
 const p=s.placement,d=s.size;
 if(s.art!=='bed'&&s.art!=='kitchen')return furnishR02(s);
 const m=model(),{box,softBox,line,loop}=m,x=p.x,z=p.z;
 if(s.art==='kitchen'){
  const w=d.width,dep=d.depth,h=d.height,count=Math.round(w/d.module);
  if(Math.abs(count*d.module-w)>.001)throw Error('Kitchen must use complete modules');
  box(x,.10,z,w,h-.14,dep);box(x,h-.04,z,w,.04,dep);
  for(let n=0;n<count;n++){const q=x+n*d.module;
   if(n)line([q,.1,z-.009],[q,h-.04,z-.009]);
   line([q+.35,h-.13,z-.012],[q+.50,h-.13,z-.012]);
  }
  const upperWidth=Math.max(.6,w-.6),uz=z+.25;box(x,1.45,uz,upperWidth,.72,.35);
  for(let n=1;n<Math.round(upperWidth/.6);n++)line([x+n*.6,1.46,uz-.009],[x+n*.6,2.16,uz-.009]);
  loop([x+.065,h+.004,z+.12],[x+.535,h+.004,z+.12],[x+.535,h+.004,z+.47],[x+.065,h+.004,z+.47]);
  line([x+.31,h+.015,z+.47],[x+.31,h+.20,z+.47],[x+.40,h+.24,z+.47],[x+.46,h+.20,z+.47],[x+.46,h+.14,z+.40]);
  const hx=x+w-.59;loop([hx,h+.005,z+.08],[hx+.55,h+.005,z+.08],[hx+.55,h+.005,z+.53],[hx,h+.005,z+.53]);
  for(const a of[.14,.42])for(const b of[.2,.40]){const pts=[];for(let i=0;i<=30;i++)pts.push([hx+a+Math.cos(i/30*Math.PI*2)*.065,h+.009,z+b+Math.sin(i/30*Math.PI*2)*.065]);line(...pts)}
  const fx=x+w+.08;box(fx,0,z-.025,d.fridgeWidth,d.fridgeHeight,d.fridgeDepth);
  line([fx+.015,.85,z-.036],[fx+d.fridgeWidth-.015,.85,z-.036]);line([fx+.08,1.14,z-.045],[fx+.08,1.45,z-.045]);line([fx+.08,.45,z-.045],[fx+.08,.69,z-.045]);
 }else{
  const fw=d.frameWidth,fl=d.frameLength,mw=d.mattressWidth,ml=d.mattressLength;
  // Author in a frontal coordinate system, rotate once for the side-view room.
  const transform=pts=>p.side?pts.map(([a,b,c])=>[x+c,b,z+a]):pts.map(([a,b,c])=>[x+a,b,z+c]);
  const local=model();
  for(const a of[.08,fw-.14])for(const b of[.10,fl-.14])local.box(a,0,b,.055,.22,.055);
  local.softBox(0,.22,0,fw,.18,fl,.045);
  local.softBox((fw-mw)/2,.40,(fl-ml)/2,mw,.15,ml,.07);
  local.softBox(0,.18,fl-.07,fw,.88,.07,.02);
  for(const a of[.15,.88])local.softBox(a,.56,fl-.55,.62,.10,.39,.09);
  local.line([.07,.557,.95],[fw-.07,.557,.95]);
  for(const kind of['faces','edges','details'])m[kind].push(...local[kind].map(transform));
  if(p.nightstand){const nx=x+fw+.15,nz=z+fl-.55;box(nx,0,nz,.43,.48,.43);line([nx+.03,.25,nz-.008],[nx+.4,.25,nz-.008]);line([nx+.215,.48,nz+.2],[nx+.215,.8,nz+.2]);loop([nx+.07,.76,nz+.2],[nx+.36,.76,nz+.2],[nx+.30,.98,nz+.2],[nx+.13,.98,nz+.2])}
 }
 return m;
};
function sizeMeasurements(s){
 const {x,z,side}=s.placement,d=s.size,lines=[];
 const add=(a,b,label)=>lines.push({a,b,label});
 if(s.art==='bed'){
  if(!side){add([x,0,z-.16],[x+d.frameWidth,0,z-.16],'170 см');add([x+d.frameWidth+.17,0,z],[x+d.frameWidth+.17,0,z+d.frameLength],'210 см')}
  else{add([x,0,z-.16],[x+d.frameLength,0,z-.16],'210 см');add([x-.17,0,z],[x-.17,0,z+d.frameWidth],'170 см')}
 }else{add([x,0,z-.16],[x+d.width,0,z-.16],Math.round(d.width*100)+' см')}
 return lines;
}
function measurement(s,dim,t){
 const project=camera(s),A=project(dim.a),B=project(dim.b),dx=B[0]-A[0],dy=B[1]-A[1],len=Math.hypot(dx,dy),nx=-dy/len,ny=dx/len;
 if(len<18)return;
 const progress=ease((t-4.1)/.7);ctx.save();ctx.globalAlpha*=progress;
 // A ruler tick rather than an arbitrary callout arrow. Projected endpoints
 // are derived from exactly the same geometry as the furniture itself.
 drawLine([A.slice(0,2),B.slice(0,2)],1);
 for(const P of[A,B])drawLine([[P[0]-nx*8,P[1]-ny*8],[P[0]+nx*8,P[1]+ny*8]],1);
 const tx=(A[0]+B[0])/2+nx*22,ty=(A[1]+B[1])/2+ny*22;
 ctx.font='400 25px CoFo';ctx.textAlign='center';ctx.textBaseline='middle';ctx.lineWidth=4;ctx.strokeStyle='rgba(0,0,0,.7)';ctx.strokeText(dim.label,tx,ty);ctx.fillStyle='#FFFFFF';ctx.fillText(dim.label,tx,ty);ctx.restore();
}
const sceneR02=scene;
scene=function(n,t,alpha=1){
 sceneR02(n,t,alpha);const s=plan.scenes[n];ctx.save();ctx.globalAlpha=alpha;
 // Product dimensions are part of the useful caption, not an unexplained
 // room measurement. Frame vs mattress are kept distinct.
 ctx.globalAlpha*=ease((t-.4)/.5);ctx.font='400 28px CoFo';const text=s.dimensionLabel,w=ctx.measureText(text).width+44,x=70,y=137;
 ctx.fillStyle='#FFFFFF';ctx.beginPath();ctx.roundRect(x,y,w,51,13);ctx.fill();ctx.fillStyle='#000000';ctx.fillText(text,x+22,y+34);
 ctx.restore();ctx.save();ctx.globalAlpha=alpha;for(const dim of sizeMeasurements(s))measurement(s,dim,t);ctx.restore();
};
