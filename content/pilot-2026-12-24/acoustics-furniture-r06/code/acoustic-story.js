function storyInk(d,p=1,w=2){g.save();g.strokeStyle='#FFFFFF';g.lineCap=g.lineJoin='round';g.shadowColor='rgba(0,0,0,.65)';g.shadowBlur=3;stroke(d.replace(/^M/,''),p,w,'#FFFFFF');g.restore()}
function storyPerson(x,y,s,mode,t){g.save();g.translate(x,y);g.scale(s,s);const p=ease(t/.8),v=mode==='walk'?sin(t*6):0;
 storyInk('M-9 -87 C-12 -103 12 -103 10 -87 C10 -73 -9 -73 -9 -87 M-10 -92 q5 -15 17 -6 M-4 -87 h1 M4 -87 h1 M-3 -80 q4 3 8 -1',p,1.8);
 storyInk('M-5 -74 v6 M5 -74 v6 M-5 -68 Q-17 -66 -17 -53 L-14 -30 H14 L17 -53 Q17 -66 5 -68 M-5 -68 q5 7 10 0',p,2);
 if(mode==='phone'){storyInk('M-16 -57 L-29 -43 L-17 -22 M16 -57 L30 -63 L21 -79 M17 -87 L26 -88 L30 -73 L21 -71 Z',p,2);storyInk('M-10 -30 L18 -28 L28 -12 M11 -30 L32 -28 L36 -11',p,2)}
 else{storyInk(`M-16 -58 L${-25-v*6} -40 L${-21-v*9} -27 M16 -58 L${26+v*6} -43 L${20+v*9} -31 M-11 -30 L${-12+v*10} -15 L${-13+v*16} -2 L${-3+v*16} 0 M10 -30 L${12-v*10} -15 L${15-v*16} -2 L${25-v*16} 0`,p,2)}
 g.restore();
}
function bubble(x,y,t){g.save();g.translate(x,y);storyInk('M-24 -20 H24 Q31 -20 31 -13 V9 Q31 16 24 16 H3 L-9 27 L-7 16 H-24 Q-31 16 -31 9 V-13 Q-31 -20 -24 -20',ease((t-.7)/.8),1.7);for(let n=0;n<3;n++)fade(ease((t-1.6-n*.15)*3),()=>{g.fillStyle='white';g.beginPath();g.arc(-11+n*11,-1,1.8,0,PI*2);g.fill()});g.restore()}
function storyBook(x,y,t){g.save();g.translate(x,y);storyInk('M-35 -19 Q-18 -26 0 -15 Q18 -26 35 -19 V22 Q18 14 0 25 Q-18 14 -35 22 Z M0 -15 V25 M-26 -9 Q-15 -13 -6 -6 M6 -6 Q18 -14 27 -9 M-26 2 Q-15 -2 -6 5 M6 5 Q18 -3 27 2',ease(t/.9),1.7);const u=(t/3)%1;if(t>1)storyInk(`M0 -14 Q${-23*u} -34 ${-33*u} -18 V20 Q${-17*u} 9 0 25`,ease((t-1)/.4),1.3);g.restore()}
function storyPhoto(s,im,t){const r=s.crop||[0,0,1,1],sw=im.width*r[2],sh=im.height*r[3],k=Math.max(640/sw,H/sh)*(1+.012*cl(t/(s.frames/25)));g.drawImage(im,im.width*r[0],im.height*r[1],sw,sh,(640-sw*k)/2,(H-sh*k)/2,sw*k,sh*k)}
function storyPill(s,t,alpha){const a=ease((t-.2)/.4);g.save();g.globalAlpha=alpha*a;g.font='500 14px CoFo';const tw=g.measureText(s.title).width;g.font='400 11px CoFo';const sw=g.measureText(s.sub).width,w=Math.max(tw,sw)+23;if(w>594)throw Error('Caption overflow');g.fillStyle='white';g.beginPath();g.roundRect(21,17+(1-a)*3,w,47,8);g.fill();txt(s.title,32,36+(1-a)*3,14,'#000000',500);txt(s.sub,32,53+(1-a)*3,11,'#000000');g.restore()}
function technicalScene(n,t,alpha){const s=film.scenes[n],im=imgs[n],mode=s.motif;g.save();g.globalAlpha=alpha;storyPhoto(s,im,t);
 const tech=!['call','rest'].includes(mode);
 if(tech){g.save();g.translate(368,84);g.scale(1.13,1.13);g.fillStyle='rgba(20,48,70,.79)';g.beginPath();g.roundRect(0,0,217,168,10);g.fill();const label=mode==='wallcut'?'Межквартирная стена':mode==='inside'?'Внутри квартиры':mode==='cushion'?'Принцип устройства пола':'Как передается звук';txt(label,12,18,9,'#BBDEFC');g.lineCap=g.lineJoin='round';glyph(mode,t*(s.animationSpeed||1));g.restore()}
 if(mode==='call'){storyPerson(353,245,1.05,'phone',t);bubble(408,157,t)}
 if(mode==='air'){bubble(166,154,t);for(let i=0;i<3;i++){const u=(t*.7+i*.29)%1;fade(Math.sin(u*PI),()=>storyInk(`M${217+u*100} 148 q14 18 0 36`,1,2))}}
 if(mode==='step'){const u=ease(t/3.6),x=172+u*126,y=H-18;storyPerson(x,y,1.45,'walk',t);for(let n=0;n<5;n++)if(t>n*.55)fade(ease((t-n*.55)/.2)*.7,()=>storyInk('M'+(164+n*26)+' '+(H-18)+' q7 5 15 0',1,1.5))}
 if(mode==='seam'){g.save();g.translate(123,191);storyInk('M0 -28 V39 M14 -28 V39',ease(t/.6),2);fade(ease((t-.9)/.7),()=>{for(let i=0;i<8;i++)storyInk('M1 '+(-25+i*8)+' L13 '+(-18+i*8),1,1.6)});g.restore()}
 if(mode==='rest')storyBook(301,H-63,t);
 storyPill(s,t,alpha);g.restore()}
function frame(n,j){return technicalFrame(n,j)}
