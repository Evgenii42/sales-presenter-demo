let canvas,ctx,plan,images=[],prepared=[];
const clamp=x=>Math.max(0,Math.min(1,x)),ease=x=>clamp(x)**2*(3-2*clamp(x));
const W=1920,H=1080;
function camera(s){const c=s.camera,v=c.viewport||[0,0,1,1],fy=c.focal*W*v[2]/H;return p=>{const [x,y,z]=p;if(z<=.1)throw Error('Object behind camera');return[(v[0]+v[2]*(c.cx+c.focal*x/z))*W,(c.cy+fy*(c.eye-y)/z)*H,z]}}
function model(){const faces=[],edges=[],details=[];const face=pts=>faces.push(pts),edge=(...pts)=>edges.push(pts);
 function box(x,y,z,w,h,d){const a=[x,y,z],b=[x+w,y,z],c=[x+w,y,z+d],e=[x,y,z+d],A=[x,y+h,z],B=[x+w,y+h,z],C=[x+w,y+h,z+d],E=[x,y+h,z+d];
  for(const q of[[a,b,B,A],[b,c,C,B],[c,e,E,C],[e,a,A,E],[A,B,C,E],[a,e,c,b]])face(q);
  for(const q of[[a,b],[b,c],[c,e],[e,a],[A,B],[B,C],[C,E],[E,A],[a,A],[b,B],[c,C],[e,E]])edge(...q)
 }
 function softBox(x,y,z,w,h,d,r=.055){r=Math.min(r,w/3,d/3);const ring=[[x+r,z],[x+w-r,z],[x+w,z+r],[x+w,z+d-r],[x+w-r,z+d],[x+r,z+d],[x,z+d-r],[x,z+r]],bottom=ring.map(([a,b])=>[a,y,b]),top=ring.map(([a,b])=>[a,y+h,b]);face(top);face([...bottom].reverse());for(let i=0;i<8;i++){const j=(i+1)%8;face([bottom[i],bottom[j],top[j],top[i]]);edge(bottom[i],bottom[j]);edge(top[i],top[j]);edge(bottom[i],top[i])}}
 const line=(...p)=>details.push(p),loop=(...p)=>line(...p,p[0]);
 return{faces,edges,details,box,softBox,line,loop};
}
function furnish(s){const m=model(),{box,softBox,line,loop}=m,p=s.placement;
 if(s.art==='kitchen'){
  const x=p.x,z=p.z,w=p.width,depth=.60;
  box(x,.09,z,w,.77,depth);box(x-.015,.86,z-.015,w+.03,.045,depth+.025);
  for(let n=1;n<4;n++){const q=x+w*n/4;line([q,.1,z-.009],[q,.85,z-.009]);line([q-.13,.79,z-.012],[q-.035,.79,z-.012])}
  const upperWidth=w*.78,uz=z+.25;box(x,1.43,uz,upperWidth,.7,.34);
  for(let n=1;n<3;n++)line([x+upperWidth*n/3,1.45,uz-.009],[x+upperWidth*n/3,2.1,uz-.009]);
  // All fittings lie on the same counter plane; no diagonal floating modules.
  loop([x+.12,.914,z+.12],[x+.61,.914,z+.12],[x+.61,.914,z+.47],[x+.12,.914,z+.47]);
  line([x+.38,.925,z+.47],[x+.38,1.10,z+.47],[x+.47,1.14,z+.47],[x+.53,1.10,z+.47],[x+.53,1.04,z+.40]);
  const hx=x+w-.78;loop([hx,.915,z+.10],[hx+.61,.915,z+.10],[hx+.61,.915,z+.48],[hx,.915,z+.48]);
  for(const a of[.16,.45])for(const b of[.2,.39]){const pts=[];for(let i=0;i<=30;i++)pts.push([hx+a+Math.cos(i/30*Math.PI*2)*.07,.919,z+b+Math.sin(i/30*Math.PI*2)*.065]);line(...pts)}
  const fx=x+w+.08;box(fx,0,z-.025,.64,2.04,.64);line([fx+.015,.85,z-.036],[fx+.625,.85,z-.036]);line([fx+.08,1.14,z-.045],[fx+.08,1.45,z-.045]);line([fx+.08,.45,z-.045],[fx+.08,.69,z-.045]);
 }
 if(s.art==='sofa'){
  const x=p.x,z=p.z,w=2.24;
  for(const a of[x+.1,x+w-.15])for(const b of[z+.09,z+.72])box(a,0,b,.055,.17,.055);
  softBox(x,.17,z,w,.23,.88,.08);softBox(x,.4,z+.72,w,.53,.17,.055);
  for(const a of[x,x+w-.17])softBox(a,.35,z+.02,.17,.31,.79,.055);
  for(let n=0;n<2;n++){softBox(x+.19+n*.94,.40,z+.07,.91,.11,.62,.045);softBox(x+.25+n*.94,.53,z+.59,.80,.33,.13,.04)}
  // Rug, low table and lamp are separate solid objects with shared room perspective.
  loop([x-.25,.005,z-1.03],[x+w+.15,.005,z-1.03],[x+w+.15,.005,z+.45],[x-.25,.005,z+.45]);
  const tx=x+.64,tz=z-.78;softBox(tx,.40,tz,.92,.035,.56,.05);
  for(const a of[tx+.06,tx+.80])for(const b of[tz+.06,tz+.45])box(a,0,b,.04,.4,.04);
  const lx=x+w+.26,lz=z+.7;box(lx-.11,.005,lz-.11,.22,.025,.22);line([lx,.03,lz],[lx,1.40,lz]);
  loop([lx-.22,1.11,lz],[lx+.22,1.11,lz],[lx+.14,1.42,lz],[lx-.14,1.42,lz]);
 }
 if(s.art==='bed'){
  const x=p.x,z=p.z,side=!!p.side;
  if(!side){
   for(const a of[x+.08,x+1.46])for(const b of[z+.10,z+1.86])box(a,0,b,.055,.22,.055);
   softBox(x,.22,z,1.6,.18,2.0,.045);softBox(x+.02,.40,z+.015,1.56,.15,1.96,.07);
   softBox(x-.025,.18,z+1.97,1.65,.88,.07,.02);
   for(const a of[x+.12,x+.86])softBox(a,.56,z+1.52,.62,.10,.39,.09);
   line([x+.035,.557,z+.95],[x+1.565,.557,z+.95]);
  }else{
   for(const a of[x+.10,x+1.86])for(const b of[z+.08,z+1.46])box(a,0,b,.055,.22,.055);
   softBox(x,.22,z,2.0,.18,1.6,.045);softBox(x+.015,.40,z+.02,1.96,.15,1.56,.07);softBox(x+1.97,.18,z-.025,.07,.88,1.65,.02);
   for(const b of[z+.12,z+.86])softBox(x+1.52,.56,b,.39,.10,.62,.09);
   line([x+.95,.557,z+.035],[x+.95,.557,z+1.565]);
  }
  if(p.nightstand){const nx=x+1.82,nz=z+1.42;box(nx,0,nz,.43,.48,.43);line([nx+.03,.25,nz-.008],[nx+.4,.25,nz-.008]);line([nx+.215,.48,nz+.2],[nx+.215,.8,nz+.2]);loop([nx+.07,.76,nz+.2],[nx+.36,.76,nz+.2],[nx+.30,.98,nz+.2],[nx+.13,.98,nz+.2])}
 }
 if(s.art==='dining'){
  const x=p.x,z=p.z;softBox(x,.74,z,1.35,.055,.85,.035);
  for(const a of[x+.08,x+1.22])for(const b of[z+.08,z+.72])box(a,0,b,.045,.74,.045);
  for(const a of[x+.2,x+.83])for(const front of[true,false]){
   const q=front?z-.55:z+.99;softBox(a,.43,q,.40,.05,.42,.025);
   for(const dx of[.025,.34])for(const dz of[.025,.35])box(a+dx,0,q+dz,.035,.43,.035);
   const back=front?q:q+.38;softBox(a,.47,back,.4,.44,.035,.015);
  }
 }
 if(s.art==='bath'){
  const x=p.x,z=p.z;box(x,0,z,.6,.85,.6);line([x+.03,.72,z-.008],[x+.57,.72,z-.008]);
  const pts=[],inner=[];for(let i=0;i<=60;i++){let a=i/60*Math.PI*2;pts.push([x+.3+Math.cos(a)*.205,.39+Math.sin(a)*.205,z-.012]);inner.push([x+.3+Math.cos(a)*.165,.39+Math.sin(a)*.165,z-.014])}line(...pts);line(...inner);
  line([x+.44,.78,z-.012],[x+.51,.78,z-.012]);
 }
 return m;
}
function visiblePaths(s,m){
 const project=camera(s),res=.5,bw=W*res,bh=H*res,buffer=new Float32Array(bw*bh),paths=[];
 function triangle(a,b,c){a=project(a);b=project(b);c=project(c);const A=a.map((v,i)=>i<2?v*res:v),B=b.map((v,i)=>i<2?v*res:v),C=c.map((v,i)=>i<2?v*res:v),den=(B[1]-C[1])*(A[0]-C[0])+(C[0]-B[0])*(A[1]-C[1]);if(Math.abs(den)<1e-6)return;
  const x0=Math.max(0,Math.floor(Math.min(A[0],B[0],C[0]))),x1=Math.min(bw-1,Math.ceil(Math.max(A[0],B[0],C[0]))),y0=Math.max(0,Math.floor(Math.min(A[1],B[1],C[1]))),y1=Math.min(bh-1,Math.ceil(Math.max(A[1],B[1],C[1])));
  for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){const u=((B[1]-C[1])*(x+.5-C[0])+(C[0]-B[0])*(y+.5-C[1]))/den,v=((C[1]-A[1])*(x+.5-C[0])+(A[0]-C[0])*(y+.5-C[1]))/den,w=1-u-v;if(u>=-.001&&v>=-.001&&w>=-.001){const iz=u/A[2]+v/B[2]+w/C[2],i=y*bw+x;if(iz>buffer[i])buffer[i]=iz}}
 }
 for(const f of m.faces)for(let i=1;i<f.length-1;i++)triangle(f[0],f[i],f[i+1]);
 let totalSamples=0,hiddenSamples=0;
 for(const poly of [...m.edges,...m.details]){let run=[];const flush=()=>{if(run.length>1)paths.push(run);run=[]};for(let k=1;k<poly.length;k++){const a=poly[k-1],b=poly[k],A=project(a),B=project(b),steps=Math.max(2,Math.ceil(Math.hypot(B[0]-A[0],B[1]-A[1])/2));for(let j=0;j<=steps;j++){const t=j/steps,q=project(a.map((x,i)=>x+(b[i]-x)*t)),x=Math.floor(q[0]*res),y=Math.floor(q[1]*res),iz=1/q[2],visible=x>=0&&x<bw&&y>=0&&y<bh&&iz+.018/(q[2]*q[2])+.0002>=buffer[y*bw+x];totalSamples++;if(visible)run.push(q.slice(0,2));else{hiddenSamples++;flush()}}}flush()}
 return{paths,stats:{totalSamples,hiddenSamples,visibleSegments:paths.length,faceCount:m.faces.length},project};
}
async function init(p){plan=p;images=[];prepared=[];canvas=document.createElement('canvas');canvas.width=W;canvas.height=H;ctx=canvas.getContext('2d');for(const s of p.scenes){const im=new Image();im.src=s.src;await im.decode();images.push(im);prepared.push(visiblePaths(s,furnish(s)))}}
function drawLine(points,progress){if(progress<=0||points.length<2)return;const lengths=points.slice(1).map((p,i)=>Math.hypot(p[0]-points[i][0],p[1]-points[i][1])),total=lengths.reduce((a,b)=>a+b,0);let remain=total*clamp(progress);ctx.beginPath();ctx.moveTo(...points[0]);for(let i=0;i<lengths.length;i++){const a=points[i],b=points[i+1],f=Math.min(1,remain/(lengths[i]||1));ctx.lineTo(a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f);remain-=lengths[i];if(remain<=0)break}ctx.lineCap=ctx.lineJoin='round';ctx.strokeStyle='rgba(0,0,0,.42)';ctx.lineWidth=7;ctx.stroke();ctx.strokeStyle='#FFFFFF';ctx.lineWidth=4.2;ctx.stroke()}
function pill(title){ctx.font='500 33px CoFo';const w=ctx.measureText(title).width+68,x=62,y=48,h=74,r=21,k=7;ctx.beginPath();ctx.moveTo(x+r+k,y);ctx.lineTo(x+w-r,y);ctx.quadraticCurveTo(x+w,y,x+w-k,y+r);ctx.lineTo(x+w-k,y+h-r);ctx.quadraticCurveTo(x+w-k,y+h,x+w-r-k,y+h);ctx.lineTo(x+r,y+h);ctx.quadraticCurveTo(x,y+h,x+k,y+h-r);ctx.lineTo(x+k,y+r);ctx.quadraticCurveTo(x+k,y,x+r+k,y);ctx.fillStyle='#FFFFFF';ctx.fill();ctx.fillStyle='#000000';ctx.fillText(title,x+34,y+48)}
function scene(n,t,alpha=1){const s=plan.scenes[n],im=images[n];ctx.save();ctx.globalAlpha=alpha;ctx.drawImage(im,0,0,W,H);const paths=prepared[n].paths;for(let i=0;i<paths.length;i++)drawLine(paths[i],ease((t-.8-i/paths.length*1.9)/1.8));ctx.save();ctx.globalAlpha*=ease((t-.15)/.4);pill(s.title);ctx.restore();ctx.restore()}
function frame(n,j){ctx.setTransform(1,0,0,1,0,0);ctx.globalAlpha=1;scene(n,j/25);if(n&&j<10)scene(n-1,(plan.scenes[n-1].frames-1)/25,1-ease(j/10));return canvas.toDataURL('image/jpeg',.94).split(',')[1]}
function geometryReport(){return prepared.map((p,n)=>({scene:n,source:plan.scenes[n].original,art:plan.scenes[n].art,camera:plan.scenes[n].camera,placement:plan.scenes[n].placement,...p.stats,bounds:p.paths.reduce((v,path)=>path.reduce((b,q)=>[Math.min(b[0],q[0]),Math.min(b[1],q[1]),Math.max(b[2],q[0]),Math.max(b[3],q[1])],v),[W,H,0,0])}))}
