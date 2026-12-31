#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MawjaCloud trial: build watch page with measured sizes + QR, deploy to Vercel, verify live."""
import hashlib, json, os, sys, time, urllib.request, urllib.error
import segno


ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "site")
PROJECT = "mawja-cloud-demo"
URL = f"https://{PROJECT}.vercel.app/"

def size(rel): return os.path.getsize(os.path.join(ROOT, rel))
def mb(n): return f"{n/1_000_000:.2f}"
def kb(n): return f"{n/1000:.0f}"

orig = size("media/original-720.mp4")
v360 = size("media/light-360.mp4")
v144 = size("media/light-144.mp4")
aud  = size("media/audio-only.mp3")
def save(n): return f"{(1-n/orig)*100:.1f}"

# QR for the public page
segno.make(URL, error="m").save(os.path.join(ROOT, "qr.svg"), scale=10, border=2,
                                dark="#0b1426", light="#ffffff")

html = f"""<!DOCTYPE html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>موجة كلاود — تجربة حية</title>
<style>
*{{box-sizing:border-box}} body{{margin:0;font-family:system-ui,'Segoe UI',Tahoma,sans-serif;background:#0b1426;color:#fff}}
.wrap{{max-width:760px;margin:0 auto;padding:20px 16px 70px}}
h1{{font-size:34px;margin:10px 0 4px}} .sub{{color:#9fd8ea;font-size:17px;line-height:1.7}}
.card{{background:#12203c;border:1px solid #1f3a66;border-radius:16px;padding:16px;margin:16px 0}}
video{{width:100%;max-height:72vh;object-fit:contain;border-radius:12px;background:#000}} audio{{width:100%}}
.btns{{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0}}
button{{flex:1 1 40%;padding:13px 8px;border-radius:12px;border:2px solid #00b4d8;background:transparent;color:#fff;font-size:16px;cursor:pointer}}
button.on{{background:#00b4d8;color:#04222e;font-weight:700}}
.counter{{text-align:center;font-size:20px;line-height:1.8}} .counter b{{color:#ffd166;font-size:30px}}
table{{width:100%;border-collapse:collapse;font-size:16px}} td,th{{padding:9px 6px;border-bottom:1px solid #1f3a66;text-align:right}}
.thumbs{{display:flex;gap:8px}} .thumbs img{{width:24%;border-radius:10px;cursor:pointer}}
.qr{{text-align:center}} .qr img{{width:200px;border-radius:12px;background:#fff;padding:8px}}
a{{color:#7fe3ff;word-break:break-all}} .wm{{position:fixed;bottom:10px;right:14px;color:#cfe9f5;font-size:13px;opacity:.85}}
.wm span{{color:#00d9c0;font-weight:700}} .step{{line-height:1.9;font-size:16px}}
</style></head><body><div class="wrap">
<h1>🌊 موجة كلاود</h1>
<p class="sub">تجربة حية: فيديو واحد ثقيل رُفع مرة واحدة، فحوّلته السحابة تلقائياً إلى نسخ خفيفة وصوت فقط، ليعمل فوراً حتى مع أضعف إنترنت.</p>

<div class="card">
<video id="player" controls playsinline poster="media/thumb-12.jpg" src="media/light-360.mp4"></video>
<audio id="audio" controls style="display:none" src="media/audio-only.mp3"></audio>
<div class="btns">
<button data-src="media/original-720.mp4" data-size="{orig}" data-name="الأصلية كاملة">الأصلية كاملة<br>{mb(orig)} ميجا</button>
<button class="on" data-src="media/light-360.mp4" data-size="{v360}" data-name="خفيفة 360">خفيفة 360<br>{kb(v360)} كيلوبايت</button>
<button data-src="media/light-144.mp4" data-size="{v144}" data-name="أخف 144">أخف 144<br>{kb(v144)} كيلوبايت</button>
<button data-audio="1" data-size="{aud}" data-name="صوت فقط">🎧 صوت فقط<br>{kb(aud)} كيلوبايت</button>
</div>
<div class="counter" id="counter"></div>
</div>

<div class="card"><h2>الأحجام المقاسة فعلياً</h2>
<table><tr><th>النسخة</th><th>الحجم</th><th>توفير البيانات</th></tr>
<tr><td>الأصلية كاملة</td><td>{mb(orig)} ميجا</td><td>—</td></tr>
<tr><td>خفيفة 360</td><td>{kb(v360)} كيلوبايت</td><td>{save(v360)}٪</td></tr>
<tr><td>أخف 144</td><td>{kb(v144)} كيلوبايت</td><td>{save(v144)}٪</td></tr>
<tr><td>صوت فقط</td><td>{kb(aud)} كيلوبايت</td><td>{save(aud)}٪</td></tr></table>
<p class="step">يعني: محاضرة أصلية بحجم 100 ميجا تصبح نحو {100*v360/orig:.0f} ميجا بجودة خفيفة، ونحو {100*aud/orig:.0f} ميجا صوتاً فقط، بنفس النسب المقاسة هنا.</p></div>

<div class="card"><h2>لقطات من الفيديو</h2>
<div class="thumbs">
<img src="media/thumb-2.jpg" data-t="2"><img src="media/thumb-12.jpg" data-t="12">
<img src="media/thumb-24.jpg" data-t="24"><img src="media/thumb-36.jpg" data-t="36">
</div><p class="step">اضغط أي لقطة للقفز إلى لحظتها في الفيديو.</p></div>

<div class="card qr"><h2>شاركها برمز QR</h2>
<img src="qr.svg" alt="QR"><p>امسح الرمز بكاميرا هاتفك فيفتح هذه الصفحة مباشرة، دون تثبيت تطبيق.</p>
<p><a href="{URL}">{URL}</a></p></div>

<div class="card"><h2>كيف تعمل؟</h2>
<p class="step">1. يُرفع الفيديو الثقيل مرة واحدة.<br>
2. تحوّله السحابة بالتوازي: جودات خفيفة + صوت فقط + لقطات.<br>
3. يمسح الطالب رمز QR فيشاهد فوراً بالنسخة المناسبة لإنترنته، دون تنزيل الملف كاملاً.</p></div>
</div>
<div class="wm">Waleed shamhan IT <span>&lt;/&gt;</span></div>
<script>
const ORIG={orig}, player=document.getElementById('player'), audio=document.getElementById('audio'),
counter=document.getElementById('counter'), btns=[...document.querySelectorAll('.btns button')];
function show(name,size){{
  const pct=((1-size/ORIG)*100).toFixed(1);
  counter.innerHTML = size>=ORIG
    ? 'هذه النسخة الأصلية: <b>'+(size/1e6).toFixed(2)+' ميجا</b><br>جرّب النسخ الخفيفة وشاهد الفرق'
    : 'نسخة «'+name+'» وفّرت عليك <b>'+pct+'٪</b> من بياناتك';
}}
btns.forEach(b=>b.onclick=()=>{{
  btns.forEach(x=>x.classList.remove('on')); b.classList.add('on');
  if(b.dataset.audio){{player.pause();player.style.display='none';audio.style.display='block';audio.play();}}
  else{{audio.pause();audio.style.display='none';player.style.display='block';
       const t=player.currentTime; player.src=b.dataset.src; player.currentTime=t; player.play();}}
  show(b.dataset.name,+b.dataset.size);
}});
document.querySelectorAll('.thumbs img').forEach(i=>i.onclick=()=>{{
  audio.pause();audio.style.display='none';player.style.display='block';
  player.currentTime=+i.dataset.t; player.play(); player.scrollIntoView({{behavior:'smooth'}});
}});
show('خفيفة 360',{v360});
</script></body></html>"""

with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
    f.write(html)
print(f"MEASURED orig={orig} v360={v360} ({save(v360)}%) v144={v144} ({save(v144)}%) audio={aud} ({save(aud)}%)")

# ---- deploy ----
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
    api("POST", "/v2/files", body=it["data"],
        headers={"x-vercel-digest": it["sha"], "Content-Length": str(it["size"])})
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

# ---- verify live ----
for path in ["/", "/media/light-360.mp4", "/media/light-144.mp4", "/media/audio-only.mp3", "/qr.svg", "/media/thumb-24.jpg"]:
    req = urllib.request.Request(URL.rstrip("/") + path, method="HEAD")
    with urllib.request.urlopen(req, timeout=30) as r:
        print("LIVE", path, r.status, r.headers.get("Content-Type"), r.headers.get("Content-Length"))
with urllib.request.urlopen(URL, timeout=30) as r:
    body = r.read().decode("utf-8", "replace")
    assert "موجة كلاود" in body and "وفّرت" in body
    print("LIVE index content OK, bytes", len(body.encode()))
print("DONE", URL)
