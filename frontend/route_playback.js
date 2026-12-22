/* Local GPX/GeoJSON playback. Imported coordinates never become live GPS. */
(function(){
  "use strict";
  const canvas=document.getElementById("routeReplayCanvas"),file=document.getElementById("routeReplayFile"),
    compareFile=document.getElementById("routeCompareFile"),slider=document.getElementById("routeReplayPosition"),
    play=document.getElementById("routeReplayPlay"),status=document.getElementById("routeReplayStatus");
  if(!canvas)return;
  let route=[],compare=[],index=0,playing=false,last=0;
  const valid=p=>Number.isFinite(p.lat)&&Number.isFinite(p.lon)&&Math.abs(p.lat)<=90&&Math.abs(p.lon)<=180&&
    (p.alt===null||Number.isFinite(p.alt))&&(p.acc===null||Number.isFinite(p.acc)&&p.acc>=0&&p.acc<=1000);
  function parse(content,extension){
    if(content.length>20_000_000)throw Error("Route file exceeds 20 MB");
    let points=[];
    if(extension==="geojson"||extension==="json"){
      const doc=JSON.parse(content),feature=doc.features?.[0],coords=feature?.geometry?.coordinates;
      if(doc.type!=="FeatureCollection"||doc.features.length!==1||feature.geometry.type!=="LineString"||!Array.isArray(coords))throw Error("Expected one GeoJSON LineString");
      const stamps=feature.properties?.timestamps||[],accuracy=feature.properties?.accuracy_m||[];
      if(stamps.length&&stamps.length!==coords.length||accuracy.length&&accuracy.length!==coords.length)throw Error("Metadata length mismatch");
      points=coords.map((c,i)=>({lon:Number(c[0]),lat:Number(c[1]),alt:c.length>2?Number(c[2]):null,
        acc:accuracy[i]===null||accuracy[i]===undefined?null:Number(accuracy[i]),
        time:stamps[i]===undefined?i:Number(stamps[i])}));
    }else if(extension==="gpx"){
      const doc=new DOMParser().parseFromString(content,"application/xml");
      if(doc.querySelector("parsererror"))throw Error("Invalid GPX XML");
      points=[...doc.getElementsByTagName("trkpt")].map((node,i)=>{
        const ele=node.getElementsByTagName("ele")[0],time=node.getElementsByTagName("time")[0];
        return{lat:Number(node.getAttribute("lat")),lon:Number(node.getAttribute("lon")),
          alt:ele?Number(ele.textContent):null,acc:null,time:time?Date.parse(time.textContent)/1000:i};});
    }else throw Error("Choose GPX or GeoJSON");
    if(points.length<2||points.length>100000||!points.every(valid)||points.some((p,i)=>!Number.isFinite(p.time)||i>0&&p.time<=points[i-1].time))
      throw Error("Route points or timestamps invalid");
    return points;
  }
  async function load(input,secondary){
    const selected=input.files?.[0];if(!selected)return;
    try{
      const points=parse(await selected.text(),selected.name.split(".").pop().toLowerCase());
      if(secondary)compare=points;else{route=points;index=0;slider.max=String(points.length-1);slider.value="0";
        window.crimsonRoutePlayback.preview=points;window.crimsonRoutePlayback.index=0;}
      status.textContent=(secondary?"COMPARISON ":"LOCAL IMPORT ")+points.length+" POINTS · NO NETWORK UPLOAD";
      draw();
    }catch(error){status.textContent="IMPORT REJECTED · "+error.message;}
  }
  file.addEventListener("change",()=>load(file,false));
  compareFile.addEventListener("change",()=>load(compareFile,true));
  slider.addEventListener("input",()=>{index=Number(slider.value);window.crimsonRoutePlayback.index=index;draw();});
  play.addEventListener("click",()=>{if(!route.length)return;playing=!playing;play.textContent=playing?"Pause":"Play";});
  function draw(){
    const rect=canvas.getBoundingClientRect(),d=Math.min(devicePixelRatio||1,2),w=Math.max(1,rect.width),h=Math.max(1,rect.height);
    canvas.width=Math.round(w*d);canvas.height=Math.round(h*d);
    const c=canvas.getContext("2d");c.setTransform(d,0,0,d,0,0);c.fillStyle="#070b11";c.fillRect(0,0,w,h);
    c.strokeStyle="#30404d";c.lineWidth=1;
    for(let x=0;x<w;x+=32){c.beginPath();c.moveTo(x,0);c.lineTo(x,h);c.stroke();}
    for(let y=0;y<h;y+=32){c.beginPath();c.moveTo(0,y);c.lineTo(w,y);c.stroke();}
    if(!route.length){c.fillStyle="#9aabb5";c.font="12px monospace";c.fillText("IMPORT A LOCAL GPX OR GEOJSON ROUTE",20,h/2);return;}
    const both=route.concat(compare);let xmin=Infinity,xmax=-Infinity,ymin=Infinity,ymax=-Infinity;
    for(const p of both){xmin=Math.min(xmin,p.lon);xmax=Math.max(xmax,p.lon);ymin=Math.min(ymin,p.lat);ymax=Math.max(ymax,p.lat);}
    const top=h*.70,pad=22,s=Math.min((w-pad*2)/Math.max(xmax-xmin,.00001),(top-pad*2)/Math.max(ymax-ymin,.00001));
    const project=p=>[w/2+(p.lon-(xmin+xmax)/2)*s,top/2-(p.lat-(ymin+ymax)/2)*s];
    function stroke(points,color){c.beginPath();points.forEach((p,i)=>{const [x,y]=project(p);i?c.lineTo(x,y):c.moveTo(x,y)});c.strokeStyle=color;c.lineWidth=2;c.stroke();}
    if(compare.length)stroke(compare,"#3fc9d7");stroke(route,"#e32345");
    const point=route[index],[x,y]=project(point);c.beginPath();c.arc(x,y,5,0,Math.PI*2);c.fillStyle="#fff";c.fill();
    if(point.acc!==null){c.beginPath();c.arc(x,y,Math.min(35,Math.max(4,point.acc/10)),0,Math.PI*2);c.strokeStyle="#ffba6b";c.stroke();}
    const alt=route.map(p=>p.alt).filter(v=>v!==null);if(alt.length>1){
      let amin=Infinity,amax=-Infinity;for(const value of alt){amin=Math.min(amin,value);amax=Math.max(amax,value);}
      const base=h*.95,scale=(h*.18)/Math.max(amax-amin,1);
      c.beginPath();route.forEach((p,i)=>{if(p.alt===null)return;let px=pad+i/(route.length-1)*(w-pad*2),py=base-(p.alt-amin)*scale;
        i?c.lineTo(px,py):c.moveTo(px,py)});c.strokeStyle="#c99756";c.lineWidth=1.5;c.stroke();
    }
    c.fillStyle="#d4e0e8";c.font="11px monospace";
    c.fillText(`POINT ${index+1}/${route.length} · ${point.lat.toFixed(5)}, ${point.lon.toFixed(5)}`+(point.acc===null?"":" · ±"+point.acc.toFixed(1)+" m"),12,h-8);
  }
  function tick(now){if(playing&&route.length&&now-last>120){last=now;index=(index+1)%route.length;window.crimsonRoutePlayback.index=index;slider.value=String(index);draw();}requestAnimationFrame(tick);}
  if(typeof ResizeObserver!=="undefined")new ResizeObserver(draw).observe(canvas);
  else window.addEventListener("resize",draw);
  draw();requestAnimationFrame(tick);
  window.crimsonRoutePlayback={parse,preview:[],index:0};
})();
