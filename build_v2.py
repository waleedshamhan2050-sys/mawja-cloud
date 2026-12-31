#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MawjaCloud v2: multi-source intake UI + measured demo, deploy to Vercel, verify live."""
import hashlib, json, os, sys, time, urllib.request, urllib.error
import segno

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "site")
PROJECT = "mawja-cloud-demo"
URL = f"https://{PROJECT}.vercel.app/"
def size(rel): return os.path.getsize(os.path.join(ROOT, rel))
def mb(n): return f"{n/1_000_000:.2f}"
def kb(n): return f"{n/1000:.0f}"
orig, v360, v144, aud = size("media/original-720.mp4"), size("media/light-360.mp4"), size("media/light-144.mp4"), size("media/audio-only.mp3")
def save(n): return f"{(1-n/orig)*100:.1f}"
segno.make(URL, error="m").save(os.path.join(ROOT, "qr.svg"), scale=10, border=2, dark="#0b1426", light="#ffffff")

html = r"""<!DOCTYPE html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>موجة كلاود — كل المصادر</title>
<style>
*{box-sizing:border-box} body{margin:0;font-family:system-ui,'Segoe UI',Tahoma,sans-serif;background:#0b1426;color:#fff}
.wrap{max-width:820px;margin:0 auto;padding:20px 16px 70px}
h1{font-size:34px;margin:10px 0 4px} h2{margin:4px 0 10px} .sub{color:#9fd8ea;font-size:17px;line-height:1.7}
.card{background:#12203c;border:1px solid #1f3a66;border-radius:16px;padding:16px;margin:16px 0}
video{width:100%;max-height:72vh;object-fit:contain;border-radius:12px;background:#000} audio{width:100%}
iframe{width:100%;height:480px;border:0;border-radius:12px;background:#000}
.btns{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0}
button{flex:1 1 40%;padding:13px 8px;border-radius:12px;border:2px solid #00b4d8;background:transparent;color:#fff;font-size:16px;cursor:pointer;font-family:inherit}
button.on{background:#00b4d8;color:#04222e;font-weight:700}
button:disabled{opacity:.45;cursor:wait}
.counter{text-align:center;font-size:20px;line-height:1.8} .counter b{color:#ffd166;font-size:30px}
table{width:100%;border-collapse:collapse;font-size:15px} td,th{padding:9px 6px;border-bottom:1px solid #1f3a66;text-align:right;vertical-align:top}
.thumbs{display:flex;gap:8px;flex-wrap:wrap} .thumbs img{width:23%;border-radius:10px;cursor:pointer}
.qr{text-align:center} .qr img{width:200px;border-radius:12px;background:#fff;padding:8px}
a{color:#7fe3ff;word-break:break-all} .wm{position:fixed;bottom:10px;right:14px;color:#cfe9f5;font-size:13px;opacity:.85;z-index:9}
.wm span{color:#00d9c0;font-weight:700} .step{line-height:1.9;font-size:16px}
.sources{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}
.src{border:2px solid #1f3a66;border-radius:14px;padding:12px;cursor:pointer;background:#0e1a33;text-align:center}
.src.on{border-color:#00b4d8;background:#12314d}
.src .ic{font-size:26px} .src .nm{font-weight:700;margin:4px 0} .src .st{font-size:12.5px;color:#9fd8ea;line-height:1.5}
input[type=url]{width:100%;padding:14px;border-radius:12px;border:2px solid #1f3a66;background:#0e1a33;color:#fff;font-size:16px;direction:ltr;text-align:left}
.drop{border:2px dashed #00b4d8;border-radius:14px;padding:26px;text-align:center;cursor:pointer;line-height:1.9}
.drop.over{background:#12314d}
.badge{display:inline-block;padding:3px 12px;border-radius:99px;background:#00b4d8;color:#04222e;font-weight:700;font-size:14px}
.warn{color:#ffd166} .ok{color:#7dffb2} .muted{color:#9fd8ea}
progress{width:100%;height:18px}
.result{background:#0e1a33;border:1px solid #1f3a66;border-radius:12px;padding:12px;margin-top:10px;line-height:1.9}
</style></head><body><div class="wrap">
<h1>🌊 موجة كلاود</h1>
<p class="sub">منصة واحدة تستقبل الفيديو من كل المصادر: رفع ملف، أو رابط يوتيوب، تيك توك، انستقرام، فيسبوك، X، تيليجرام، درايف، أو رابط مباشر — وتحوّله نسخاً خفيفة وصوتاً فقط ليعمل حتى مع أضعف إنترنت.</p>

<div class="card"><h2>١) اختر مصدر الفيديو</h2>
<div class="sources" id="sources"></div>
<p class="step muted">أو الصق أي رابط في الأسفل وستتعرف المنصة على منصته تلقائياً.</p>
<input type="url" id="link" placeholder="https://... الصق رابط الفيديو هنا">
<div class="btns"><button id="go" class="on">تشغيل من الرابط</button></div>
<div id="detect" class="step"></div>
<div id="stage"></div>
</div>

<div class="card"><h2>٢) أو ارفع ملفاً من جهازك</h2>
<div class="drop" id="drop">📁 اضغط هنا لاختيار فيديو، أو اسحبه وأفلته<br><span class="muted">يبقى الملف في متصفحك في هذه التجربة، لا يُرفع إلى خادم</span></div>
<input type="file" id="file" accept="video/*" hidden>
<div id="fileInfo" class="step"></div>
<div id="fileStage"></div>
<div class="btns">
<button id="makeLight" disabled>اصنع نسخة خفيفة 360 في متصفحي</button>
<button id="makeAudio" disabled>استخرج صوتاً فقط في متصفحي</button>
</div>
<progress id="prog" value="0" max="100" hidden></progress>
<div id="makeOut"></div>
<p class="step muted">الصناعة داخل المتصفح تعمل في كروم وإيدج وتستغرق مدة الفيديو نفسها. النسخة الكاملة على الخادم تصنعها بالتوازي في ثوانٍ.</p>
</div>

<div class="card"><h2>٣) تجربة مقاسة: ريلز حقيقي حُوّل فعلياً</h2>
<video id="player" controls playsinline poster="media/thumb-12.jpg" src="media/light-360.mp4"></video>
<audio id="audio" controls style="display:none" src="media/audio-only.mp3"></audio>
<div class="btns">
<button data-src="media/original-720.mp4" data-size="__ORIG__" data-name="الأصلية كاملة">الأصلية كاملة<br>__ORIGMB__ ميجا</button>
<button class="on" data-src="media/light-360.mp4" data-size="__V360__" data-name="خفيفة 360">خفيفة 360<br>__V360KB__ كيلوبايت</button>
<button data-src="media/light-144.mp4" data-size="__V144__" data-name="أخف 144">أخف 144<br>__V144KB__ كيلوبايت</button>
<button data-audio="1" data-size="__AUD__" data-name="صوت فقط">🎧 صوت فقط<br>__AUDKB__ كيلوبايت</button>
</div>
<div class="counter" id="counter"></div>
<table><tr><th>النسخة</th><th>الحجم</th><th>توفير البيانات</th></tr>
<tr><td>الأصلية كاملة</td><td>__ORIGMB__ ميجا</td><td>—</td></tr>
<tr><td>خفيفة 360</td><td>__V360KB__ كيلوبايت</td><td>__S360__٪</td></tr>
<tr><td>أخف 144</td><td>__V144KB__ كيلوبايت</td><td>__S144__٪</td></tr>
<tr><td>صوت فقط</td><td>__AUDKB__ كيلوبايت</td><td>__SAUD__٪</td></tr></table>
<div class="thumbs" style="margin-top:12px">
<img src="media/thumb-2.jpg" data-t="2"><img src="media/thumb-12.jpg" data-t="12">
<img src="media/thumb-24.jpg" data-t="24"><img src="media/thumb-36.jpg" data-t="36">
</div><p class="step">اضغط أي لقطة للقفز إلى لحظتها.</p></div>

<div class="card"><h2>ما الذي يعمل الآن فعلاً؟ بصدق</h2>
<table><tr><th>المصدر</th><th>يعمل الآن في هذه الصفحة</th><th>يحتاج خادماً</th></tr>
<tr><td>رفع ملف</td><td class="ok">تشغيل + لقطات + صناعة نسخة خفيفة وصوت داخل المتصفح</td><td>تحويل متوازٍ سريع وروابط مشاركة</td></tr>
<tr><td>رابط مباشر MP4</td><td class="ok">تشغيل فوري داخل المنصة</td><td>تنزيله وتحويله إن منع الموقع الوصول</td></tr>
<tr><td>يوتيوب / تيك توك / انستقرام / فيسبوك / X / تيليجرام / درايف</td><td class="ok">التعرف التلقائي + تشغيل رسمي مضمّن داخل المنصة</td><td class="warn">تنزيل الفيديو من المنصة وتحويله نسخاً خفيفة — المتصفح وحده ممنوع من ذلك، ويحتاج عامل خادم</td></tr>
</table>
<p class="step">الخطوة التالية للنسخة الكاملة: عامل خادم يستقبل الرابط أو الملف، ينزّله، ويحوّله بالتوازي ثلاث جودات وصوتاً ولقطات، ثم يعطي رابطاً ورمز QR للمشاركة.</p></div>

<div class="card qr"><h2>شاركها برمز QR</h2>
<img src="qr.svg" alt="QR"><p>امسح الرمز بكاميرا هاتفك فيفتح هذه الصفحة مباشرة، دون تثبيت تطبيق.</p>
<p><a href="__URL__">__URL__</a></p></div>
</div>
<div class="wm">Waleed shamhan IT <span>&lt;/&gt;</span></div>
<script>
const SOURCES=[
 {id:'file',ic:'📁',nm:'رفع ملف',st:'تشغيل وتحويل في المتصفح'},
 {id:'youtube',ic:'▶️',nm:'يوتيوب',st:'تشغيل مضمّن رسمي'},
 {id:'tiktok',ic:'🎵',nm:'تيك توك',st:'تشغيل مضمّن رسمي'},
 {id:'instagram',ic:'📷',nm:'انستقرام',st:'تشغيل مضمّن رسمي'},
 {id:'facebook',ic:'👍',nm:'فيسبوك',st:'تشغيل مضمّن رسمي'},
 {id:'x',ic:'𝕏',nm:'X',st:'تشغيل مضمّن رسمي'},
 {id:'telegram',ic:'✈️',nm:'تيليجرام',st:'تشغيل مضمّن للقنوات العامة'},
 {id:'drive',ic:'🗂️',nm:'درايف',st:'معاينة رسمية للملف العام'},
 {id:'direct',ic:'🔗',nm:'رابط مباشر',st:'تشغيل فوري MP4/WebM'},
];
const srcBox=document.getElementById('sources');
SOURCES.forEach(s=>{const d=document.createElement('div');d.className='src';d.dataset.id=s.id;
 d.innerHTML='<div class="ic">'+s.ic+'</div><div class="nm">'+s.nm+'</div><div class="st">'+s.st+'</div>';
 d.onclick=()=>{document.querySelectorAll('.src').forEach(x=>x.classList.remove('on'));d.classList.add('on');
   if(s.id==='file'){document.getElementById('drop').scrollIntoView({behavior:'smooth'});}
   else{document.getElementById('link').focus();document.getElementById('detect').innerHTML='الصق رابط <b>'+s.nm+'</b> ثم اضغط تشغيل.';}};
 srcBox.appendChild(d);});

/*__DETECT_START__*/
function detect(raw){
  let u; try{u=new URL(raw.trim());}catch(e){return null;}
  const h=u.hostname.replace(/^www\.|^m\./,'').toLowerCase(), p=u.pathname;
  let m;
  if(h==='youtu.be'&&(m=p.match(/^\/([\w-]{6,})/)))return{platform:'youtube',name:'يوتيوب',id:m[1]};
  if((h==='youtube.com'||h==='youtube-nocookie.com')){
    if(u.searchParams.get('v'))return{platform:'youtube',name:'يوتيوب',id:u.searchParams.get('v')};
    if(m=p.match(/^\/(shorts|embed|live)\/([\w-]{6,})/))return{platform:'youtube',name:'يوتيوب',id:m[2]};}
  if(h.endsWith('tiktok.com')&&(m=p.match(/\/video\/(\d+)/)))return{platform:'tiktok',name:'تيك توك',id:m[1]};
  if(h.endsWith('instagram.com')&&(m=p.match(/^\/(p|reel|reels|tv)\/([\w-]+)/)))return{platform:'instagram',name:'انستقرام',id:m[2],kind:m[1]==='reels'?'reel':m[1]};
  if((h==='facebook.com'||h==='fb.watch'))return{platform:'facebook',name:'فيسبوك',id:raw.trim()};
  if((h==='x.com'||h==='twitter.com')&&(m=p.match(/\/status\/(\d+)/)))return{platform:'x',name:'X',id:m[1]};
  if(h==='t.me'&&(m=p.match(/^\/([\w]+)\/(\d+)/)))return{platform:'telegram',name:'تيليجرام',id:m[1]+'/'+m[2]};
  if(h==='drive.google.com'){
    if(m=p.match(/\/file\/d\/([\w-]+)/))return{platform:'drive',name:'درايف',id:m[1]};
    if(u.searchParams.get('id'))return{platform:'drive',name:'درايف',id:u.searchParams.get('id')};}
  if(/\.(mp4|webm|mov|m4v)(\?|#|$)/i.test(raw))return{platform:'direct',name:'رابط مباشر',id:raw.trim()};
  return{platform:'unknown',name:'غير معروف',id:raw.trim()};
}
function embedHTML(d){
  const e=encodeURIComponent;
  switch(d.platform){
    case 'youtube':return '<iframe src="https://www.youtube-nocookie.com/embed/'+e(d.id)+'" allowfullscreen allow="autoplay;encrypted-media;picture-in-picture"></iframe>';
    case 'tiktok':return '<iframe src="https://www.tiktok.com/embed/v2/'+e(d.id)+'" allowfullscreen></iframe>';
    case 'instagram':return '<iframe src="https://www.instagram.com/'+d.kind+'/'+e(d.id)+'/embed" allowfullscreen></iframe>';
    case 'facebook':return '<iframe src="https://www.facebook.com/plugins/video.php?href='+e(d.id)+'&show_text=false" allowfullscreen></iframe>';
    case 'x':return '<iframe src="https://platform.twitter.com/embed/Tweet.html?id='+e(d.id)+'" allowfullscreen></iframe>';
    case 'telegram':return '<iframe src="https://t.me/'+d.id+'?embed=1" allowfullscreen></iframe>';
    case 'drive':return '<iframe src="https://drive.google.com/file/d/'+e(d.id)+'/preview" allowfullscreen></iframe>';
    case 'direct':return '<video controls playsinline src="'+d.id.replace(/"/g,'&quot;')+'"></video>';
    default:return '';
  }
}
/*__DETECT_END__*/

const link=document.getElementById('link'),det=document.getElementById('detect'),stage=document.getElementById('stage');
function runLink(){
  const d=detect(link.value);
  if(!d){det.innerHTML='<span class="warn">الرابط غير صالح، تأكد من نسخه كاملاً.</span>';stage.innerHTML='';return;}
  document.querySelectorAll('.src').forEach(x=>x.classList.toggle('on',x.dataset.id===d.platform));
  if(d.platform==='unknown'){det.innerHTML='<span class="warn">لم أتعرف على هذه المنصة بعد. جرّب رابط يوتيوب أو تيك توك أو انستقرام أو فيسبوك أو X أو تيليجرام أو درايف أو رابط MP4 مباشراً.</span>';stage.innerHTML='';return;}
  det.innerHTML='تعرفت عليه: <span class="badge">'+d.name+'</span> <span class="muted">التشغيل الرسمي المضمّن يعمل الآن داخل المنصة. تحويله نسخاً خفيفة يحتاج عامل الخادم.</span>';
  stage.innerHTML=embedHTML(d);
}
document.getElementById('go').onclick=runLink;
link.addEventListener('input',()=>{const d=detect(link.value);
  if(d&&d.platform!=='unknown')det.innerHTML='يبدو أنه رابط <span class="badge">'+d.name+'</span> — اضغط تشغيل.';});

/* ---- file intake + in-browser light version ---- */
const drop=document.getElementById('drop'),fileIn=document.getElementById('file'),
fileInfo=document.getElementById('fileInfo'),fileStage=document.getElementById('fileStage'),
makeLight=document.getElementById('makeLight'),makeAudio=document.getElementById('makeAudio'),
prog=document.getElementById('prog'),makeOut=document.getElementById('makeOut');
let curFile=null,curURL=null,curVideo=null;
function fmt(n){return n>=1e6?(n/1e6).toFixed(2)+' ميجا':Math.max(1,Math.round(n/1000))+' كيلوبايت';}
function loadFile(f){
  if(!f)return; curFile=f; if(curURL)URL.revokeObjectURL(curURL); curURL=URL.createObjectURL(f);
  fileStage.innerHTML='<video id="fv" controls playsinline src="'+curURL+'"></video><div class="thumbs" id="fthumbs" style="margin-top:10px"></div>';
  curVideo=document.getElementById('fv');
  fileInfo.innerHTML='الملف: <b>'+f.name+'</b> — الحجم: <b>'+fmt(f.size)+'</b>';
  curVideo.onloadedmetadata=async()=>{
    fileInfo.innerHTML+=' — المدة: '+Math.round(curVideo.duration)+' ثانية — الأبعاد: '+curVideo.videoWidth+'×'+curVideo.videoHeight;
    makeLight.disabled=false; makeAudio.disabled=false;
    const box=document.getElementById('fthumbs');
    for(const frac of [0.1,0.35,0.6,0.85]){
      await seek(curVideo,curVideo.duration*frac);
      const c=document.createElement('canvas');const w=320;c.width=w;c.height=Math.round(w*curVideo.videoHeight/curVideo.videoWidth)||180;
      c.getContext('2d').drawImage(curVideo,0,0,c.width,c.height);
      const img=document.createElement('img');img.src=c.toDataURL('image/jpeg',0.75);img.style.width='23%';
      const t=curVideo.duration*frac;img.onclick=()=>{curVideo.currentTime=t;curVideo.play();};
      box.appendChild(img);
    }
    curVideo.currentTime=0;
  };
}
function seek(v,t){return new Promise(r=>{const h=()=>{v.removeEventListener('seeked',h);r();};v.addEventListener('seeked',h);v.currentTime=t;});}
drop.onclick=()=>fileIn.click();
fileIn.onchange=()=>loadFile(fileIn.files[0]);
['dragover','dragleave','drop'].forEach(ev=>drop.addEventListener(ev,e=>{e.preventDefault();
  drop.classList.toggle('over',ev==='dragover');
  if(ev==='drop')loadFile(e.dataTransfer.files[0]);}));

async function record(kind){
  if(!curVideo||!curFile)return;
  if(!window.MediaRecorder||!curVideo.captureStream){
    makeOut.innerHTML='<div class="result warn">متصفحك لا يدعم الصناعة داخله. جرّب كروم أو إيدج، أو انتظر نسخة الخادم.</div>';return;}
  makeLight.disabled=true;makeAudio.disabled=true;prog.hidden=false;prog.value=0;makeOut.innerHTML='';
  const v=curVideo; v.pause(); await seek(v,0);
  let stream;
  if(kind==='audio'){
    const src=v.captureStream(); stream=new MediaStream(src.getAudioTracks());
    if(!stream.getAudioTracks().length){makeOut.innerHTML='<div class="result warn">لا يوجد مسار صوتي في هذا الفيديو.</div>';
      makeLight.disabled=false;makeAudio.disabled=false;prog.hidden=true;return;}
  }else{
    const scale=Math.min(1,640/Math.max(1,v.videoWidth));
    const c=document.createElement('canvas');
    c.width=Math.round(v.videoWidth*scale/2)*2;c.height=Math.round(v.videoHeight*scale/2)*2;
    const ctx=c.getContext('2d');const cs=c.captureStream(24);
    const src=v.captureStream();src.getAudioTracks().forEach(t=>cs.addTrack(t));stream=cs;
    (function draw(){if(!v.ended&&!v.paused||v.currentTime<v.duration){ctx.drawImage(v,0,0,c.width,c.height);requestAnimationFrame(draw);}})();
  }
  const mime=['video/webm;codecs=vp9,opus','video/webm;codecs=vp8,opus','video/webm','audio/webm;codecs=opus','audio/webm']
    .find(m=>{try{return MediaRecorder.isTypeSupported(m);}catch(e){return false;}});
  const rec=new MediaRecorder(stream,mime?{mimeType:mime,videoBitsPerSecond:450000,audioBitsPerSecond:48000}:{});
  const chunks=[];rec.ondataavailable=e=>{if(e.data.size)chunks.push(e.data);};
  const tick=setInterval(()=>{prog.value=Math.min(100,v.currentTime/v.duration*100);},300);
  rec.onstop=()=>{
    clearInterval(tick);prog.value=100;
    const blob=new Blob(chunks,{type:mime||'video/webm'});const url=URL.createObjectURL(blob);
    const pct=((1-blob.size/curFile.size)*100).toFixed(1);
    const label=kind==='audio'?'صوت فقط':'نسخة خفيفة 360';
    makeOut.innerHTML='<div class="result">✅ صُنعت <b>'+label+'</b> داخل متصفحك: <b>'+fmt(blob.size)+'</b> بدل '+fmt(curFile.size)+
      ' — توفير <b>'+pct+'٪</b><br>'+(kind==='audio'
        ?'<audio controls src="'+url+'"></audio>'
        :'<video controls playsinline src="'+url+'"></video>')+
      '<br><a href="'+url+'" download="mawja-'+kind+'.webm">تنزيل النسخة</a></div>';
    makeLight.disabled=false;makeAudio.disabled=false;
  };
  v.onended=()=>{if(rec.state!=='inactive')rec.stop();};
  rec.start(500); v.play();
}
makeLight.onclick=()=>record('light');
makeAudio.onclick=()=>record('audio');

/* ---- measured demo player ---- */
const ORIG=__ORIG__,player=document.getElementById('player'),audio=document.getElementById('audio'),
counter=document.getElementById('counter'),btns=[...document.querySelectorAll('[data-size]')];
function show(name,size){const pct=((1-size/ORIG)*100).toFixed(1);
  counter.innerHTML=size>=ORIG?'هذه النسخة الأصلية: <b>'+(size/1e6).toFixed(2)+' ميجا</b><br>جرّب النسخ الخفيفة وشاهد الفرق'
  :'نسخة «'+name+'» وفّرت عليك <b>'+pct+'٪</b> من بياناتك';}
btns.forEach(b=>b.onclick=()=>{btns.forEach(x=>x.classList.remove('on'));b.classList.add('on');
  if(b.dataset.audio){player.pause();player.style.display='none';audio.style.display='block';audio.play();}
  else{audio.pause();audio.style.display='none';player.style.display='block';
    const t=player.currentTime;player.src=b.dataset.src;player.currentTime=t;player.play();}
  show(b.dataset.name,+b.dataset.size);});
document.querySelectorAll('.thumbs img[data-t]').forEach(i=>i.onclick=()=>{
  audio.pause();audio.style.display='none';player.style.display='block';
  player.currentTime=+i.dataset.t;player.play();player.scrollIntoView({behavior:'smooth'});});
show('خفيفة 360',__V360__);
</script></body></html>"""

html = (html.replace("__ORIGMB__", mb(orig)).replace("__V360KB__", kb(v360))
        .replace("__V144KB__", kb(v144)).replace("__AUDKB__", kb(aud))
        .replace("__S360__", save(v360)).replace("__S144__", save(v144)).replace("__SAUD__", save(aud))
        .replace("__ORIG__", str(orig)).replace("__V360__", str(v360))
        .replace("__V144__", str(v144)).replace("__AUD__", str(aud))
        .replace("__URL__", URL))
with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
    f.write(html)
print(f"MEASURED orig={orig} v360={v360} v144={v144} audio={aud} html={len(html.encode())}B")

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a): raise RuntimeError("redirect refused")
def api(method, path, body=None, headers=None, timeout=300):
    data, hdrs = None, {}
    if body is not None:
        if isinstance(body, (bytes, bytearray)):
            data = bytes(body); hdrs["Content-Type"] = "application/octet-stream"
        else:
            data = json.dumps(body).encode(); hdrs["Content-Type"] = "application/json"
    if headers: hdrs.update(headers)
    req = urllib.request.Request("https://api.vercel.com" + path, data=data, method=method, headers=hdrs)
    req.add_header("Authorization", "Bearer " + os.environ["VERCEL_TOKEN"])
    try:
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=timeout) as r:
            raw = r.read(); return r.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{method} {path} -> HTTP {e.code}: {e.read()[:400]!r}")

items = []
for dirpath, _, filenames in os.walk(ROOT):
    for fn in sorted(filenames):
        p = os.path.join(dirpath, fn)
        rel = os.path.relpath(p, ROOT).replace(os.sep, "/")
        data = open(p, "rb").read()
        items.append({"file": rel, "sha": hashlib.sha1(data).hexdigest(), "size": len(data), "data": data})
print(f"files={len(items)} total={sum(i['size'] for i in items)} bytes")
for it in items:
    api("POST", "/v2/files", body=it["data"], headers={"x-vercel-digest": it["sha"], "Content-Length": str(it["size"])})
_, dep = api("POST", "/v13/deployments", body={
    "name": PROJECT, "target": "production", "projectSettings": {"framework": None},
    "files": [{"file": i["file"], "sha": i["sha"], "size": i["size"]} for i in items]})
print("deployment", dep.get("id"), dep.get("readyState"))
for _ in range(60):
    _, d = api("GET", f"/v13/deployments/{dep['id']}")
    if d.get("readyState") in ("READY", "ERROR"):
        dep = d; break
    time.sleep(3)
print("state", dep.get("readyState"), "alias", dep.get("alias"))
assert dep.get("readyState") == "READY", dep
for path in ["/", "/media/light-360.mp4", "/media/audio-only.mp3", "/qr.svg"]:
    req = urllib.request.Request(URL.rstrip("/") + path, method="HEAD")
    with urllib.request.urlopen(req, timeout=30) as r:
        print("LIVE", path, r.status, r.headers.get("Content-Type"), r.headers.get("Content-Length"))
with urllib.request.urlopen(URL, timeout=30) as r:
    body = r.read().decode("utf-8", "replace")
    for marker in ["موجة كلاود", "يوتيوب", "تيك توك", "انستقرام", "فيسبوك", "تيليجرام", "درايف",
                   "رابط مباشر", "رفع ملف", "ما الذي يعمل الآن فعلاً", "وفّرت"]:
        assert marker in body, marker
    print("LIVE index markers OK, bytes", len(body.encode()))
print("DONE", URL)
