// Browser check: node tests/check.js  (needs Playwright with Chromium). Serves page/ itself.
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path'),assert=require('assert');
const root=path.join(__dirname,'..','page');
const FAMILIES={'indo-european':'indo-european.json','indo-aryan':'data.json',iranian:'iranian.json',nuristani:'nuristani.json',dravidian:'dravidian.json',
  germanic:'germanic.json',italic:'italic.json',slavic:'slavic.json',baltic:'baltic.json',celtic:'celtic.json',greek:'greek.json',albanian:'albanian.json',armenian:'armenian.json',tocharian:'tocharian.json',anatolian:'anatolian.json',semitic:'semitic.json',turkic:'turkic.json'};
const server=http.createServer((q,r)=>{const f=path.join(root,path.basename(q.url.split('?')[0])||'index.html');
  fs.readFile(f,(e,b)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':f.endsWith('.json')?'application/json':'text/html; charset=utf-8'});r.end(b)})});
(async()=>{
  await new Promise(r=>server.listen(0,r));const url=`http://localhost:${server.address().port}/`;
  const browser=await chromium.launch(),errors=[];
  const open=async(width,scheme)=>{const p=await browser.newPage({viewport:{width,height:950},colorScheme:scheme});p.setDefaultTimeout(15000);p.on('pageerror',e=>errors.push(e.message));return p};
  const go=async(p,hash)=>{await p.goto('about:blank');await p.goto(url+'#'+hash);await p.waitForSelector('tbody tr')};
  const fits=async(p,w)=>assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),w,'page scrolls sideways');
  const blocks=p=>p.$$eval('.fam',f=>f.map(x=>x.dataset.hue+':'+x.querySelectorAll('.form').length).join(' '));
  await Promise.all([[1200,'light'],[390,'dark']].map(async([w,scheme])=>{
    // every family tab: each language column is there, and every starred row shows its star, in all three views
    await Promise.all(Object.entries(FAMILIES).map(async([hash,file])=>{
      const p=await open(w,scheme);await go(p,hash);await fits(p,w);
      const rows=JSON.parse(fs.readFileSync(path.join(root,file),'utf8')),langs=new Set(rows.map(r=>r[0])).size,stars=rows.filter(r=>r[5]).length;
      await p.waitForSelector('.form,.lost');
      // a family with no word for the opening number offers the numbers that have one
      if(!rows.some(r=>r[1]===37)){assert(!await p.$('.form'));const b=await p.$$eval('.lost button',x=>x.map(y=>+y.textContent));
        assert.deepEqual(b,[...new Set(rows.map(r=>r[1]))].sort((x,y)=>x-y));await p.click('.lost button')}
      await p.waitForFunction(n=>document.querySelectorAll('.form').length===n,langs);
      assert.equal(await p.$$eval('tbody td',x=>x.length),langs*2*101,hash+' cells');
      // Nastaliq only for the languages written in it; Naskh for every other Arabic-script one
      for(const [tag,font] of await p.$$eval('[lang$=Arab]',x=>x.map(e=>[e.lang,getComputedStyle(e).fontFamily])))
        assert.equal(/Nastaliq/.test(font),/^(ur|pnb|skr|ks|brh)-/.test(tag),tag+' is set in '+font);
      const seen=[];for(const m of ['','nolat','nonat']){
        if(!await p.evaluate(m=>{const s=[...document.querySelectorAll('select')].find(s=>[...s.options].some(o=>o.value==='nonat'));s.value=m;s.dispatchEvent(new Event('change',{bubbles:true}));s.dispatchEvent(new Event('input',{bubbles:true}));return s.value===m},m))throw Error('no view '+m);
        seen.push(await p.$$eval('tbody .star',x=>x.length))}
      assert.equal(seen[0],stars,hash+' stars');assert.equal(seen[1],stars,hash+' stars, script only');
      assert(seen[2]<=stars,hash+' stars, Latin only'); // figures with no known word have no Latin
      console.log('ok',w,hash,langs,'languages, stars',seen.join('/'));await p.close()}));
    // Compare: remove, add, remember, and removing everything
    const p=await open(w,scheme);await go(p,'compare');const at=async(x,why)=>{await p.waitForTimeout(250);assert.equal(await blocks(p),x,why)};
    const remove=k=>p.click(`.fam[data-hue=${k}] .ftop button`),add=k=>p.click(`#add [data-hue=${k}]`);
    await at('ia:3 ira:3','default');await remove('ira');await at('ia:3','remove');
    await add('nur');await p.click('[data-id=bsh]');await at('ia:3 nur:1','add');
    await p.reload();await p.waitForSelector('tbody tr');await at('ia:3 nur:1','remembered');
    await remove('nur');await remove('ia');await at('','all gone');assert(await p.$eval('main',m=>m.hidden));
    await add('ira');await add('ia');await at('ia:3 ira:3','restored');await fits(p,w);
    // state saved by the first version of the page still loads
    await p.evaluate(()=>localStorage.setItem('ia-numbers','{"n":37,"off":["pi"],"show":"","mode":"s","iso":"ab"}'));
    await go(p,'indo-aryan');assert.equal(await p.$$eval('tbody td',x=>x.length),19*2*101,'old saved state');
    console.log('ok',w,'compare and saved state');await p.close()}));
  await browser.close();server.close();assert.deepEqual(errors,[]);console.log('all passed')
})().catch(e=>{console.error(e);process.exit(1)});
