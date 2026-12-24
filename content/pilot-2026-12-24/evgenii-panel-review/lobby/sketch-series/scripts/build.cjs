const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process'),{once}=require('node:events');
const {chromium}=require(process.env.PLAYWRIGHT || 'C:/Users/ZEA/Documents/ChatGPT/sales-presenter-demo/node_modules/playwright');
const root=path.resolve(__dirname,'../..'),bin=process.env.FFMPEG_DIR || 'C:/Users/ZEA/Documents/Codex/2026-12-11/emtalk-article-media/work/tools';
async function build(id){
 const plan=JSON.parse(fs.readFileSync(path.join(root,id+'.json'),'utf8'));
 const out=path.join(root,id+'.webm'),tmp=out+'.partial';
 if(fs.existsSync(out)||fs.existsSync(tmp))throw Error('Choose a new version');
 const url=(f,type)=>'data:'+type+';base64,'+fs.readFileSync(path.join(root,f)).toString('base64');
 plan.scenes.forEach(s=>s.src=url(s.src,'image/webp'));
 const b=await chromium.launch({channel:'chrome',headless:true,args:['--disable-gpu']});
 try{
 const page=await b.newPage();await page.addScriptTag({path:path.join(__dirname,'../assets/render.js')});await page.addScriptTag({path:path.join(__dirname,'../assets/technical.js')});
 for(const [name,weight] of [['Regular','400'],['Medium','500']])await page.evaluate(async ([url,weight])=>document.fonts.add(await new FontFace('CoFo','url('+url+')',{weight}).load())&&true,[url('inputs/'+name+'.otf','font/otf'),weight]);
 await page.evaluate(f=>init(f),plan);await page.evaluate(u=>loadPlan(u),url('inputs/plan-9855743.svg','image/svg+xml'));
 const enc=cp.spawn(path.join(bin,'ffmpeg.exe'),['-loglevel','error','-n','-f','image2pipe','-c:v','mjpeg','-framerate','25','-i','pipe:0','-an','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libvpx-vp9','-deadline','realtime','-cpu-used','7','-threads','4','-row-mt','1','-crf','30','-b:v','0','-f','webm',tmp],{stdio:['pipe','ignore','inherit'],windowsHide:true});
 const closed=once(enc,'close');
 try{for(let n=0;n<plan.scenes.length;n++){for(let j=0;j<plan.scenes[n].frames;j++){
 const buf=Buffer.from(await page.evaluate(([n,j])=>technicalFrame(n,j),[n,j]),'base64');
 if(!enc.stdin.write(buf))await once(enc.stdin,'drain');
 }console.log(id,n+1)}
 }finally{enc.stdin.end()}
 const [code]=await closed;if(code)throw Error('Encoder failed');fs.renameSync(tmp,out)
 }finally{await b.close()}
}
build(process.argv[2]).catch(e=>{console.error(e);process.exitCode=1});
