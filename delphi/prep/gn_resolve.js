const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage();
  for (const u of process.argv.slice(2)) {
    try { await p.goto(u, {waitUntil:'domcontentloaded', timeout:30000}); await p.waitForTimeout(4000);
      console.log('URL', p.url()); console.log('TITLE', await p.title());
      const txt = await p.evaluate(()=>document.body.innerText);
      const i = txt.indexOf('問責'); console.log(txt.slice(Math.max(0,i-200), i+1500).replace(/\s+/g,' '));
    } catch(e) { console.log('ERR', e.message); }
  }
  await b.close();
})();
