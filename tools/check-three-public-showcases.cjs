/* Read-only check of the three exact links supplied for the presentation. */
const fs = require('fs');
const {chromium} = require('playwright');
(async () => {
  const out = 'outputs/main-video-copy-cleanup-2026-12-21';
  const plan = JSON.parse(fs.readFileSync(out + '/plan.json'));
  const browser = await chromium.launch(require('../tests/browser-options.cjs')());
  const checks = [];
  try {
    for (const workspace of ['final', 'friday-789', 'evgeniiz']) {
      const context = await browser.newContext({viewport:{width:1366,height:900}});
      const page = await context.newPage();
      const url = 'https://evgenii42.github.io/sales-presenter-demo/?demo=1&workspace=' + workspace + '&v=0.46-show3';
      await page.goto(url);
      await page.waitForSelector('#editor-entry:not([disabled])');
      const id = await page.evaluate(() => PresenterWorkspace.id);
      if (id !== workspace) throw Error('Wrong workspace: ' + id);
      const client = await context.newPage();
      await client.goto(new URL(await page.locator('#client-link').getAttribute('href'), url).href);
      await client.waitForSelector('#stage [data-scene]');
      if (new URL(client.url()).searchParams.get('workspace') !== workspace) throw Error('Wrong client workspace');
      checks.push({workspace,url,manager:true,client:true});
      await context.close();
    }
    const root = 'https://evgenii42.github.io/sales-presenter-demo/';
    for (const [file,revision] of [['presentation-edits.json',plan.candidateRevision],['workspaces/friday-789/presentation-edits.json',plan.fridayRevision]]) {
      const response = await fetch(root + file + '?v=0.46-show3');
      const data = await response.json();
      if (data.revision !== revision) throw Error('Pages snapshot is stale: ' + file);
      checks.push({file,revision,ok:true});
    }
    fs.writeFileSync(out + '/public-three-links.json',JSON.stringify({passed:true,checks},null,2));
    console.log('Three public workspaces and two published revisions passed.');
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
