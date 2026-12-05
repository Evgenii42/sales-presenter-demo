/* Branch-aware GitHub fixture: immutable commits, per-ref CAS, actual editor UI. */
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),crypto=require('crypto');
const target=process.env.PROTOTYPE_URL||'http://127.0.0.1:1341/?demo=1',out=path.resolve('test-results/reliable-team-editing');fs.mkdirSync(out,{recursive:true});
const clone=x=>structuredClone(x),hash=x=>crypto.createHash('sha1').update(JSON.stringify(x)).digest('hex'),seed={schemaVersion:2,revision:'initial',scenes:{},layout:{}};
const registry={schemaVersion:1,workspaces:[{id:'final',title:'Итог',ref:'main',path:'presentation-edits.json'},...Array.from({length:10},(_,i)=>({id:'author-'+(i+1),title:'Автор '+(i+1),ref:'codex/edit/author-'+(i+1),path:`workspaces/author-${i+1}/presentation-edits.json`,basePath:`workspaces/author-${i+1}/base.json`}))]};
const refs={},commits=new Map(),trees=new Map(),parents=new Map(),calls=[];let serial=0,putHook,patchHook;
function save(files,parent){const sha=hash([++serial,files]);commits.set(sha,clone(files));if(parent)parents.set(sha,parent);return sha;}
let main={'workspace-registry.json':registry,'presentation-edits.json':seed};refs.main=save(main);
for(const a of registry.workspaces.slice(1))refs[a.ref]=save({...main,[a.path]:seed,[a.basePath]:seed},refs.main);
function advance(ref,fn){const files=clone(commits.get(refs[ref]));fn(files);refs[ref]=save(files,refs[ref]);}
async function attach(c){await c.route('**/*',async r=>{
 const req=r.request(),u=new URL(req.url()),method=req.method(),h={'access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-allow-methods':'GET,PUT,POST,PATCH,OPTIONS'};
 const reply=(status,json)=>r.fulfill({status,json,headers:h});
 if(u.origin===new URL(target).origin&&u.pathname.endsWith('/workspace-registry.json'))return r.fulfill({json:registry,headers:{'X-Presenter-Test-Fixture':'1'}});
 if(u.origin===new URL(target).origin&&u.pathname.endsWith('/presentation-edits.json'))return reply(200,seed);
 if(u.host!=='api.github.com')return r.continue();if(method==='OPTIONS')return r.fulfill({status:204,headers:h});
 const api=decodeURIComponent(u.pathname.replace('/repos/Evgenii42/sales-presenter-demo','')),body=method==='GET'?null:req.postDataJSON();calls.push({api,method,body});
 if(api.startsWith('/git/ref/heads/')){const ref=api.slice(15);return refs[ref]?reply(200,{object:{sha:refs[ref]}}):reply(404,{});}
 if(api==='/git/refs'&&method==='POST'){const ref=body.ref.slice(11);if(refs[ref])return reply(422,{});refs[ref]=body.sha;return reply(201,{object:{sha:body.sha}});}
 if(api.startsWith('/contents/')){const p=api.slice(10),sha=refs[u.searchParams.get('ref')]||u.searchParams.get('ref'),files=commits.get(sha);if(method==='GET'){const d=files?.[p];return d===undefined?reply(404,{}):reply(200,{sha:hash(d),content:Buffer.from(JSON.stringify(d)).toString('base64')});}
   if(putHook)await putHook(body);const ref=body.branch,current=commits.get(refs[ref]);if(body.sha!==hash(current?.[p]))return reply(409,{});advance(ref,f=>f[p]=JSON.parse(Buffer.from(body.content,'base64').toString('utf8')));return reply(200,{commit:{sha:refs[ref]}});}
 if(api.startsWith('/git/commits/')&&method==='GET')return reply(200,{tree:{sha:api.slice(13)}});
 if(api==='/git/trees'){const sha=hash(body);trees.set(sha,body);return reply(201,{sha});}
 if(api==='/git/commits'&&method==='POST'){const tree=trees.get(body.tree),files=clone(commits.get(tree.base_tree));for(const e of tree.tree){if(e.content)files[e.path]=JSON.parse(e.content);else{const blob=[...commits.values()].flatMap(Object.values).find(v=>hash(v)===e.sha);if(!blob)throw Error('Unknown Git blob');files[e.path]=clone(blob);}}const sha=save(files,body.parents[0]);return reply(201,{sha});}
 if(api.startsWith('/git/refs/heads/')&&method==='PATCH'){if(patchHook)await patchHook();const ref=api.slice(16);if(body.force!==false||parents.get(body.sha)!==refs[ref])return reply(422,{});refs[ref]=body.sha;return reply(200,{object:{sha:body.sha}});}
 return reply(404,{});
 });}
const checks=[],errors=[];function check(name,ok){checks.push({name,ok});console.log(name,ok);if(!ok)throw Error(name);}
async function open(c,id){const p=await c.newPage();p.on('pageerror',e=>errors.push(e.message));const u=new URL(target);u.searchParams.set('workspace',id);await p.goto(u.href);await p.waitForSelector('#editor-entry:not([disabled])');return p;}
async function unlock(p){await p.locator('#editor-entry').click();await p.getByRole('textbox',{name:'Код редактирования'}).fill('8378');await p.keyboard.press('Enter');}
async function title(p,value){await p.locator('.editor-toolbar').getByRole('button',{name:'Тексты',exact:true}).click();await p.getByRole('textbox',{name:'Заголовок для клиента',exact:true}).fill(value);await p.locator('.editor-dialog .primary').click();}
async function publish(p){await p.locator('.editor-toolbar').getByRole('button',{name:'Опубликовать',exact:true}).click();await p.getByRole('textbox',{name:'GitHub-токен'}).fill('qa-token');await p.locator('.editor-dialog .primary').click();}
(async()=>{const browser=await chromium.launch(require('./browser-options.cjs')());try{
 const c=await browser.newContext({viewport:{width:1600,height:1100}});c.setDefaultTimeout(15000);await attach(c);
 const a=await open(c,'author-1'),b=await open(c,'author-2');await unlock(a);await unlock(b);check('Registry enables arbitrary authors',await a.evaluate(()=>PresenterWorkspace.choices.length===11&&PresenterWorkspace.ref==='codex/edit/author-1'));
 await title(a,'АВТОР А');await title(b,'АВТОР Б');const initialMain=refs.main;
 let release,arrivals=0;const gate=new Promise(r=>release=r);putHook=async()=>{if(++arrivals===2)release();await gate;};await Promise.all([publish(a),publish(b)]);await Promise.all([a,b].map(p=>p.locator('.editor-dialog').waitFor({state:'detached'})));putHook=null;
 check('Overlapping UI saves update independent refs',calls.filter(x=>x.method==='PUT').map(x=>x.body.branch).sort().join('|')==='codex/edit/author-1|codex/edit/author-2'&&refs.main===initialMain);
 // Same browser profile, same author: second writer is rejected, then can take over.
 const second=await open(c,'author-1');await unlock(second);await second.locator('.editor-dialog [role=status]').filter({hasText:'другой вкладке'}).waitFor();check('Second tab cannot become a writer',!await second.evaluate(()=>document.body.classList.contains('editor-on')));await second.locator('.editor-dialog').getByRole('button',{name:'Отмена',exact:true}).click();await a.locator('.editor-toolbar').getByRole('button',{name:'Готово',exact:true}).click();await unlock(second);await second.waitForSelector('body.editor-on');check('Lock handover reloads the latest published content',await second.locator('#stage h1').innerText()==='АВТОР А');
 // Force-close a pending dialog to exercise the generation guard independently of disabled Cancel.
 await title(second,'ОТПРАВЛЕННЫЙ СНИМОК');let finish,entered;const pending=new Promise(r=>finish=r),inPut=new Promise(r=>entered=r);putHook=async()=>{entered();await pending;};await publish(second);await inPut;
 check('Cancel is disabled after sending',await second.locator('.editor-dialog').getByRole('button',{name:'Отмена',exact:true}).isDisabled());await second.evaluate(()=>{const d=document.querySelector('.editor-dialog');d.close();d.remove();});await title(second,'БОЛЕЕ НОВЫЙ ЧЕРНОВИК');finish();putHook=null;await second.locator('.editor-status').filter({hasText:'Более новые правки'}).waitFor();check('Late response retains newer edits',await second.locator('#stage h1').innerText()==='БОЛЕЕ НОВЫЙ ЧЕРНОВИК'&&await second.evaluate(()=>localStorage.getItem(PresenterWorkspace.key('samolet.presenter.edits.v2')).includes('БОЛЕЕ НОВЫЙ')));
 advance('codex/edit/author-1',f=>{f['workspaces/author-1/presentation-edits.json'].scenes.$global={fields:{'nav-title-company':'ВНЕШНИЙ ТЕКСТ'},objects:[],images:{}};});await publish(second);await second.locator('.editor-dialog [role=status]').filter({hasText:'изменилась после открытия'}).waitFor();check('Payload comparison catches unchanged revision labels',true);await second.locator('.editor-dialog').getByRole('button',{name:'Отмена',exact:true}).click();
 // Owner model with ten authors. Independent fields merge; accepted author snapshots become their own bases.
 const owner=await c.newPage();owner.on('pageerror',e=>errors.push(e.message));await owner.goto(new URL('workspaces.html',target).href);await owner.waitForFunction(()=>window.PresenterTeam&&document.querySelectorAll('.copy').length===11);
 await owner.locator('#load-workspaces').click();await owner.locator('#merge-review').waitFor();check('Team UI blocks release on conflicting text',await owner.locator('.conflict').count()>0&&await owner.locator('#sync-workspaces').isDisabled());
 while(await owner.locator('.conflict input:not(:checked)').count()&&await owner.locator('#sync-workspaces').isDisabled()){
  const unresolved=await owner.locator('.conflict').evaluateAll(nodes=>nodes.findIndex(n=>!n.querySelector('input:checked')));if(unresolved<0)break;await owner.locator('.conflict').nth(unresolved).locator('input').last().check();
 }
 check('Explicit team UI conflict choices enable release',await owner.locator('#sync-workspaces').isEnabled());await owner.locator('#merge-token').fill('qa-token');await owner.locator('#sync-workspaces').click();await owner.locator('#merge-status').filter({hasText:'Готово.'}).waitFor();check('Team UI releases the selected snapshot',Boolean(commits.get(refs.main)['team-state.json']));
 // Independent scenario, preserving deterministic inputs for the ten-author merge.
 refs.main=save(main);for(const x of registry.workspaces.slice(1))advance(x.ref,f=>{f[x.path]=clone(seed);f[x.path].scenes.$global={fields:{['nav-title-'+(x.id==='author-1'?'company':x.id)]:x.id},objects:[],images:{}};});
 await owner.evaluate(async()=>{window.qaSnapshot=await PresenterTeam.load('qa-token');window.qaResult=PresenterTeam.merge(qaSnapshot);});check('Ten author snapshots merge independent fields',await owner.evaluate(()=>qaResult.unresolved===0&&Object.keys(qaResult.doc.scenes.$global.fields).length===10));
 const frozen=refs['codex/edit/author-3'];advance('codex/edit/author-3',f=>f['workspaces/author-3/presentation-edits.json'].scenes.$global.fields['nav-title-author-3']='ПОЗЖЕ');
 await owner.evaluate(()=>PresenterTeam.release(qaSnapshot,qaResult.doc,'qa-token'));check('Release leaves all author refs intact',refs['codex/edit/author-3']!==frozen&&Object.keys(commits.get(refs.main)['team-state.json'].receipts).length===10);
 await owner.evaluate(async()=>{window.qaSnapshot=await PresenterTeam.load('qa-token');window.qaResult=PresenterTeam.merge(qaSnapshot);});check('Only changes after accepted snapshots reappear',await owner.evaluate(()=>qaSnapshot.authors.filter(x=>x.changed).map(x=>x.id).join()==='author-3'&&qaResult.doc.scenes.$global.fields['nav-title-author-3']==='ПОЗЖЕ'));
 // Main CAS failure leaves receipt and final at one consistent old snapshot.
 const old=refs.main;advance('main',f=>f['owner-note.json']={changed:true});let rejected=false;try{await owner.evaluate(()=>PresenterTeam.release(qaSnapshot,qaResult.doc,'qa-token'));}catch{rejected=true;}check('Changed final rejects stale release',rejected&&commits.get(refs.main)['presentation-edits.json'].scenes.$global.fields['nav-title-author-3']==='author-3');
 await owner.evaluate(async()=>{window.qaSnapshot=await PresenterTeam.load('qa-token');window.qaResult=PresenterTeam.merge(qaSnapshot);});let raced=false;patchHook=()=>{advance('main',f=>f['racing-owner.json']={changed:true});};
 try{await owner.evaluate(()=>PresenterTeam.release(qaSnapshot,qaResult.doc,'qa-token'));}catch{raced=true;}patchHook=null;check('Race at main ref update leaves final and receipts unchanged',raced&&commits.get(refs.main)['presentation-edits.json'].scenes.$global.fields['nav-title-author-3']==='author-3');
 // Registering another author initializes its own baseline without touching existing author refs.
 const existing=refs['codex/edit/author-1'];await owner.evaluate(()=>PresenterTeam.register('brand-anna','Анна','qa-token'));check('Owner can create an isolated additional author',refs['codex/edit/brand-anna']&&refs['codex/edit/author-1']===existing&&commits.get(refs.main)['workspace-registry.json'].workspaces.length===12);
 // Retry after a failed registry commit keeps the initialized author branch and its new edits.
 let once=true;patchHook=()=>{if(once){once=false;advance('main',f=>f['another-owner.json']={changed:true});}};
 let interrupted=false;try{await owner.evaluate(()=>PresenterTeam.register('brand-boris','Борис','qa-token'));}catch{interrupted=true;}patchHook=null;
 check('Registration race preserves the unpublished branch',interrupted&&Boolean(refs['codex/edit/brand-boris']));
 advance('codex/edit/brand-boris',f=>f['workspaces/brand-boris/presentation-edits.json'].scenes.$global={fields:{'nav-title-company':'СОХРАНИТЬ БОРИСА'},objects:[],images:{}});const boris=refs['codex/edit/brand-boris'];
 await owner.evaluate(()=>PresenterTeam.register('brand-boris','Борис','qa-token'));check('Registration retry does not reset author edits',refs['codex/edit/brand-boris']===boris);
 // A referenced media blob is promoted with final and receipts, and missing media blocks release.
 const media='media/editor/12345678-1234-1234-1234-123456789abc.webm',a1=registry.workspaces[1];advance(a1.ref,f=>{f[media]={binary:'webm-fixture'};f[a1.path].scenes.$global.images={hero:{src:media,kind:'video',fit:'cover',muted:true,loop:false}};});
 await owner.evaluate(async()=>{window.qaSnapshot=await PresenterTeam.load('qa-token');window.qaResult=PresenterTeam.merge(qaSnapshot);});
 await owner.evaluate(()=>PresenterTeam.release(qaSnapshot,qaResult.doc,'qa-token'));check('Release promotes the immutable media blob',commits.get(refs.main)[media]?.binary==='webm-fixture');
 advance(a1.ref,f=>{f[a1.path].scenes.$global.images.hero.src='media/editor/99999999-1234-1234-1234-123456789abc.webm';});
 await owner.evaluate(async()=>{window.qaSnapshot=await PresenterTeam.load('qa-token');window.qaResult=PresenterTeam.merge(qaSnapshot);});const beforeMissing=refs.main;let missing=false;try{await owner.evaluate(()=>PresenterTeam.release(qaSnapshot,qaResult.doc,'qa-token'));}catch{missing=true;}check('Missing media blocks the entire release',missing&&refs.main===beforeMissing);
 check('No runtime exceptions',errors.length===0);await c.close();
 }finally{await browser.close();fs.writeFileSync(path.join(out,'team-verification.json'),JSON.stringify({checks,errors},null,2));}console.log(JSON.stringify({passed:checks.length,errors}));})().catch(e=>{console.error(e);process.exit(1)});
