let canvas,ctx,plan,images=[];
const clamp=x=>Math.max(0,Math.min(1,x)),ease=x=>clamp(x)**2*(3-2*clamp(x));
async function init(p){plan=p;images=[];canvas=document.createElement('canvas');canvas.width=1920;canvas.height=1080;ctx=canvas.getContext('2d');for(const s of p.scenes){const im=new Image();im.src=s.src;await im.decode();images.push(im)}}
function solve(a,b){a=a.map((r,i)=>[...r,b[i]]);for(let n=0;n<b.length;n++){let k=n;for(let i=n+1;i<b.length;i++)if(Math.abs(a[i][n])>Math.abs(a[k][n]))k=i;[a[n],a[k]]=[a[k],a[n]];const q=a[n][n];if(Math.abs(q)<1e-10)throw Error('Degenerate floor mapping');a[n]=a[n].map(x=>x/q);for(let i=0;i<b.length;i++)if(i!==n){const f=a[i][n];a[i]=a[i].map((x,j)=>x-a[n][j]*f)}}return a.map(r=>r[b.length])}
function projection(s){const a=[],b=[];for(const[[u,v],[x,y]]of[[[0,0],s.floor[0]],[[1,0],s.floor[1]],[[0,1],s.floor[2]],[[1,1],s.floor[3]]]){a.push([u,v,1,0,0,0,-u*x,-v*x]);b.push(x);a.push([0,0,0,u,v,1,-u*y,-v*y]);b.push(y)}const h=solve(a,b);return([u,v,z=0])=>{const d=h[6]*u+h[7]*v+1;return[(h[0]*u+h[1]*v+h[2])/d*1920,((h[3]*u+h[4]*v+h[5])/d-z*s.rise/d)*1080]}}
function wire(){const paths=[];const line=(...p)=>paths.push(p),loop=(...p)=>line(...p,p[0]);
 const box=(x,z,w,d,y,h)=>{const a=[x,z,y],b=[x+w,z,y],c=[x+w,z+d,y],e=[x,z+d,y],A=[x,z,y+h],B=[x+w,z,y+h],C=[x+w,z+d,y+h],E=[x,z+d,y+h];loop(A,B,C,E);line(a,A);line(b,B);line(c,C);line(e,E);loop(a,b,c,e)};
 return{paths,line,loop,box}}
function kitchen(s){const w=wire(),{line,loop,box}=w,x=s.kitchenX??.08,W=.94-x;
 box(x,.02,W,.23,0,.32);for(let i=1;i<4;i++){const u=x+W*i/4;line([u,.25,.02],[u,.25,.31]);line([u-.018,.25,.28],[u+.018,.25,.28])}
 box(x,.015,W*.75,.13,.53,.27);for(let i=1;i<3;i++){const u=x+W*.75*i/3;line([u,.145,.54],[u,.145,.79])}
 // Countertop, inset sink, faucet and hob are schematic furnishing, not supplied finish.
 loop([x+.035,.08,.325],[x+.23,.08,.325],[x+.23,.2,.325],[x+.035,.2,.325]);line([x+.14,.06,.33],[x+.14,.06,.43],[x+.2,.06,.43],[x+.2,.12,.43]);
 loop([x+W*.56,.065,.325],[x+W*.86,.065,.325],[x+W*.86,.21,.325],[x+W*.56,.21,.325]);
 for(const[u,v]of[[.62,.105],[.8,.105],[.62,.17],[.8,.17]]){const pts=[];for(let i=0;i<=24;i++)pts.push([x+W*u+Math.cos(i/24*Math.PI*2)*.025,v+Math.sin(i/24*Math.PI*2)*.018,.33]);line(...pts)}
 box(x+W*.79,.025,W*.2,.2,0,.81);line([x+W*.79,.225,.4],[x+W*.99,.225,.4]);return w.paths}
function sofa(){const w=wire(),{box,line,loop}=w;
 loop([.22,.19,.16],[.22,.14,.36],[.25,.13,.39],[.83,.13,.39],[.86,.14,.36],[.86,.19,.16]);
 loop([.21,.2,.17],[.87,.2,.17],[.87,.43,.17],[.21,.43,.17]);
 loop([.16,.19,.13],[.16,.19,.26],[.18,.18,.28],[.23,.18,.28],[.24,.2,.26],[.24,.44,.13]);
 loop([.84,.19,.13],[.84,.19,.26],[.86,.18,.28],[.91,.18,.28],[.92,.2,.26],[.92,.44,.13]);
 line([.21,.43,.17],[.21,.43,.07],[.87,.43,.07],[.87,.43,.17]);
 line([.54,.2,.17],[.54,.42,.17]);
 loop([.28,.19,.18],[.26,.15,.33],[.45,.15,.34],[.48,.2,.18]);
 loop([.59,.19,.18],[.61,.15,.34],[.8,.15,.33],[.78,.2,.18]);
 for(const u of[.22,.84])for(const v of[.15,.4])line([u,v,0],[u,v,.05]);
 // A floor rug and low coffee table complete one coherent living room.
 loop([.12,.47,.003],[.94,.47,.003],[.94,.94,.003],[.12,.94,.003]);box(.4,.57,.3,.2,.12,.025);for(const u of[.42,.68])for(const v of[.59,.75])line([u,v,0],[u,v,.12]);
 // Reading lamp in the free corner, away from the doorway.
 line([.97,.2,0],[.97,.2,.69]);loop([.89,.2,.48],[1.04,.2,.48],[1.01,.2,.68],[.93,.2,.68]);line([.9,.13,.005],[1.02,.27,.005]);return w.paths}
function bed(s){const w=wire(),{box,line,loop}=w;
 if(s.sideBed){box(.36,.23,.58,.48,.045,.1);box(.36,.23,.58,.48,.145,.045);box(.93,.22,.025,.5,.04,.32);for(const z of[.27,.48])loop([.75,z,.195],[.9,z,.195],[.9,z+.17,.195],[.75,z+.17,.195]);line([.6,.24,.195],[.6,.7,.195]);box(.82,.77,.13,.12,0,.18)}
 else{loop([.28,.11,.185],[.8,.11,.185],[.8,.81,.185],[.28,.81,.185]);line([.28,.11,.185],[.28,.81,.1],[.8,.81,.1],[.8,.11,.185]);loop([.27,.095,.04],[.27,.095,.36],[.81,.095,.36],[.81,.095,.04]);for(const u of[.31,.56])loop([u,.14,.19],[u+.2,.14,.19],[u+.2,.31,.19],[u,.31,.19]);line([.29,.44,.19],[.79,.44,.19]);for(const u of[.31,.77])line([u,.76,0],[u,.76,.1]);if(s.nightstand){box(.83,.12,.13,.17,0,.18);line([.9,.21,.18],[.9,.21,.34]);loop([.85,.21,.31],[.95,.21,.31],[.93,.21,.42],[.87,.21,.42])}}
 return w.paths}
function dining(){const w=wire(),{box,line,loop}=w;box(.3,.3,.46,.38,.28,.035);for(const u of[.33,.73])for(const v of[.33,.65])line([u,v,0],[u,v,.28]);for(const u of[.38,.66])for(const v of[.17,.77]){box(u-.055,v-.04,.11,.1,.15,.025);const back=v<.3?v-.04:v+.06;line([u-.055,back,.17],[u-.055,back,.4],[u+.055,back,.4],[u+.055,back,.17]);for(const a of[-.045,.045])line([u+a,v,0],[u+a,v,.15])}return w.paths}
function bath(){const w=wire(),{box,line,loop}=w;box(.48,.1,.43,.48,0,.65);const ring=[];for(let i=0;i<=40;i++)ring.push([.695+Math.cos(i/40*Math.PI*2)*.145,.581,.31+Math.sin(i/40*Math.PI*2)*.18]);line(...ring);loop([.52,.585,.54],[.87,.585,.54],[.87,.585,.61],[.52,.585,.61]);return w.paths}
function drawLine(points,progress){if(progress<=0)return;const lengths=points.slice(1).map((p,i)=>Math.hypot(p[0]-points[i][0],p[1]-points[i][1])),total=lengths.reduce((a,b)=>a+b,0);let remain=total*clamp(progress);ctx.beginPath();ctx.moveTo(...points[0]);for(let i=0;i<lengths.length;i++){const a=points[i],b=points[i+1],f=Math.min(1,remain/(lengths[i]||1));ctx.lineTo(a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f);remain-=lengths[i];if(remain<=0)break}ctx.lineCap=ctx.lineJoin='round';ctx.strokeStyle='rgba(0,0,0,.32)';ctx.lineWidth=7;ctx.stroke();ctx.strokeStyle='#FFFFFF';ctx.lineWidth=4.8;ctx.stroke()}
function pill(title){ctx.font='500 33px CoFo';const w=ctx.measureText(title).width+68,x=62,y=48,h=74,r=21,skew=7;ctx.beginPath();ctx.moveTo(x+r+skew,y);ctx.lineTo(x+w-r,y);ctx.quadraticCurveTo(x+w,y,x+w-skew,y+r);ctx.lineTo(x+w-skew,y+h-r);ctx.quadraticCurveTo(x+w-skew,y+h,x+w-r-skew,y+h);ctx.lineTo(x+r,y+h);ctx.quadraticCurveTo(x,y+h,x+skew,y+h-r);ctx.lineTo(x+skew,y+r);ctx.quadraticCurveTo(x+skew,y,x+r+skew,y);ctx.fillStyle='#FFFFFF';ctx.fill();ctx.fillStyle='#000000';ctx.fillText(title,x+34,y+48)}
function scene(n,t,alpha=1){const s=plan.scenes[n],im=images[n];ctx.save();ctx.globalAlpha=alpha;ctx.fillStyle='#F4F6FC';ctx.fillRect(0,0,1920,1080);const k=Math.min(1920/im.width,1080/im.height),w=im.width*k,h=im.height*k;ctx.drawImage(im,(1920-w)/2,(1080-h)/2,w,h);
 const p=projection(s),paths=({kitchen,sofa,bed,dining,bath}[s.art])(s),start=.8,drawDuration=4;
 for(let i=0;i<paths.length;i++){const q=ease((t-start-i/paths.length*1.6)/(drawDuration-1.6));drawLine(paths[i].map(p),q)}
 ctx.save();ctx.globalAlpha*=ease((t-.15)/.4);pill(s.title);ctx.restore();ctx.restore()}
function frame(n,j){ctx.setTransform(1,0,0,1,0,0);ctx.globalAlpha=1;scene(n,j/25);if(n&&j<10)scene(n-1,(plan.scenes[n-1].frames-1)/25,1-ease(j/10));return canvas.toDataURL('image/jpeg',.92).split(',')[1]}
