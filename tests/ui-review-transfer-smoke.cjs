// Reproducible browser test for the review-note handoff. Requires Node 20+ and Chrome.
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const http = require('node:http');
const net = require('node:net');
const { spawn } = require('node:child_process');

const root = path.resolve(__dirname, '..');
const app = fs.readFileSync(path.join(root, 'web/app.html'), 'utf8');
const reviewJs = fs.readFileSync(path.join(root, 'web/js/95-review-notes.js'), 'utf8');
const reviewCss = fs.readFileSync(path.join(root, 'web/css/50-review-notes.css'), 'utf8');
const dialog = app.match(/<dialog\b[^>]*id="reviewDlg"[\s\S]*?<\/dialog>/)?.[0];
if (!dialog) throw Error('Could not find the real review dialog in web/app.html');

const version = process.env.REVIEW_VERSION || '19216a6';
const temp = fs.mkdtempSync(path.join(process.env.TEMP || os.tmpdir(), 'izomapa-review-transfer-'));
const downloadsA = path.join(temp, 'profile-a-downloads');
const downloadsB = path.join(temp, 'profile-b-downloads');
fs.mkdirSync(downloadsA); fs.mkdirSync(downloadsB);
const page = `<!doctype html><html lang="cs"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><link rel="stylesheet" href="/review.css"><title>Review transfer smoke test</title></head><body>
<h1>Testovací obrazovka</h1><button id="reviewOpen" class="review-entry" hidden>Otevřít poznámky</button>
<button id="target" aria-label="Testovací ovládací prvek">Testovací cíl</button>
<div class="review-pick-hint" id="reviewPickHint" hidden><span>Vyberte prvek obrazovky</span><button class="px-btn" id="reviewPickCancel" type="button">Zrušit výběr</button></div>
<div class="review-notice" id="reviewNotice" hidden role="status"></div>
${dialog}<script src="/review.js"></script></body></html>`;

const server = http.createServer((req, res) => {
  const pathname = new URL(req.url, 'http://127.0.0.1').pathname;
  const body = pathname === '/' ? page : pathname === '/review.js' ? reviewJs : pathname === '/review.css' ? reviewCss : null;
  if (body === null) { res.writeHead(404); res.end(); return; }
  res.writeHead(200, {'content-type': pathname.endsWith('.js') ? 'text/javascript; charset=utf-8' : pathname.endsWith('.css') ? 'text/css; charset=utf-8' : 'text/html; charset=utf-8'});
  res.end(body);
});
const checks = [];
const assert = (name, condition, detail) => { checks.push({name, passed:!!condition, detail}); if (!condition) throw Error(name + ': ' + JSON.stringify(detail)); };
const sleep = ms => new Promise(r => setTimeout(r, ms));
function freePort() {
  return new Promise((resolve, reject) => {
    const s = net.createServer();
    s.once('error', reject);
    s.listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => resolve(p)); });
  });
}
async function waitFor(fn, label, timeout=10000) {
  const end = Date.now()+timeout;
  while (Date.now()<end) { const result=await fn(); if(result) return result; await sleep(100); }
  throw Error('Timed out waiting for '+label);
}
class BrowserProfile {
  constructor(name, downloadPath) { this.name=name; this.downloadPath=downloadPath; this.pending=new Map(); this.seq=0; this.chrome=null; this.ws=null; this.port=0; }
  async start(url) {
    this.port=await freePort();
    const profile=path.join(temp, 'chrome-'+this.name); fs.mkdirSync(profile);
    const exe=process.env.CHROME_BIN || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
    this.chrome=spawn(exe, ['--headless=new','--disable-gpu','--disable-background-networking','--disable-extensions','--disable-crash-reporter','--no-first-run','--no-default-browser-check','--remote-allow-origins=*','--remote-debugging-port='+this.port,'--user-data-dir='+profile,...(process.env.SD_ISOLATED_CHROME==='1'?['--no-sandbox']:[])], {windowsHide:true,stdio:'ignore'});
    this.chrome.once('exit', code => { for(const p of this.pending.values()) p.reject(Error('Chrome exited: '+code)); });
    const base='http://127.0.0.1:'+this.port;
    const version=await waitFor(async()=>{try{return await fetch(base+'/json/version').then(r=>r.ok?r.json():null)}catch{return null}},this.name+' Chrome CDP');
    const target=await fetch(base+'/json/new?about:blank',{method:'PUT'}).then(r=>{if(!r.ok)throw Error('Unable to open browser tab');return r.json()});
    this.ws=new WebSocket(target.webSocketDebuggerUrl);
    await new Promise((resolve,reject)=>{this.ws.addEventListener('open',resolve,{once:true});this.ws.addEventListener('error',reject,{once:true});});
    this.ws.addEventListener('message',ev=>{
      const msg=JSON.parse(ev.data), p=this.pending.get(msg.id);
      if(!p)return; this.pending.delete(msg.id);
      msg.error?p.reject(Error(msg.error.message)):p.resolve(msg.result);
    });
    this.product=version.Browser;
    await this.call('Page.enable');
    await this.call('Runtime.enable');
    await this.call('Page.setDownloadBehavior',{behavior:'allow',downloadPath:this.downloadPath});
    await this.call('Page.navigate',{url});
    await waitFor(()=>this.evaluate('document.readyState === "complete" && !!document.getElementById("reviewOpen")'),this.name+' fixture load');
    return this;
  }
  call(method,params={}) {
    const id=++this.seq;
    return new Promise((resolve,reject)=>{this.pending.set(id,{resolve,reject});this.ws.send(JSON.stringify({id,method,params}));});
  }
  async evaluate(expression) {
    const r=await this.call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});
    if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);
    return r.result.value;
  }
  async setInput(file) {
    const {root}=await this.call('DOM.getDocument',{depth:-1});
    const {nodeId}=await this.call('DOM.querySelector',{nodeId:root.nodeId,selector:'#reviewImportFile'});
    await this.call('DOM.setFileInputFiles',{files:[file],nodeId});
  }
  async close() { try{this.ws?.close();}catch{} if(this.chrome&&!this.chrome.killed)this.chrome.kill(); }
}
const urlFor = rev => 'http://127.0.0.1:'+server.address().port+'/?review=1&reviewVersion='+encodeURIComponent(rev);
async function waitDownloaded(dir) {
  return waitFor(()=>{const files=fs.readdirSync(dir).filter(f=>f.endsWith('.json'));return files.length?path.join(dir,files[0]):null},'download');
}
async function importFile(browser,file) {
  const previous = await browser.evaluate('document.getElementById("reviewStatus").textContent');
  await browser.setInput(file);
  await browser.evaluate('document.getElementById("reviewImportFile").dispatchEvent(new Event("change", {bubbles:true}))');
  await waitFor(()=>browser.evaluate('document.getElementById("reviewStatus").textContent !== '+JSON.stringify(previous)), 'import status');
}
async function exportFile(browser,dir) {
  await browser.evaluate('document.getElementById("reviewExport").click()');
  return waitDownloaded(dir);
}
(async()=>{
  await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
  const A=new BrowserProfile('A',downloadsA), B=new BrowserProfile('B',downloadsB);
  try {
    await A.start(urlFor(version));
    assert('separate browser process A', A.product && A.chrome.pid, A.product);
    assert('fixture includes picker', await A.evaluate('!!document.getElementById("reviewPick")'), 'reviewPick is present');
    await A.evaluate('document.getElementById("reviewOpen").click(); document.getElementById("reviewPick").click(); document.getElementById("target").click()');
    await A.evaluate('document.getElementById("reviewText").value="Upravit popisek po společné kontrole"; document.getElementById("reviewForm").requestSubmit()');
    await waitFor(()=>A.evaluate('document.querySelectorAll(".review-note").length===1'),'profile A note');
    const original=await exportFile(A,downloadsA);
    const originalBundle=JSON.parse(fs.readFileSync(original,'utf8'));
    assert('export marked to same revision',originalBundle.reviewVersion===version && originalBundle.notes.length===1 && originalBundle.notes[0].resolved===false,originalBundle);
    await importFile(A,original);
    assert('duplicate import is idempotent',await A.evaluate('document.querySelectorAll(".review-note").length===1 && document.getElementById("reviewStatus").textContent.includes("1 duplicitních")'),await A.evaluate('document.getElementById("reviewStatus").textContent'));

    await B.start(urlFor(version));
    assert('separate browser process B', B.product && B.chrome.pid && B.chrome.pid!==A.chrome.pid, {a:A.chrome.pid,b:B.chrome.pid});
    await importFile(B,original);
    assert('profile B receives note',await B.evaluate('document.querySelectorAll(".review-note").length===1 && document.querySelector(".review-note p").textContent.includes("Upravit popisek")'),await B.evaluate('({status:document.getElementById("reviewStatus").textContent,count:document.querySelectorAll(".review-note").length,text:document.querySelector(".review-note p")?.textContent})'));
    await B.evaluate('document.querySelector(".review-note-actions button:last-child").click()');
    const returned=await exportFile(B,downloadsB);
    const returnedBundle=JSON.parse(fs.readFileSync(returned,'utf8'));
    assert('resolve increments note revision',returnedBundle.notes[0].resolved===true && returnedBundle.notes[0].revision===2,returnedBundle.notes[0]);
    await importFile(A,returned);
    assert('resolved state returns to A',await A.evaluate('document.querySelector(".review-note").classList.contains("is-resolved") && document.querySelector(".review-note-state").textContent.startsWith("Vyřešeno")'),await A.evaluate('document.querySelector(".review-note-state").textContent'));

    const conflict={...returnedBundle,notes:returnedBundle.notes.map(n=>({...n,text:n.text+' conflicting payload'}))};
    const conflictFile=path.join(temp,'same-revision-conflict.json');fs.writeFileSync(conflictFile,JSON.stringify(conflict));
    await importFile(A,conflictFile);
    assert('same-revision conflict preserves local note',await A.evaluate('document.querySelector(".review-note p").textContent==="Upravit popisek po společné kontrole" && document.getElementById("reviewStatus").textContent.includes("kolizí")'),await A.evaluate('document.getElementById("reviewStatus").textContent'));

    const wrongVersion=path.join(temp,'wrong-version.json');fs.writeFileSync(wrongVersion,JSON.stringify({...returnedBundle,reviewVersion:'different'}));
    await importFile(B,wrongVersion);
    assert('other revision is rejected without changing notes',await B.evaluate('document.querySelectorAll(".review-note").length===1 && document.getElementById("reviewStatus").textContent.includes("jiné revizi")'),await B.evaluate('document.getElementById("reviewStatus").textContent'));
    const malformed=path.join(temp,'accidental-file.json');fs.writeFileSync(malformed,JSON.stringify({kind:'unrelated',notes:[{text:'oops'}]}));
    await importFile(B,malformed);
    assert('accidental file is rejected without changing notes',await B.evaluate('document.querySelectorAll(".review-note").length===1 && document.getElementById("reviewStatus").textContent.includes("podporovaný formát")'),await B.evaluate('document.getElementById("reviewStatus").textContent'));

    const lost={...returnedBundle,notes:[{...returnedBundle.notes[0],id:'lost-anchor-test',selector:'#removed-on-this-screen',text:'Kotva zmizela'}]};
    const lostFile=path.join(temp,'lost-anchor.json');fs.writeFileSync(lostFile,JSON.stringify(lost));
    await importFile(B,lostFile);
    assert('lost anchor is retained and marked',await B.evaluate('Array.from(document.querySelectorAll(".review-note-state")).some(s=>s.textContent.includes("Kotva chybí"))'),await B.evaluate('Array.from(document.querySelectorAll(".review-note-state"),s=>s.textContent)'));
    await B.evaluate('document.getElementById("reviewOpen").click(); document.querySelectorAll(".review-note")[1].querySelector(".review-note-actions button").click()');
    assert('show on lost anchor leaves dialog open and note intact',await B.evaluate('document.getElementById("reviewDlg").open && document.getElementById("reviewStatus").textContent.includes("Kotva chybí") && document.querySelectorAll(".review-note").length===2'),await B.evaluate('document.getElementById("reviewStatus").textContent'));

    await B.call('Page.navigate',{url:urlFor('different-revision')});
    await waitFor(()=>B.evaluate('document.readyState==="complete" && !document.getElementById("reviewDlg").open'),'different revision load');
    await importFile(B,original);
    assert('separate revision namespace starts empty and rejects file',await B.evaluate('document.querySelectorAll(".review-note").length===0 && document.getElementById("reviewStatus").textContent.includes("jiné revizi")'),await B.evaluate('document.getElementById("reviewStatus").textContent'));

    const image=await A.call('Page.captureScreenshot',{format:'png'});
    fs.writeFileSync(path.join(temp,'profile-a-final.png'),Buffer.from(image.data,'base64'));
    fs.writeFileSync(path.join(temp,'results.json'),JSON.stringify({version,browser:A.product,checks,temp},null,2));
    console.log(JSON.stringify({ok:true,version,browser:A.product,count:checks.length,checks,temp}));
  } finally { await A.close(); await B.close(); server.close(); }
})().catch(err=>{console.error(err.stack||err);process.exitCode=1});
