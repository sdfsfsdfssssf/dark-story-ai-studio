import os, json, sqlite3, uuid, time, threading, secrets
from datetime import datetime, timezone
from flask import Flask, request, jsonify, render_template_string, redirect, url_for, session
import requests

APP = Flask(__name__)
APP.secret_key = os.getenv("APP_SECRET_KEY", secrets.token_hex(32))
DB = os.getenv("DATABASE_PATH", "cinema.db")
APP_PASSWORD = os.getenv("APP_PASSWORD", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
VIDEO_PROVIDER = os.getenv("VIDEO_PROVIDER", "veo")
VEO_MODEL = os.getenv("VEO_MODEL", "veo-3.1-fast-generate-001")
PUBLIC_BASE_URL = os.getenv("PUBLIC_BASE_URL", "")
LOCK = threading.Lock()

def db():
    conn = sqlite3.connect(DB, timeout=30)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS projects(id TEXT PRIMARY KEY,title TEXT,genre TEXT,format TEXT,created_at TEXT,status TEXT);
        CREATE TABLE IF NOT EXISTS stories(id TEXT PRIMARY KEY,project_id TEXT,title TEXT,logline TEXT,script TEXT,characters TEXT,scenes TEXT,status TEXT,created_at TEXT);
        CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY,kind TEXT,status TEXT,progress INTEGER,message TEXT,payload TEXT,result TEXT,created_at TEXT,updated_at TEXT);
        CREATE TABLE IF NOT EXISTS integrations(name TEXT PRIMARY KEY,status TEXT,detail TEXT,updated_at TEXT);
        CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY AUTOINCREMENT,level TEXT,message TEXT,created_at TEXT);
        """)
        for name in ("Gemini text", "Veo video", "YouTube", "TikTok", "Voice/TTS"):
            c.execute("INSERT OR IGNORE INTO integrations VALUES(?,?,?,?)",(name,"not_configured","Credentials or approval required",now()))

def now(): return datetime.now(timezone.utc).isoformat()

def log(level,msg):
    with db() as c: c.execute("INSERT INTO events(level,message,created_at) VALUES(?,?,?)",(level,str(msg)[:1200],now()))

def auth_ok():
    if not APP_PASSWORD: return False
    token=request.headers.get("X-Admin-Password") or request.args.get("password") or request.form.get("password")
    return secrets.compare_digest(str(token or ""),APP_PASSWORD)

def require_auth():
    return auth_ok() or session.get("authenticated") is True

def gemini(prompt):
    if not GEMINI_API_KEY: raise RuntimeError("Thiếu GEMINI_API_KEY. Hãy thêm key trong Render Environment.")
    url=f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
    r=requests.post(url,json={"contents":[{"parts":[{"text":prompt}]}],"generationConfig":{"temperature":0.85,"responseMimeType":"application/json"}},timeout=120)
    r.raise_for_status()
    data=r.json()
    return data["candidates"][0]["content"]["parts"][0]["text"]

def create_story(genre="Tâm linh, kinh dị, huyền bí",fmt="short"):
    duration={"short":"3–5 phút","long":"15–25 phút","series":"Tập 1 của series"}[fmt]
    prompt=f"""Bạn là biên kịch phim điện ảnh Việt Nam. Tạo một ý tưởng hoàn toàn nguyên bản thuộc {genre}, định dạng {fmt}, thời lượng mục tiêu {duration}. Trả về JSON hợp lệ với keys title, logline, characters (array objects name, visual_identity, voice_identity, personality), scenes (array objects scene_no, duration_seconds, location, visual_prompt, camera, action, dialogue, narration, sound_design), script, continuity_rules, thumbnail_prompt, youtube_title, youtube_description, tiktok_caption. Nhân vật phải có mô tả nhận diện cố định và giọng riêng; hành động phải cụ thể, có chuyển động; mỗi cảnh có đầu vào hình ảnh/video khả thi. Không sao chép tác phẩm có bản quyền. Phân biệt truyền thuyết/hư cấu với sự kiện có thật. Tổng thời lượng cảnh tương ứng tối thiểu 180 giây với short. Ngôn ngữ tiếng Việt."""
    raw=gemini(prompt)
    obj=json.loads(raw)
    sid=str(uuid.uuid4())
    with db() as c:
        c.execute("INSERT INTO stories VALUES(?,?,?,?,?,?,?,?,?)",(sid,None,obj.get("title","Chưa đặt tên"),obj.get("logline",""),obj.get("script",""),json.dumps(obj.get("characters",[]),ensure_ascii=False),json.dumps(obj.get("scenes",[]),ensure_ascii=False),"script_ready",now()))
    return sid,obj

def run_idea_job(payload):
    jid=payload["job_id"]
    try:
        update_job(jid,15,"Đang nghiên cứu và viết kịch bản…")
        sid,obj=create_story(payload.get("genre"),payload.get("format","short"))
        update_job(jid,100,"Đã tạo kịch bản và Character Bible.",{"story_id":sid,"title":obj.get("title"),"scene_count":len(obj.get("scenes",[]))},"completed")
        log("INFO",f"Story created: {obj.get('title')}")
    except Exception as e:
        update_job(jid,100,f"Lỗi: {e}",None,"failed"); log("ERROR",e)

def update_job(jid,pct,msg,result=None,status="running"):
    with db() as c:
        c.execute("UPDATE jobs SET progress=?,message=?,result=COALESCE(?,result),status=?,updated_at=? WHERE id=?",(pct,msg,json.dumps(result,ensure_ascii=False) if result else None,status,now(),jid))

def new_job(kind,payload):
    jid=str(uuid.uuid4())
    with db() as c:
        c.execute("INSERT INTO jobs VALUES(?,?,?,?,?,?,?,?,?)",(jid,kind,"queued",0,"Đang chờ",json.dumps(payload,ensure_ascii=False),None,now(),now()))
    return jid

HTML = r"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>BQI.P11 CINEMA AI</title><style>
:root{color-scheme:dark;--bg:#090a10;--panel:#121520;--line:#252a3a;--muted:#9299ad;--purple:#9b83ff;--cyan:#63d9dc}*{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at 15% 0%,#211832 0,transparent 38%),var(--bg);color:#f4f4fa;font:15px Inter,system-ui,sans-serif}header{padding:24px 4vw;border-bottom:1px solid var(--line);display:flex;justify-content:space-between;align-items:center;gap:16px}h1{font-size:clamp(22px,3vw,34px);margin:0;letter-spacing:.04em}small,.muted{color:var(--muted)}main{max-width:1400px;margin:auto;padding:26px 4vw 60px}.hero{padding:28px;border:1px solid #403552;border-radius:22px;background:linear-gradient(115deg,#20172f,#111522 70%);margin-bottom:22px}.hero p{max-width:760px;color:#c2c4d3;line-height:1.6}.grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}.card{background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:18px;min-width:0}.metric{font-size:30px;font-weight:750;margin:8px 0}.section{margin:28px 0 12px;font-size:18px}button,input,select{font:inherit}button{background:var(--purple);color:#100d1a;border:0;border-radius:10px;padding:12px 17px;font-weight:700;cursor:pointer}button.secondary{background:#242a3a;color:#eee;border:1px solid #394056}button:disabled{opacity:.5;cursor:not-allowed}input,select{background:#0d111b;color:#eee;border:1px solid #343a4d;border-radius:9px;padding:11px;width:100%}.row{display:flex;gap:10px;align-items:center;flex-wrap:wrap}.formgrid{display:grid;grid-template-columns:2fr 1fr 1fr;gap:12px}.status{display:inline-block;padding:5px 9px;border-radius:99px;background:#252a3a;color:#cbd0e2;font-size:12px}.ok{color:#78dfb0}.warn{color:#f3c47a}.list{display:grid;gap:9px}.item{padding:13px;border:1px solid var(--line);border-radius:12px;background:#0d111a}.bar{height:7px;background:#252a3a;border-radius:20px;overflow:hidden;margin-top:8px}.bar span{display:block;height:100%;background:linear-gradient(90deg,var(--purple),var(--cyan))}.two{display:grid;grid-template-columns:1.3fr 1fr;gap:14px}.pill{color:#c7b9ff}.foot{margin-top:28px;color:var(--muted);font-size:12px;line-height:1.6}pre{white-space:pre-wrap;overflow-wrap:anywhere;color:#cdd2e3;font-size:12px}@media(max-width:900px){.grid{grid-template-columns:repeat(2,1fr)}.two{grid-template-columns:1fr}.formgrid{grid-template-columns:1fr}}@media(max-width:520px){header{align-items:flex-start;flex-direction:column}.grid{grid-template-columns:1fr 1fr}.hero{padding:20px}}
</style></head><body><header><div><h1>◈ BQI.P11 CINEMA AI</h1><small>AUTONOMOUS DARK STUDIO · CLOUD COMMAND CENTER</small></div><span class="status">● {{system_status}}</span></header><main>
<section class="hero"><span class="pill">ORIGINAL HORROR · MYSTERY · SUPERNATURAL</span><h2>Biến ý tưởng thành vũ trụ điện ảnh.</h2><p>Trung tâm điều hành sản xuất phim AI: nghiên cứu ý tưởng, viết kịch bản, quản lý Character Bible, chia cảnh, dựng video và chuẩn bị phát hành đa nền tảng.</p><div class="row"><button onclick="document.querySelector('#create').scrollIntoView({behavior:'smooth'})">＋ Tạo dự án phim</button><button class="secondary" onclick="refresh()">Làm mới dữ liệu</button></div></section>
<div class="grid"><div class="card"><small>DỰ ÁN / KỊCH BẢN</small><div class="metric">{{stats.stories}}</div><span class="muted">Ý tưởng đã lưu</span></div><div class="card"><small>TÁC VỤ ĐANG CHẠY</small><div class="metric">{{stats.running}}</div><span class="muted">Queued / processing</span></div><div class="card"><small>HOÀN THÀNH</small><div class="metric">{{stats.completed}}</div><span class="muted">Tác vụ hoàn tất</span></div><div class="card"><small>TÍCH HỢP SẴN SÀNG</small><div class="metric">{{stats.connected}}/5</div><span class="muted">Nhà cung cấp đã cấu hình</span></div></div>
<h3 class="section" id="create">01 · XƯỞNG SẢN XUẤT</h3><div class="card"><div class="formgrid"><div><small>Chủ đề</small><input id="genre" value="Tâm linh, kinh dị, huyền bí, bí ẩn Việt Nam"></div><div><small>Định dạng</small><select id="format"><option value="short">Phim ngắn 3–5 phút</option><option value="long">Phim dài 15–25 phút</option><option value="series">Phim bộ – tập đầu</option></select></div><div><small>Ngôn ngữ</small><select><option>Tiếng Việt</option><option>English</option><option>日本語</option></select></div></div><div class="row" style="margin-top:14px"><button onclick="createStory()">AI nghiên cứu & viết kịch bản</button><span id="createMsg" class="muted">Yêu cầu Gemini API key để chạy AI thật.</span></div></div>
<div class="two"><div><h3 class="section">02 · KỊCH BẢN & VŨ TRỤ NHÂN VẬT</h3><div id="stories" class="list">{{stories|safe}}</div></div><div><h3 class="section">03 · TÁC VỤ & TIẾN ĐỘ</h3><div id="jobs" class="list">{{jobs|safe}}</div></div></div>
<h3 class="section">04 · KẾT NỐI DỊCH VỤ</h3><div class="grid">{{integrations|safe}}</div>
<h3 class="section">05 · NHẬT KÝ HỆ THỐNG</h3><div class="card"><pre>{{events}}</pre></div>
<div class="foot">BQI.P11 CINEMA AI · Các tính năng tạo video, giọng nói và xuất bản chỉ hoạt động khi nhà cung cấp/API đã được cấp quyền và cấu hình. Trạng thái hiển thị dựa trên cấu hình thực tế, không phải dữ liệu giả. Không tự phát sinh chi phí; mọi dịch vụ trả phí phải được chủ tài khoản cho phép.</div>
</main><script>
async function createStory(){const b=document.querySelector('#create button');const m=document.querySelector('#createMsg');b.disabled=true;m.textContent='Đang tạo tác vụ…';try{const r=await fetch('/api/stories',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({genre:document.querySelector('#genre').value,format:document.querySelector('#format').value})});const d=await r.json();if(!r.ok)throw Error(d.error||'Request failed');m.textContent='Đã đưa vào hàng đợi: '+d.job_id.slice(0,8);poll();}catch(e){m.textContent=e.message;}finally{b.disabled=false;}}
async function poll(){await refresh();setTimeout(poll,8000)}
async function refresh(){try{const r=await fetch('/api/dashboard');if(!r.ok)return;const d=await r.json();document.querySelector('#stories').innerHTML=d.stories;document.querySelector('#jobs').innerHTML=d.jobs;}catch(e){}}
setTimeout(poll,8000);
</script></body></html>"""

def render_cards():
    with db() as c:
        stories=c.execute("SELECT * FROM stories ORDER BY created_at DESC LIMIT 12").fetchall()
        jobs=c.execute("SELECT * FROM jobs ORDER BY created_at DESC LIMIT 12").fetchall()
        ints=c.execute("SELECT * FROM integrations").fetchall()
        events=c.execute("SELECT level,message,created_at FROM events ORDER BY id DESC LIMIT 12").fetchall()
        stats={"stories":c.execute("SELECT COUNT(*) FROM stories").fetchone()[0],"running":c.execute("SELECT COUNT(*) FROM jobs WHERE status IN ('queued','running')").fetchone()[0],"completed":c.execute("SELECT COUNT(*) FROM jobs WHERE status='completed'").fetchone()[0],"connected":sum(1 for x in ints if x["status"]=="connected")}
    sh="".join(f'<div class="item"><b>{s["title"]}</b><p class="muted">{s["logline"][:180]}</p><span class="status">{s["status"]}</span> <a style="color:#b9a9ff" href="/stories/{s["id"]}">Mở hồ sơ →</a></div>' for s in stories) or '<div class="item muted">Chưa có kịch bản. Cấu hình Gemini API key để bắt đầu.</div>'
    jh="".join(f'<div class="item"><b>{j["kind"]}</b> <span class="status">{j["status"]}</span><p class="muted">{j["message"]}</p><div class="bar"><span style="width:{j["progress"]}%"></span></div></div>' for j in jobs) or '<div class="item muted">Chưa có tác vụ.</div>'
    ih="".join(f'<div class="card"><b>{i["name"]}</b><p class="muted">{i["detail"]}</p><span class="status">{i["status"]}</span></div>' for i in ints)
    ev="\n".join(f'[{e["level"]}] {e["created_at"]} · {e["message"]}' for e in events) or "Chưa có nhật ký."
    return stats,sh,jh,ih,ev

@APP.get("/")
def home():
    stats,stories,jobs,integrations,events=render_cards()
    return render_template_string(HTML,stats=stats,stories=stories,jobs=jobs,integrations=integrations,events=events,system_status="READY" if GEMINI_API_KEY else "SETUP REQUIRED")

@APP.get("/api/dashboard")
def dashboard():
    _,s,j,_,_=render_cards()
    return jsonify(stories=s,jobs=j)

@APP.post("/api/stories")
def api_stories():
    if not require_auth(): return jsonify(error="Cần đăng nhập quản trị. Cấu hình APP_PASSWORD trên Render và đăng nhập trước."),401
    data=request.get_json(force=True)
    if not GEMINI_API_KEY: return jsonify(error="Chưa cấu hình GEMINI_API_KEY. Không thể gọi mô hình tạo kịch bản."),503
    fmt=data.get("format","short")
    if fmt not in ("short","long","series"): return jsonify(error="Định dạng không hợp lệ"),400
    payload={"genre":data.get("genre","Horror mystery"),"format":fmt}
    jid=new_job("story_generation",payload)
    threading.Thread(target=run_idea_job,args=({"job_id":jid,**payload},),daemon=True).start()
    return jsonify(job_id=jid,status="queued"),202

@APP.get("/stories/<sid>")
def story_detail(sid):
    with db() as c: s=c.execute("SELECT * FROM stories WHERE id=?",(sid,)).fetchone()
    if not s:return "Not found",404
    chars=json.loads(s["characters"] or "[]"); scenes=json.loads(s["scenes"] or "[]")
    return f"""<!doctype html><html lang=vi><meta charset=utf-8><meta name=viewport content='width=device-width'><title>{s['title']}</title><body style='background:#0a0b12;color:#eee;font:16px system-ui;max-width:950px;margin:40px auto;padding:20px'><a href='/' style='color:#b9a9ff'>← Command Center</a><h1>{s['title']}</h1><p>{s['logline']}</p><h2>Character Bible</h2><pre style='white-space:pre-wrap'>{json.dumps(chars,ensure_ascii=False,indent=2)}</pre><h2>Phân cảnh</h2><pre style='white-space:pre-wrap'>{json.dumps(scenes,ensure_ascii=False,indent=2)}</pre><h2>Kịch bản</h2><pre style='white-space:pre-wrap'>{s['script']}</pre></body></html>"""

@APP.get("/health")
def health(): return jsonify(status="ok",app="BQI.P11 CINEMA AI",gemini_configured=bool(GEMINI_API_KEY),timestamp=now())

@APP.get("/login")
def login_page():
    return """<form method=post style='max-width:360px;margin:15vh auto;font:16px system-ui'><h2>BQI.P11 Admin</h2><input name=password type=password placeholder='Admin password' style='padding:12px;width:100%'><button style='padding:12px;margin-top:10px'>Đăng nhập</button></form>"""

@APP.post("/login")
def login():
    if APP_PASSWORD and secrets.compare_digest(request.form.get("password",""),APP_PASSWORD):
        session["authenticated"]=True
        return redirect("/")
    return "Sai mật khẩu hoặc APP_PASSWORD chưa được cấu hình",401

@APP.get("/logout")
def logout():
    session.clear()
    return redirect("/")

init_db()
if __name__=="__main__":
    APP.run(host="0.0.0.0",port=int(os.getenv("PORT","10000")))
