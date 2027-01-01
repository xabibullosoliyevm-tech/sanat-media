// Brauzerda (aistudio.google.com tabida) ishlaydi: IndexedDB 'qy' dagi img1..4 + voice + overlay.webm -> MediaRecorder mp4
window.__compose=async function(cfgUrl,ovUrl){
const C=await (await fetch(cfgUrl)).json(); const W=1080,H=1920,IW=C.iw,IH=C.ih;
const db=await new Promise((res,rej)=>{const r=indexedDB.open('qy',1); r.onsuccess=()=>res(r.result); r.onerror=rej});
const get=k=>new Promise(res=>{const q=db.transaction('f').objectStore('f').get(k); q.onsuccess=()=>res(q.result)});
const imgs={}; for(const k of [1,2,3,4]){const im=new Image(); im.src=await get('img'+k); await im.decode(); imgs[k]=im}
const ease=t=>{t=Math.min(Math.max(t,0),1);return t*t*(3-2*t)};
const zoom=(keys,t)=>{if(t<=keys[0][0])return keys[0][1]; for(let i=0;i<keys.length-1;i++){const [a,za]=keys[i],[b,zb]=keys[i+1]; if(t<=b) return za+(zb-za)*ease((t-a)/(b-a))} return keys[keys.length-1][1]};
const cv=document.createElement('canvas'); cv.width=W; cv.height=H; const g=cv.getContext('2d'); g.imageSmoothingQuality='high';
function drawScene(i,t,alpha){const s=C.scenes[i]; const lt=t-s.t0; const z=zoom(s.keys,lt); const base=Math.max(W/IW,H/IH)*z;
 const hw=W/base/IW/2, hh=H/base/IH/2; const cx=Math.min(Math.max(s.fx,hw),1-hw), cy=Math.min(Math.max(s.fy,hh),0.94-hh);
 g.globalAlpha=alpha; g.drawImage(imgs[s.img], W/2-cx*IW*base, H/2-cy*IH*base, IW*base, IH*base); g.globalAlpha=1;}
const ov=document.createElement('video'); ov.src=URL.createObjectURL(await (await fetch(ovUrl)).blob()); ov.muted=false; ov.playsInline=true; await new Promise(r=>ov.oncanplaythrough=r); 
const au=new Audio(await get('voice'));
const ac=new AudioContext(); await ac.resume(); const dest=ac.createMediaStreamDestination(); const comp=ac.createDynamicsCompressor(); comp.threshold.value=-10; comp.ratio.value=12; comp.attack.value=0.003; comp.release.value=0.15;
const gv=ac.createGain(); gv.gain.value=1.4; const gm=ac.createGain(); gm.gain.value=0.18;
ac.createMediaElementSource(au).connect(gv).connect(comp); ac.createMediaElementSource(ov).connect(gm).connect(comp); comp.connect(dest);
const stream=cv.captureStream(30); dest.stream.getAudioTracks().forEach(t=>stream.addTrack(t));
const mime=['video/mp4;codecs=avc1.640028,mp4a.40.2','video/mp4','video/webm;codecs=vp9,opus'].find(m=>MediaRecorder.isTypeSupported(m));
const rec=new MediaRecorder(stream,{mimeType:mime,videoBitsPerSecond:8000000,audioBitsPerSecond:160000}); const chunks=[]; rec.ondataavailable=e=>chunks.push(e.data);
const done=new Promise(r=>rec.onstop=r);
function draw(){const t=ov.currentTime; let i=0; C.scenes.forEach((s,k)=>{if(s.t0<=t)i=k}); const lt=t-C.scenes[i].t0;
 g.fillStyle='#000'; g.fillRect(0,0,W,H); if(i>0&&lt<0.5){drawScene(i-1,t,1); drawScene(i,t,ease(lt/0.5))} else drawScene(i,t,1);
 g.drawImage(ov,0,0,W,H); if(!ov.ended&&t<C.T) requestAnimationFrame(draw); else if(rec.state=='recording') rec.stop();}
drawScene(0,0,1); g.drawImage(ov,0,0,W,H);
rec.start(500); await Promise.all([ov.play(), au.play()]); requestAnimationFrame(draw);
await done; const blob=new Blob(chunks,{type:mime.split(';')[0]}); window.__final=blob; return mime+' '+blob.size;};
