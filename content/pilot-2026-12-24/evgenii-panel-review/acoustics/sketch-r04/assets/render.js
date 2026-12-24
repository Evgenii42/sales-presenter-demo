const c=document.createElement('canvas'),g=c.getContext('2d'),{sin,cos,PI}=Math,cl=x=>Math.min(1,Math.max(0,x)),ease=x=>cl(x)**2*(3-2*cl(x))
const imgs=[]
let film,H
async function init(f){
 film=f;c.width=f.width;c.height=f.height;H=640*c.height/c.width
 if(f.font){const font=await new FontFace('CoFo','url('+f.font+')').load();document.fonts.add(font)}
 for(let shot of f.scenes){let im=new Image();im.src=shot.src;await im.decode();imgs.push(im)}
}
function at(x,y,s,r,fn){g.save();g.translate(x,y);g.rotate(r);g.scale(s,s);fn();g.restore()}
function fade(a,fn){g.save();g.globalAlpha*=cl(a);fn();g.restore()}
function line(path,p=1,w=2.6,fill=false){
 if(p<=0)return
 let q=new Path2D('M'+path);g.save()
 if(fill){g.fillStyle='rgba(21,51,82,.35)';g.fill(q)}
 if(p<1){let el=document.createElementNS('http://www.w3.org/2000/svg','path');el.setAttribute('d','M'+path);let l=el.getTotalLength();g.setLineDash([p*l,l+2])}
 g.lineWidth=w;g.stroke(q);g.restore()}
function dot(x,y,r,solid=false){g.beginPath();g.arc(x,y,r,0,PI*2);solid?g.fill():g.stroke()}
function shine(x,y,t,s=1){if(t<=0||t>=1.8)return;at(x,y,s*ease(t*4)*ease((1.8-t)*2),.12*sin(5*t),()=>line('0 -14 Q2 -1 11 0 Q1 1 0 15 Q-2 2 -11 0 Q-2 -2 0 -14',1,2))}
function rays(x,y,t,rot=0){if(t<0||t>1.9)return;at(x,y,ease(t*4)*ease((1.9-t)*2),rot,()=>{line('-10 -4 l-10 -9');line('0 -9 l1 -18');line('10 -5 l12 -11')})}
function heart(x,y,t){at(x,y,1+.07*sin(6*t),-.14,()=>line('0 12 C-35 -7 -8 -23 0 -9 C12 -26 30 -4 0 12',ease(t*1.6),2.7))}
function kid(x,y,s,a,girl=false,mode='run'){
let run=mode==='run',v=run?sin(a):0
at(x,y-3*Math.abs(v)*s,s,.04*v,()=>{
 for(let h of [-1,1]){
 let k=h*v
 if(mode==='scoot')line(h===1?'4 -24 L11 -13 L9 -3 l7 1':'-6 -23 L-10 -12 L-25 -5 l5 3',1,3)
 else if(mode==='sit')line(h===1?'4 -23 L20 -23 l4 17 l5 -1':'-5 -23 L10 -20 l3 17 l6 0',1,3)
 else line((5*h)+' -24 L'+(6*h+8*k+4)+' -13 L'+(8*h+16*k-3)+' -2 l6 0',1,3)
 }
 line(girl?'-7 -46 Q1 -49 8 -45 L15 -22 Q0 -19 -14 -22 Z':'-9 -45 Q0 -49 9 -45 L10 -25 L-9 -25 Z',1,2.4,true)
 line('-5 -39 q5 4 11 0',1,1.8)
 if(mode==='scoot')line('-7 -43 Q3 -32 23 -39 M8 -43 L23 -39')
 else if(mode==='wave'){line('-9 -44 Q-22 -41 -22 -55');line('8 -44 L18 -55 L'+(20+6*sin(a))+' -70');rays(25,-72,1,.6)}
 else {line('-8 -43 L'+(-13-7*v)+' -33 L'+(-9-15*v)+' -30');line('8 -43 L'+(14+6*v)+' -34 L'+(19+8*v)+' -40')}
 if(girl)line('-10 -64 Q-26 -80 -25 -55 Q-19 -66 -11 -58',1,2.4,true)
 line('-13 -60 C-13 -81 16 -78 15 -59 C15 -42 -12 -42 -13 -60Z',1,2.6,true)
 line(girl?'-12 -58 Q-2 -61 0 -70 Q4 -63 14 -62':'-12 -63 Q-7 -61 -3 -68 L-2 -64 L6 -69 L14 -64 M-6 -73 l-4 -5 M-4 -74 l1 -6',1,2)
 dot(1,-59,1.4,true);dot(10,-59,1.4,true);line('3 -54 q3 4 6 -1',1,1.7)
 if(mode==='scoot'){line('-12 5 H26 L23 -39 h-7');dot(-10,6,5);dot(29,6,5)}
})}
function dog(x,y,s,a){let v=sin(a)
at(x,y-3*s*Math.abs(v),s,0,()=>{
 line('-17 -20 Q-33 '+(-21+7*v)+' -28 -33 Q-24 -23 -16 -25')
 for(let h of [-1,1])for(let i of [-1,1])line((h*12)+' -12 l'+(i*7*v+h*4)+' 11 l4 0',1,2.8)
 line('-18 -16 Q-21 -29 -5 -26 L10 -26 Q8 -41 22 -41 Q31 -41 31 -34 L39 -32 Q40 -21 27 -21 L19 -22 Q20 -7 4 -9 L-9 -9 Q-18 -9 -18 -16Z',1,2.5,true)
 line('16 -39 Q-1 -39 3 -27 Q11 -19 16 -39',1,2.3,true);dot(26,-34,1.6,true);dot(38,-32,2.2,true);line('27 -21 q5 10 7 -1 M10 -25 l10 5',1,2)
})}
function ball(x,y,r,a){at(x,y,r/14,a,()=>{dot(0,0,14);line('-5 -1 L-1 -6 L5 -3 L4 4 L-3 5 Z M-1 -6 L-2 -14 M5 -3 L13 -5 M4 4 L9 10 M-3 5 L-7 12 M-5 -1 L-14 -2',1,1.7)})}
function leaf(x,y,t,s=1){at(x+11*sin(t*3),y,s,.5*sin(4*t),()=>{
line('-9 10 Q-15 -6 11 -14 Q14 10 -9 10 M-13 15 L5 -7',1,1.9);line('-4 4 l-1 -7 M0 0 l6 -1',1,1.3)})}
function feet(x,y,a,s){at(x,y,s,a,()=>{dot(0,0,4,true);for(let i=-1.5;i<2;i++)dot(i*3.4,-5.7+Math.abs(i)*1.3,1.55,true)})}
function steam(x,y,t){for(let i=0;i<3;i++){let b=(t*.59+i*.31)%1;fade(sin(b*PI),()=>line((x+i*7)+' '+(y-b*15)+' q-5 -5 0 -11 t0 -10',1,1.7))}}
function animate(o,t){
 const u=t-(o.start??0),d=o.duration??2.3
 if(u<0||u>d)return
 const p=u/d,x=o.x??0,y=o.y??0,s=o.scale??1
 fade(ease(u/.22)*ease((d-u)/.26),()=>at(x+((o.toX??x)-x)*p,y+((o.toY??y)-y)*p,s+( (o.toScale??s)-s)*p,o.angle??0,()=>{
 switch(o.type){
 case 'line':line(o.path,ease(u/(o.draw??1.25)),o.weight??2.4);break
 case 'kid':kid(0,0,1,u*8,o.girl,o.mode);break
 case 'dog':dog(0,0,1,u*10);break
 case 'heart':heart(0,0,u);break
 case 'leaf':leaf(0,0,u);break
 case 'rays':rays(0,0,u);break
 case 'shine':shine(0,0,u);break
 case 'ball':ball(0,-Math.abs(sin(PI*p*2))*35,12,u*4);break
 case 'paws':for(let i=0;i<8;i++)fade(ease(u/d*10-i),()=>feet(i%2?7:-7,-i*12,0,1.15-i*.065));break
 case 'cup':line('-17 -24 H17 Q17 1 4 0 H-6 Q-17 -2 -17 -24 M17 -20 C34 -25 28 -7 14 -8 M-22 4 Q0 9 23 4',ease(u/.6),2.2,true);steam(-8,-27,u);break
 default:throw Error('Неизвестный рисунок '+o.type)
 }
 }))
}
function scene(n,t,alpha){
 let shot=film.scenes[n],im=imgs[n],length=shot.frames/25
 g.save();g.globalAlpha=alpha
 const z=1+(shot.zoom??.025)*cl(t/length)
 g.translate(320,H/2);g.scale(z,z);g.translate(-320,-H/2)
 let k=Math.max(640/im.width,H/im.height)
 g.drawImage(im,(640-im.width*k)/2,(H-im.height*k)/2,im.width*k,im.height*k)
 g.lineCap=g.lineJoin='round';g.strokeStyle=g.fillStyle='white';g.lineWidth=2.4
 g.shadowColor='rgba(12,28,44,.68)';g.shadowBlur=5;g.shadowOffsetY=2
 for(let o of shot.art||[])animate(o,t)
 g.restore()
 let list=shot.labels||[]
 g.save();g.globalAlpha=alpha;g.font=(shot.size??10)+'px CoFo,Arial,sans-serif';g.lineJoin=g.lineCap='round'
 let boxes=[]
 for(let j=0;j<list.length;j++){
  const l=list[j],ls=l.text.split('\n').map(s=>s.trim()),w=Math.max(...ls.map(s=>g.measureText(s).width))+22,step=(shot.size??10)*1.3,h=17+step*ls.length
  if(w>630||h>H-10)throw Error('Укоротите плашку '+l.text)
  let x=Math.max(w/2+5,Math.min(635-w/2,l.x*6.4)),y=Math.max(h/2+5,Math.min(H-5-h/2,l.y*H/100)),age=t-(l.start??j*2.52+.26),a=ease(age/.4)
  if(!a)continue
  if(boxes.some(b=>Math.abs(x-b.x)<(w+b.w)/2+3&&Math.abs(y-b.y)<(h+b.h)/2+3))throw Error('Пересечение плашек в сцене '+(n+1)+' — '+l.text)
  boxes.push({x,y,w,h})
  g.save();g.globalAlpha*=a;g.shadowColor='rgba(20,30,50,.22)';g.shadowBlur=6;g.shadowOffsetY=2
  let end=l.target
 if(end){
 let [ex,ey]=end,dx=ex-x,dy=ey-y,ang=Math.atan2(dy,dx),r=ease((age-.27)/.32),xx=x+dx*r,yy=y+dy*r
 g.strokeStyle='white';g.lineWidth=1.6;g.beginPath();g.moveTo(x,y);g.lineTo(xx,yy);for(let b of [-.42,.42]){g.moveTo(xx,yy);g.lineTo(xx-8*cos(ang+b),yy-8*sin(ang+b))}g.stroke()
 }
 g.translate(x,y+6*(1-a));g.fillStyle='white';g.beginPath();g.roundRect(-w/2,-h/2,w,h,7);g.fill();g.shadowColor='transparent';g.strokeStyle='#d5dbe6';g.lineWidth=.48;g.stroke()
 g.fillStyle='black';ls.forEach((s,k)=>g.fillText(s,-w/2+10.5,-h/2+8+step*.77+k*step));g.restore()
}
 g.restore()
}
function render(n,j){
 g.setTransform(c.width/640,0,0,c.width/640,0,0)
 const mix=n&&j<10?ease((j+1)/10):1
 if(mix<1)scene(n-1,(film.scenes[n-1].frames-1)/25,1)
 scene(n,j/25,mix)
 return c.toDataURL('image/jpeg',.96).split(',')[1]
}
