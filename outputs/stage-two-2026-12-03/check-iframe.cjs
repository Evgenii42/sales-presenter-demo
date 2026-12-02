const{chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const browser=await chromium.launch(require('../../tests/browser-options.cjs')());const result={source:'https://samolet.ru/',checkedAt:new Date().toISOString(),errors:[]};try{
 const p=await browser.newPage({viewport:{width:1440,height:1050}});p.setDefaultTimeout(25000);p.on('console',m=>{if(m.type()==='error'&&/frame|ancestor|refus/i.test(m.text()))result.errors.push(m.text().slice(0,500));});
 await p.route('http://127.0.0.1:1322/__embed-check.html',route=>route.fulfill({contentType:'text/html',body:'<!doctype html><title>Проверка карты Самолета</title><iframe title="Карта Самолета" src="https://samolet.ru/" style="width:100%;height:100vh;border:0"></iframe>'}));
 await p.goto('http://127.0.0.1:1322/__embed-check.html');const frame=p.frameLocator('iframe');await frame.getByRole('button',{name:'На карте',exact:false}).waitFor({timeout:45000});result.siteLoaded=true;
 await frame.getByRole('button',{name:'На карте',exact:false}).click();await frame.getByRole('button',{name:'Увеличить масштаб',exact:true}).waitFor({timeout:45000});result.mapLoaded=true;
 result.iframeUrl=p.frames()[1]?.url();await p.screenshot({path:path.join(__dirname,'actual-site-iframe.png')});
}catch(error){result.error=String(error);}finally{fs.writeFileSync(path.join(__dirname,'iframe-result.json'),JSON.stringify(result,null,2));await browser.close();console.log(JSON.stringify(result));}})();
