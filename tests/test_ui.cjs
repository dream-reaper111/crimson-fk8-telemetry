// Dependency-free JavaScript logic + renderer smoke test. Mock DOM/canvas, not a real browser.
const fs=require("fs"), vm=require("vm"), assert=require("assert"), path=require("path");
const html=fs.readFileSync(path.join(__dirname,"../FK8_R_Telemetry.html"),"utf8");
const js=html.match(/<script>([\s\S]*?)<\/script>/)[1];
let now=1000, draws=0, receiverResponse=null;
const ctx=new Proxy({createRadialGradient:()=>({addColorStop(){}}),createLinearGradient:()=>({addColorStop(){}})}, {get(t,k){return k in t?t[k]:(...args)=>{draws++;for(const a of args)if(typeof a==="number")assert(Number.isFinite(a),"non-finite canvas coordinate "+k);}},set(t,k,v){t[k]=v;return true;}});
class El{
 constructor(id){this.id=id;this.textContent="";this.value="";this.disabled=false;this.children=[];this.dataset={};this.style={setProperty(){}};let classes=new Set();this.classList={add:k=>classes.add(k),toggle:(k,v)=>{if(v===undefined)v=!classes.has(k);v?classes.add(k):classes.delete(k);return v},contains:k=>classes.has(k)};this.parts={}}
 set innerHTML(v){this._html=v;this.children=[];for(const match of v.matchAll(/data-k="([^"]+)"/g)){let e=new El();e.dataset.k=match[1];this.children.push(e)}} 
 get innerHTML(){return this._html||""}
 append(...v){this.children.push(...v)}
 replaceChildren(...v){this.children=v}
 querySelector(k){return this.parts[k]??=new El(k)}
 querySelectorAll(k){return k==="i"?this.children:[]}
 getBoundingClientRect(){return{width:this.id==='sceneCanvas'?640:550,height:this.id==='sceneCanvas'?310:140}}
 getContext(){return ctx}
 setAttribute(k,v){this[k]=v}
 click(){this.onclick?.()}
}
const ids={};for(const m of html.matchAll(/id="([^"]+)"/g))ids[m[1]]=new El(m[1]);
ids.ownerPhoto.complete=true;ids.ownerPhoto.naturalWidth=2048;
const pages=[...html.matchAll(/data-page="([^"]+)"/g)].map(m=>{let e=new El();e.dataset.page=m[1];return e});
const profiles=[...html.matchAll(/data-profile="([^"]+)"/g)].map(m=>{let e=new El();e.dataset.profile=m[1];return e});
const document={documentElement:new El(),getElementById:(k)=>ids[k],createElement:()=>new El(),querySelectorAll:k=>k==="[data-page]"?pages:k==="[data-profile]"?profiles:k===".metric"?[...ids.leftMetrics.children,...ids.rightMetrics.children]:[]};
const palette={accent:"#fa4054",accent2:"#f9a648",cool:"#63c9ef",muted:"#8595a7",line:"#26313d",text:"#f0f5f9",ok:"#72e5ae",panel:"#101720"};
const s={document,performance:{now:()=>now},requestAnimationFrame(){},devicePixelRatio:1,getComputedStyle:()=>({getPropertyValue:k=>palette[k.slice(2)]}),setTimeout:()=>0,clearTimeout(){},console,confirm:()=>true,Date,URL,AbortSignal,fetch:async(url)=>({ok:true,json:async()=>url==="/api/receiver"?(receiverResponse||{schema:1,status:"NOT_CONFIGURED",reports:[]}):({schema:1,source:"OBD",status:"NOT_CONFIGURED",fields:{},quality:{},timestamp:Date.now()/1000})})};
vm.createContext(s);vm.runInContext(js,s);
const run=x=>vm.runInContext(x,s);
(async()=>{
 assert.equal(ids.sourceText.textContent,"SIMULATED");
 assert(run("nightOn"));run("nightRender(colors(),1)");assert(!ids.nightView.hidden);
 run('setPage("home")');assert(ids.nightView.hidden);ids.nightNav.click();assert(run('nightOn'));
 run('liveLock=true;nightMode(false)');ids.nightNav.click();assert(!run("nightOn"));run('liveLock=false;setPage("home")');

 assert.equal(run("Object.keys(P).length"),16);
 assert(run('validateCanReport({status:"OBSERVING",total_frames:4,frames_per_second:.8,dropped_frames:0,counts_by_id:{"123":4}}).total===4'));
 assert.throws(()=>run('validateCanReport({status:"OBSERVING",total_frames:4,frames_per_second:.8,dropped_frames:0,counts_by_id:{"123":5}})'));
 run('canReport=validateCanReport({status:"OBSERVING",total_frames:4,frames_per_second:.8,dropped_frames:0,counts_by_id:{"123":4}});renderCanReport()');assert.equal(ids.canReportBars.children.length,1);
 ids.powerBtn.click();assert.equal(run("lowPower"),true);assert.equal(run("effectActive()"),false);
 ids.powerBtn.click();assert.equal(run("lowPower"),false);
 ids.brightness.value="70";ids.brightness.oninput();assert.equal(ids.brightnessValue.textContent,"70%");
 ids.warnRpm.value="3000";ids.warnRpm.onchange();assert(ids.warningState.textContent.includes("RPM"));
 ids.warnRpm.value="6800";ids.warnRpm.onchange();run('applyTheme("day");applyTheme("auto");applyTheme("cyber")');
 assert.equal(ids.fxBtn.textContent,"FX ON");
 assert.equal(run("rxProfile"),"cobra480i");assert.equal(run("rxStatus"),"DEMO");
 run('setPage("radar",true);simTime=9;receiverTick(2000);renderUI();drawScene(colors());trend(colors());second(colors())');
 assert.equal(ids.rxControls.style.display,"flex");assert.notEqual(ids.rxCount.textContent,"—");
 assert(run("rxReports.some(r=>r.band==='K')"));
 run('setReceiverMode("OFF")');assert.equal(ids.rxCount.textContent,"—");
 run('setReceiverMode("EXTERNAL")');
 receiverResponse={schema:1,profile:"cobra480i",status:"TEST_FEED",source:"TEST",timestamp:Date.now()/1000,reports:[{band:"LASER",strength:null,direction:"UNKNOWN"}]};
 await run("pollReceiver()");run("renderReceiver()");
 assert.equal(run("rxStatus"),"TEST_FEED");assert.equal(ids.rxLabelLASER.textContent,"REPORTED");assert.equal(ids.rxCount.textContent,"1");
 receiverResponse={...receiverResponse,profile:"uniden",timestamp:Date.now()/1000};
 await run("pollReceiver()");run("renderReceiver()");
 assert.equal(run("rxStatus"),"PROFILE_MISMATCH");assert.equal(ids.rxCount.textContent,"—");
 receiverResponse={...receiverResponse,profile:"cobra480i",timestamp:Date.now()/1000-30};
 await run("pollReceiver()");assert.equal(run("rxReports.length"),0);
 receiverResponse=null;
 run('setReceiverMode("DEMO");setPage("home",true)');

assert.equal(run("effectActive()"),true);
 ids.fxBtn.click();assert.equal(ids.fxBtn.textContent,"FX OFF");assert.equal(run("effectActive()"),false);run("drawScene(colors());drawInstruments(colors())");
 ids.fxBtn.click();assert.equal(run("effectActive()"),true);assert.equal(ids.fxBtn.textContent,"FX ON");
 run('applyTheme("r");applyTheme("cyber");applyTheme("matrix");applyTheme("unknown");');

 assert.equal(run('vehicleView'),"wire");
 assert(html.includes("data:image/webp;base64,"));
 ids.viewPhoto.click();assert.equal(run('vehicleView'),"photo");run('drawScene(colors())');
 ids.viewModel.click();assert.equal(run('vehicleView'),"model");run('drawScene(colors())');
 const originalYaw=run('modelYaw');ids.rotateRight.click();assert.notEqual(run('modelYaw'),originalYaw);
 ids.spinModel.click();assert.equal(run('modelSpin'),true);
 ids.resetModel.click();assert.equal(run('modelYaw'),-.78);assert.equal(run('modelSpin'),false);
 ids.viewScan.click();assert.equal(run('vehicleView'),"scan");run('drawScene(colors())');
 ids.viewWire.click();assert.equal(run('vehicleView'),"wire");run('drawScene(colors());drawInstruments(colors())');
 for(const p of ["home","engine","turbo","trans","handling","fuel","track","radar","record","diag","comb","thermal","gps","compare","service","integrations"]){run(`setPage("${p}",true);drawScene(colors());trend(colors());second(colors())`);assert(ids.leftMetrics.children.length===5)}
 run('setPage("comb",true);renderV7();drawScene(colors());drawCommandSparks(colors())');
 assert.notEqual(ids.mixAFR.textContent,"—");
 assert.equal(ids.mixProvenance.textContent,"SIMULATED");
 assert(run('analyzeCSV(parseCSV("time,AFR\\n0,14.7\\n1,13.2").slice(1),0,1,{afr:1,lambda:null,knock:null}).length===2'));
 assert.throws(()=>run('analyzeCSV([["2","14"],["1","14"]],0,1,{afr:1})'));
 assert.throws(()=>run('validateHondata({schema:1,status:"EXTERNAL_FEED",source:"TEST",timestamp:Date.now()/1000,fields:{afr:14}})'));
 assert(run('validateHondata({schema:1,status:"TEST_FEED",source:"TEST",timestamp:Date.now()/1000,fields:{afr:14}}).fields.afr===14'));
 run('source="OBD";status="CONNECTED";hEnabled=true;hSnapshot={status:"TEST_FEED",timestamp:Date.now()/1000,fields:{afr:12.4}}');
 assert.equal(run('val("afr")'),null);
 run('hSnapshot.status="EXTERNAL_FEED"');assert.equal(run('val("afr")'),12.4);assert.equal(run('signalQuality("afr")'),"ADAPTER / EXTERNAL");
 run('hSnapshot.timestamp=Date.now()/1000-30');assert.equal(run('val("afr")'),null);
 run('setSource("SIM");hEnabled=false;setPage("home",true)');
 assert(run('validateDTC({schema:"fk8-dtc-v1",source:"OBD_MODE03",capturedAt:1,codes:[{code:"P0300",description:"Test"}]}).length===1'));
 assert.throws(()=>run('validateDTC({schema:"fk8-dtc-v1",source:"OBD_MODE03",capturedAt:1,codes:[{code:"bogus",description:"bad"}]})'));
 run('gpsPoint=null;gpsPath=[];gpsLaps=[];gpsLine={lat:0,lon:0};gpsLapStart=1000;gpsArmed=false;acceptGPS({lat:0,lon:.001,acc:5,t:15000},15000);acceptGPS({lat:0,lon:.001,acc:5,t:22000},22000);acceptGPS({lat:0,lon:.0008,acc:5,t:29000},29000);acceptGPS({lat:0,lon:0,acc:5,t:32000},32000)');
 assert.equal(run('gpsLaps.length'),1);
 assert(!run('acceptGPS({lat:0,lon:0,acc:100,t:33000},33000)'));
 run('setPage("gps",true);drawScene(colors());renderV7();setPage("home",true)');
 assert(draws>1000);
 run('profile="idle";frame=sim(2);renderUI()');assert.equal(ids.speed.textContent,"0");assert.equal(ids.gear.textContent,"N");
 run('profile="track";frame=sim(3);renderUI()');assert(Number(ids.speed.textContent)>0);assert.notEqual(ids.stripThrottle.textContent,"—");assert.notEqual(ids.stripBoost.textContent,"—");
 run('metric=true;renderUI()');assert.equal(ids.speedUnit.textContent,"KM/H");
 run('metric=false;startRecording()');for(let i=0;i<8;i++){now+=210;run(`tick(${now})`)}run('stopRecording()');assert(run("samples.length")>=7);
 assert(run('validateSession(pack()).samples.length')>=7);
 assert.equal(run("pack().schema"),"fk8-telemetry-v2");
 assert(run("samples.every(s=>s.rx && s.rx.status==='DEMO')"));
 assert(run("csvContent().includes('receiver_status')"));
 assert(run("csvContent().includes('rpm_age_seconds')"));
 run('setPage("record",true);renderLab()');
 assert.equal(ids.dataLab.hidden,false);assert.notEqual(ids.labMax.textContent,"—");assert.equal(ids.labCoverage.textContent,"100.0%");
 assert(run("buildLabStats().stats.rpm.n===samples.length"));
 run('inspectIndex=0;renderLab()');assert(ids.labCursor.textContent.includes("Engine speed"));
 assert.throws(()=>run('validateSession({...pack(),source:"OBD"})'));
 assert.throws(()=>run('validateSession({...pack(),bookmarks:[{t:9999,label:"bad"}]})'));
 assert(run('validateSession({schema:"fk8-telemetry-v1",source:"SIM",samples:[{t:0,fields:{rpm:800},quality:{rpm:"SIMULATED"}}]}).samples[0].fields.rpm===800'));
 // configurable rate and bookmarks; no phantom sample between target intervals
 ids.logRate.value="1";run('startRecording()');let n0=run("samples.length");now+=200;run(`tick(${now})`);assert(run("samples.length")>n0);let n1=run("samples.length");now+=200;run(`tick(${now})`);assert.equal(run("samples.length"),n1);
 ids.markEvent.click();assert.equal(run("logMarks.length"),1);run("stopRecording()");
 assert.equal(run("validateSession(pack()).bookmarks.length"),1);
 run('cmp[0]=validateSession(pack());cmp[1]=validateSession(pack());setPage("compare",true);renderCompare();drawScene(colors())');
 assert(ids.cmpA.textContent.includes("SIM"));


 assert.throws(()=>run('validateSession({schema:"fk8-telemetry-v1",source:"SIM",samples:[{t:0,fields:{}},{t:-1,fields:{}}]})'));
 run("replay()");assert(run('source==="REPLAY"'));assert(ids.sourceText.textContent.includes("REPLAY"));
 run('setSource("OBD")');await new Promise(r=>setImmediate(r));
 assert.equal(run("status"),"NOT_CONFIGURED");assert.notEqual(run("rxMode"),"DEMO");assert.equal(run("effectActive()"),false);assert.equal(ids.fxBtn.disabled,true);assert.equal(ids.fxBtn.textContent,"FX LOCK");assert.equal(ids.speed.textContent,"—");assert.equal(ids.rpm.textContent,"—");assert.equal(ids.stripThrottle.textContent,"—");assert.equal(ids.stripBoost.textContent,"—");assert.equal(run("Object.keys(frame).length"),0);
 run('setSource("SIM")');assert.equal(ids.sourceText.textContent,"SIMULATED");assert.notEqual(ids.speed.textContent,"—");assert.equal(run("effectActive()"),true);
 class FakeWebSocket{constructor(url){this.url=url}send(body){this.sent=body}close(code=1000){this.onclose?.({code})}}
 s.WebSocket=FakeWebSocket;
 assert.equal(run('validWirelessURL("ws://public.example:8766")'),false);
 assert.equal(run('validWirelessURL("wss://pi.example:8766")'),true);
 ids.wsURL.value="ws://127.0.0.1:8766";ids.wsToken.value="x".repeat(32);ids.wsConnect.click();
 assert.equal(run('source'),"OBD");assert.equal(ids.wsToken.value,"");run('wsSocket.onopen()');assert(run('wsSocket.sent.includes("token")'));
 s.wirelessResponse={schema:1,source:"OBD",status:"CONNECTED",timestamp:Date.now()/1000,fields:{speed:0,rpm:3000},quality:{speed:"MEASURED",rpm:"MEASURED"},ages:{speed:0,rpm:0}};
 run('wsSocket.onmessage({data:JSON.stringify(wirelessResponse)})');assert.equal(run('frame.rpm'),3000);assert(ids.sourceText.textContent.includes("AUTH WS"));
 run('wsSocket.close(1008)');assert.equal(run('frame.rpm'),undefined);assert.equal(run('status'),"AUTH_REJECTED");ids.wsDisconnect.click();assert.equal(run('source'),"SIM");
 console.log("UI logic and renderer smoke tests passed: photo + X-ray + red scan + 3D + rotation + graphical instruments, cyberpunk theme and FX toggle, receiver profile and source switches, external bench data, mismatch/stale rejection, Night Run canvas and 16 pages, demo profiles, units, V2 logging, Data Lab stats, variable rates, bookmarks, RX capture, CSV, legacy import, replay, malformed import rejection, offline OBD fail-closed, "+draws+" canvas calls.");
})().catch(e=>{console.error(e);process.exit(1)});
