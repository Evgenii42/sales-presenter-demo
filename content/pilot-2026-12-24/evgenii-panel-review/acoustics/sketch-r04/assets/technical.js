// Shared canvas, stroke reveal and easing come from sketch-webm/render.js.
let archivePlan;async function loadPlan(url){archivePlan=new Image();archivePlan.src=url;await archivePlan.decode()}
const ink='#fff',accent='#bbdefc';
function stroke(path,t=1,width=1.6,color=ink){g.strokeStyle=color;line(path,cl(t),width)}
function solid(path,color){g.fillStyle=color;g.fill(new Path2D('M'+path))}
function txt(s,x,y,size,color=ink,weight=400){g.fillStyle=color;g.font=weight+' '+size+'px CoFo';g.fillText(s,x,y)}
function arrow(x,y,dx,dy,p){g.save();g.translate(x,y);g.rotate(Math.atan2(dy,dx));const len=Math.hypot(dx,dy)*cl(p);stroke('0 0 H'+len,1,2.4,accent);if(len>5)stroke((len-6)+' -4 l6 4 -6 4',1,2,accent);g.restore()}
function plate(x,y,w,d,h,fill='#36536f'){const a=x+' '+y+' l'+d+' '+(-d*.47)+' h'+w+' l-'+d+' '+d*.47+'z';solid(a,fill);stroke(a);const b=x+' '+y+' v'+h+' h'+w+' v-'+h+'z';solid(b,fill);stroke(b);stroke((x+w)+' '+(y+h)+' l'+d+' '+(-d*.47)+' v-'+h)}
function block(y,mode,t){
  const u=ease(t/.9);plate(22,y,142,38,5);
  for(const x of [30,143]){if(mode==='panel')plate(x,y-48*u,8,36,48*u,'#527291');else{plate(x+29,y-64*u,7,6,46*u);plate(x,y-48*u,7,6,48*u)}}
  const a=ease((t-.6)/1);if(a>0)fade(a,()=>plate(22,y-55-(1-a)*17,142,38,6));
  if(mode==='frame'){for(let row=0;row<3;row++)for(let col=0;col<4;col++){const b=ease((t-1.6-row*.25-col*.09)*3);if(b>0)fade(b,()=>plate(40+col*24,y-10-row*11,23,4,10,'#64849a'))}}
  if(mode==='panel'){for(const x of [40,151])arrow(x,y-87,0,24,ease((t-1.5)/.9))}
}
function roomBase(){stroke('14 28 H188 V117 H14 Z',1,1.2);solid('94 28 h8 v89 h-8z','#60819a');stroke('94 28 h8 v89 h-8z');solid('10 117 h182 v7 h-182z','#60819a');stroke('10 117 h182 v7 h-182z')}
function glyph(mode,t){
 const a=ease(t/1.3);
 if(mode==='slab'){
 stroke('35 45 V126 M144 42 V126',a,1.3,accent);
 plate(27,83,114,27,13,'#6a8da4');
 stroke('164 71 h13 M164 84 h13 M173 71 v13',ease(t-.6),1.4);
 txt('200 мм',137,116,12,ink,500);txt('Перекрытие',19,146,11,accent);return}
 if(mode==='apart'||mode==='inside'){
 const inner=mode==='inside',gap=inner?5:12;
 stroke('20 112 l32 -41 h131 l-33 41z',a,1.4,accent);
 let x=inner?109:82;const y=108,h=41*ease(t/.9);
 plate(x,y-h,gap,28,h,'#7192a6');
 if(!inner)for(let j=1;j<=2;j++)stroke(x+' '+(y-h*j/3)+' h'+gap+' l28 -13',a,.8);
 stroke(x+' '+(y+11)+' v8 m0 -4 h'+gap+' m0 -4 v8',ease(t-.7),1.2);
 txt(inner?'80 мм':'200 мм',x-11,144,12,ink,500);
 txt(inner?'Комната':'Кв. 1',23,104,10,accent);txt(inner?'Санузел':'Кв. 2',inner?140:125,89,10,accent);return}
 if(mode==='wallcut'){
 // Axonometric cut through the blockwork, with dimension across the core.
 plate(48,63,73,25,58,'#56758b');for(let i=1;i<4;i++){stroke('48 '+(63+i*14)+' h73',a,.85,accent)}
 for(let i=0;i<4;i++){let x=i%2?70:95;stroke(x+' '+(63+i*14)+' v14',a,.85,accent)}
 stroke('125 125 l25 -12 M123 121 l4 8 M148 109 l4 8',ease(t-.6),1.25);
 txt('Стена',134,142,11,ink,500);txt('Блочная кладка',12,147,10,accent);
 for(let i=0;i<3;i++)stroke((22+i*6)+' '+(79-i)+' q8 10 0 20',ease((t-i*.25)*2),1.4);
 fade(ease(t-2),()=>txt('Масса стены ослабляет звук',14,37,10,ink));return}
 if(mode==='seam'){
 plate(50,63,33,12,53,'#527389');plate(90,63,38,12,53,'#527389');
 const filled=ease((t-1.6)/1.2);
 if(filled>0)fade(filled,()=>{solid('83 63 h7 v53 h-7z','#bbdefc');stroke('83 63 l12 -6 h7 l-12 6',1,1,accent)});
 // The arrow identifies the seam and never implies elimination of flanking.
 stroke('155 103 L143 91 H89',ease((t-.35)/1.3),1.3);txt('Стык',150,118,10,accent);
 txt(filled>.6?'Непрерывное заполнение шва':'Зазор между элементами',13,146,11,ink);return}
 if(mode==='cushion'){
 plate(21,101,145,24,12);const y=87+5*ease(t/1.6);plate(21,y,145,24,8,'#85a9bc');
 for(let i=0;i<18;i++)stroke((22+i*8)+' '+(y+6)+' l5 -4',a,.95);
 plate(21,60+20*ease((t-.6)/1.8),145,24,10);arrow(85,26,0,23,ease((t-1.6)/1.1));txt('Упругий слой',49,139,11);return}
 if(mode==='plan'){const k=Math.min(179/archivePlan.width,123/archivePlan.height);
 g.fillStyle='white';g.fillRect(8,24,186,131);g.drawImage(archivePlan,101-archivePlan.width*k/2,90-archivePlan.height*k/2,archivePlan.width*k,archivePlan.height*k);return}
 if(mode==='panel'||mode==='frame'){block(126,mode,t);return}
 if(mode==='compare'){g.save();g.translate(0,20);g.scale(.52,.65);block(120,'panel',t);g.translate(185,0);block(120,'frame',t);g.restore();txt('Панели',20,132,11);txt('Каркас',125,132,11);return}
 if(mode==='air'||mode==='flank'||mode==='joint'){
 roomBase();if(mode==='air'){stroke('28 68 h7 l9 -7 v24 l-9 -7 h-7z',a);for(let i=0;i<4;i++){let x=49+i*9;stroke(x+' '+(66-i*2)+' q'+(7+i*2)+' '+(8+i*2)+' 0 '+(16+i*4),ease((t-i*.25)*1.5),1.6,accent)}for(let i=0;i<2;i++)stroke((112+i*9)+' 66 q8 8 0 16',ease((t-1.8-i*.3)*2),1.3,accent)}
 else if(mode==='flank'){stroke('39 75 Q48 75 54 100 Q59 120 77 120 H129 Q148 120 156 99',ease((t-.6)/2.3),3,accent);if(t>3)arrow(154,103,4,-10,1)}
 else{for(const [x,y,l,tx,ty,dt] of [[98,62,'Стена',116,62,.3],[63,120,'Пол',28,109,1.1],[98,119,'Стык',116,107,2]]){fade(ease((t-dt)*3),()=>{g.strokeStyle=accent;dot(x,y,4);txt(l,tx,ty,11,ink)})}}return}
 if(mode==='step'){plate(14,86,151,27,9);let dy=8*(1-ease((t-.2)/.8));g.save();g.translate(0,-dy);stroke('49 56 l12 4 9 10 18 2 q7 2 6 8 H55 q-5 -2 -6 -6z',a,2.3);g.restore();for(let i=0;i<3;i++){stroke((67+i*12)+' 94 q14 13 27 0',ease((t-1-i*.25)*1.4),1.6,accent)}arrow(99,101,0,20,ease((t-2)/1));return}
 if(mode==='wrap'){plate(66,56,52,15,71);let p=ease((t-.5)/1.4);plate(120+20*(1-p),56,12,15,71,'#a4c9e6');for(let i=0;i<7;i++)stroke('121 '+(63+i*9)+' l9 -6',p,1,'#36536f');txt('Дома',12,105,11);txt('Снаружи',143,105,11);arrow(28,78,33,0,a);arrow(143,77,12,0,ease((t-2)*1.3));return}
 if(mode==='rooms'){for(let i=0;i<3;i++){fade(ease((t-.35*i)*1.8),()=>{let x=5+i*65;stroke(x+' 57 h55 v43 h-55z');for(let j=1;j<=i;j++)stroke((x+55*j/(i+1))+' 57 v28');txt(String(i+1),x+21,124,16,accent,500)})}return}
}
function technicalScene(n,t,alpha){
 const shot=film.scenes[n],im=imgs[n],mode=shot.motif;
 g.save();g.globalAlpha=alpha;let z=mode==='mop'?1:1+(.012*cl(t/(shot.frames/25))),k=Math.max(640/im.width,H/im.height)*z;
 g.drawImage(im,(640-im.width*k)/2,(H-im.height*k)/2,im.width*k,im.height*k);
 if(mode==='mop'){drawMop(shot,t,alpha);g.restore();return}
 const tech=!['call','rest','desk'].includes(mode);
 if(tech){g.save();g.translate(368,52);g.scale(1.23,1.23);g.fillStyle='rgba(20,48,70,.86)';g.beginPath();g.roundRect(0,0,202,162,9);g.fill();txt(mode==='frame'||mode==='wrap'?'Корпус 17  /  принцип':mode==='plan'?'Эко Бунино  /  архивный план':mode==='wallcut'?'Принцип работы стены':mode==='inside'?'Внутренняя перегородка':mode==='cushion'?'Принцип устройства пола':'Передача звука',12,19,9,accent);g.lineCap=g.lineJoin='round';if(['panel','frame','compare'].includes(mode)){g.translate(mode==='compare'?7.7:2.4,11);g.scale(.88,.88)}glyph(mode,t*(shot.animationSpeed||1));g.restore()}
 else if(mode==='call'||mode==='desk'){g.save();g.translate(306,154);g.shadowColor='#172e47';g.shadowBlur=6;g.lineCap=g.lineJoin='round';stroke('0 0 h47 v31 h-47z M0 31 l-9 7 h66 l-10 -7',ease((t-.4)/1.2),2);if(mode==='call')for(let i=0;i<9;i++){let h=2+5*Math.abs(sin(i*1.4+t*3));stroke((7+i*4)+' '+(15-h)+' v'+(2*h),ease((t-1.3)*2),1.5)}g.restore()}
 const a=ease((t-.22)/.48);g.globalAlpha=alpha*a;
 const left=21,top=tech?90:182;
 g.font='500 14px CoFo';const tw=g.measureText(shot.title).width;
 g.font='400 11px CoFo';const sw=g.measureText(shot.sub).width;
 const width=Math.max(tw,sw)+23;if(tech&&width>342)throw Error('Caption crosses diagram');
 g.fillStyle='white';g.beginPath();g.roundRect(left,top+(1-a)*4,width,47,8);g.fill();
 txt(shot.title,left+11,top+19+(1-a)*4,14,'#121820',500);txt(shot.sub,left+11,top+36+(1-a)*4,11,'#235378');
 g.restore()
}
function technicalFrame(n,j){
 g.setTransform(c.width/640,0,0,c.width/640,0,0);
 const m=n&&j<10?ease((j+1)/10):1;
 if(m<1)technicalScene(n-1,(film.scenes[n-1].frames-1)/25,1);
 technicalScene(n,j/25,m);return c.toDataURL('image/jpeg',.94).split(',')[1]
}


function drawMop(shot,t,alpha){
 const [x,y]=shot.caption,[ex,ey]=shot.target;
 const a=ease((t-.18)/.5),p=ease((t-.62)/1.1);g.save();
 g.font='500 14px CoFo';let w=g.measureText(shot.title).width;
 g.font='400 11px CoFo';w=Math.max(w,g.measureText(shot.sub).width)+22;
 if(x+w>630)throw Error('Caption exceeds frame');
 const sx=Math.max(x+12,Math.min(x+w-12,ex)),sy=ey>y+24?y+47:y;
 g.globalAlpha=alpha*p;g.lineCap=g.lineJoin='round';
 g.shadowColor='rgba(0,0,0,.8)';g.shadowBlur=5;
 let dx=ex-sx,dy=ey-sy,len=Math.hypot(dx,dy),tx=sx+dx*p,ty=sy+dy*p;
 stroke(sx+' '+sy+' L'+tx+' '+ty,1,1.55);
 if(p>.96){g.save();g.translate(ex,ey);g.rotate(Math.atan2(dy,dx));stroke('-6 -3 L0 0 -6 3',1,1.5);g.restore()}
 g.shadowBlur=0;g.globalAlpha=alpha*a;g.fillStyle='white';g.beginPath();g.roundRect(x,y,w,47,8);g.fill();
 txt(shot.title,x+11,y+19,14,'#121820',500);txt(shot.sub,x+11,y+36,11,'#235378');
 g.globalAlpha=alpha*.94;g.fillStyle='#203949';g.beginPath();g.roundRect(16,H-22,129,15,4);g.fill();
 txt('Эко Бунино  /  визуализация',23,H-11,8,'white');
 g.restore()
}
