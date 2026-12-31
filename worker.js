const MODEL = "@cf/zai-org/glm-4.7-flash";

const AGENTS = [
  ["AI Director","Điều phối","Lập kế hoạch, chia việc, tổng hợp và quyết định bước tiếp theo."],
  ["Story Writer","Biên kịch","Viết truyện kinh dị có mở đầu thu hút, diễn biến và kết thúc."],
  ["Script Editor","Biên tập","Tăng nhịp độ, tạo hook 3 giây đầu, loại bỏ đoạn thừa."],
  ["Mystery Researcher","Nghiên cứu","Phân biệt dữ kiện, lời kể và chi tiết hư cấu; không bịa nguồn."],
  ["Video Director","Đạo diễn","Chuyển kịch bản thành cảnh quay và mô tả hình ảnh."],
  ["Voice & Sound","Âm thanh","Đề xuất giọng kể, nhạc nền và hiệu ứng âm thanh."],
  ["Video Editor","Dựng phim","Lập timeline, phụ đề và nhịp cắt dựng."],
  ["Publisher","Xuất bản","Đề xuất tiêu đề, mô tả, hashtag và thumbnail."],
  ["Channel Analyst","Phân tích","Đề xuất chỉ số theo dõi và cách cải thiện nội dung."]
];

const SYSTEM = `Bạn là một Agent chuyên nghiệp trong DARK STORY AI STUDIO. Trả lời bằng tiếng Việt. Nội dung phải nguyên bản, hấp dẫn, không sao chép. Không bịa sự kiện có thật, nguồn tin, trích dẫn hoặc bằng chứng. Nếu đề tài được giới thiệu là chuyện có thật nhưng chưa có nguồn xác minh, phải ghi rõ là chưa xác minh hoặc chuyển thành truyện hư cấu lấy cảm hứng. Tránh mô tả bạo lực quá đồ họa. Làm đúng vai trò được giao, cụ thể và có thể bàn giao cho Agent kế tiếp.`;

function json(data, status=200) {
  return new Response(JSON.stringify(data), {
    status,
    headers: { "content-type":"application/json; charset=utf-8", "cache-control":"no-store", "access-control-allow-origin":"*" }
  });
}

const PAGE = `<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>DARK STORY AI STUDIO</title>
<style>
:root{color-scheme:dark;--bg:#090b12;--panel:#121725;--line:#252d40;--muted:#9aa5ba;--red:#d94b55;--text:#eef2fb;--green:#55c995}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(circle at 80% 0,#1c2034 0,transparent 35%),var(--bg);color:var(--text);font:15px/1.5 Inter,system-ui,Arial}
header{padding:22px max(20px,calc((100vw - 1200px)/2));border-bottom:1px solid var(--line);display:flex;justify-content:space-between;align-items:center;gap:12px}
.brand{font-weight:900;letter-spacing:1.5px}.brand span{color:var(--red)}.status{color:var(--green);font-size:12px}
main{max-width:1200px;margin:26px auto;padding:0 18px}.hero{display:flex;justify-content:space-between;gap:20px;align-items:end;margin-bottom:22px}.eyebrow{color:var(--red);font-size:11px;font-weight:800;letter-spacing:2px}h1{font-size:clamp(27px,4vw,42px);line-height:1.1;margin:8px 0}p{color:var(--muted);margin:6px 0}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}.card{background:linear-gradient(145deg,#171e2e,#101522);border:1px solid var(--line);border-radius:14px;padding:16px}.agent{min-height:112px}.agent b{display:block;margin-bottom:4px}.agent small{color:var(--red);font-weight:700}.agent p{font-size:13px}
.work{display:grid;grid-template-columns: minmax(0,1.05fr) minmax(0,1.3fr);gap:14px;margin-top:16px}.label{display:block;font-size:13px;color:#c4ccdc;margin:14px 0 6px}
input,select,textarea{width:100%;background:#0a0f1b;border:1px solid #30394e;border-radius:9px;padding:12px;color:var(--text);font:inherit}textarea{min-height:145px;resize:vertical}
button{border:0;border-radius:9px;padding:12px 16px;background:var(--red);color:white;font-weight:800;cursor:pointer}button:disabled{opacity:.5;cursor:wait}.secondary{background:#293248}
.actions{display:flex;gap:8px;flex-wrap:wrap;margin-top:14px}.progress{height:6px;background:#252d40;border-radius:9px;overflow:hidden;margin:12px 0}.bar{height:100%;width:0;background:var(--red);transition:width .3s}
#log{max-height:260px;overflow:auto;font-size:13px;color:#c2cbe0}.logline{padding:8px 0;border-bottom:1px solid #222a3b}.result{white-space:pre-wrap;background:#090e18;border:1px solid var(--line);padding:14px;border-radius:10px;min-height:180px;max-height:650px;overflow:auto;font-size:14px}
footer{max-width:1200px;margin:28px auto;padding:0 18px 30px;color:#78849b;font-size:12px}
@media(max-width:800px){.grid{grid-template-columns:repeat(2,1fr)}.work{grid-template-columns:1fr}.hero{display:block}}
@media(max-width:480px){.grid{grid-template-columns:1fr}header{align-items:flex-start;flex-direction:column}}
</style></head><body>
<header><div class="brand">DARK STORY <span>AI STUDIO</span></div><div class="status" id="health">● Đang kiểm tra AI...</div></header>
<main>
<section class="hero"><div><div class="eyebrow">AUTONOMOUS STORY WORKFLOW · BETA</div><h1>Biến ý tưởng thành<br>một câu chuyện ám ảnh.</h1><p>9 vai trò Agent · AI chạy trên Cloudflare Workers AI</p></div></section>
<div class="grid" id="agents"></div>
<section class="work">
<div class="card"><div class="eyebrow">01 / TẠO NHIỆM VỤ</div><h2>Giao đề bài cho AI</h2>
<label class="label" for="topic">Chủ đề / ý tưởng</label><textarea id="topic" placeholder="Ví dụ: Một căn phòng trọ ở Tokyo luôn có tiếng gõ cửa lúc 2:17 sáng..."></textarea>
<label class="label" for="genre">Thể loại</label><select id="genre"><option>Kinh dị tâm linh</option><option>Bí ẩn / điều tra</option><option>Hồ sơ vụ việc có nguồn xác minh</option><option>Truyện ma đô thị</option><option>Giật gân tâm lý</option></select>
<label class="label" for="format">Định dạng</label><select id="format"><option>Video ngắn 60 giây</option><option>YouTube 5–8 phút</option><option>Series nhiều tập</option></select>
<div class="actions"><button id="run">▶ Chạy 9 AI Agent</button><button class="secondary" id="clear">Xóa kết quả</button></div>
<div class="progress"><div class="bar" id="bar"></div></div><div id="log"><div class="logline">Sẵn sàng nhận nhiệm vụ.</div></div>
</div>
<div class="card"><div class="eyebrow">02 / KẾT QUẢ BÀN GIAO</div><h2>Phòng điều phối Agent</h2><div id="result" class="result">Kết quả từ các Agent sẽ xuất hiện ở đây. Đây là phiên bản AI thật đầu tiên; chưa tự tạo video hoặc đăng mạng xã hội.</div>
<div class="actions"><button class="secondary" id="copy">Sao chép kết quả</button></div></div>
</section>
</main><footer>DARK STORY AI STUDIO · AI beta · Không đưa API key vào trình duyệt. Kết quả AI cần được con người kiểm tra trước khi xuất bản.</footer>
<script>
const agents=${JSON.stringify(AGENTS)};
const grid=document.getElementById('agents');
grid.innerHTML=agents.map((a,i)=>'<div class="card agent"><small>AGENT 0'+(i+1)+'</small><b>'+a[0]+'</b><p>'+a[2]+'</p></div>').join('');
const health=document.getElementById('health'),run=document.getElementById('run'),bar=document.getElementById('bar'),log=document.getElementById('log'),result=document.getElementById('result');
fetch('/api/health').then(r=>r.json()).then(d=>{health.textContent=d.ai?'● AI đã kết nối':'● Chưa cấu hình Workers AI';health.style.color=d.ai?'#55c995':'#e5a84d'}).catch(()=>health.textContent='● Không kết nối được API');
function line(t){const x=document.createElement('div');x.className='logline';x.textContent=t;log.appendChild(x);log.scrollTop=log.scrollHeight}
run.onclick=async()=>{const topic=document.getElementById('topic').value.trim();if(!topic){alert('Hãy nhập chủ đề trước.');return}
run.disabled=true;bar.style.width='3%';log.innerHTML='';result.textContent='Đang khởi chạy...';line('Đang gửi nhiệm vụ tới AI Director.');
try{const res=await fetch('/api/run',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({topic,genre:document.getElementById('genre').value,format:document.getElementById('format').value})});const data=await res.json();if(!res.ok)throw new Error(data.error||'Lỗi không xác định');
data.steps.forEach((s,i)=>{bar.style.width=Math.round((i+1)/data.steps.length*100)+'%';line('✓ '+s.agent+' đã hoàn thành')});
result.textContent=data.output;line('Hoàn tất. Hãy đọc và kiểm tra nội dung trước khi sử dụng.');
}catch(e){result.textContent='Không thể chạy AI: '+e.message;line('✕ '+e.message)}finally{run.disabled=false}};
document.getElementById('clear').onclick=()=>{result.textContent='Kết quả từ các Agent sẽ xuất hiện ở đây.';log.innerHTML='<div class="logline">Đã xóa kết quả hiển thị.</div>';bar.style.width='0%'};
document.getElementById('copy').onclick=async()=>{try{await navigator.clipboard.writeText(result.textContent);line('Đã sao chép kết quả.')}catch(e){line('Trình duyệt không cho phép sao chép tự động.')}};
</script></body></html>`;

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (request.method === "OPTIONS") return new Response(null, {headers:{
      "access-control-allow-origin":"*","access-control-allow-methods":"GET,POST,OPTIONS",
      "access-control-allow-headers":"content-type"
    }});
    if (url.pathname === "/api/health") return json({ok:true, ai:!!env.AI, model:MODEL, product:"DARK STORY AI STUDIO"});
    if (url.pathname === "/api/run" && request.method === "POST") {
      if (!env.AI) return json({error:"Chưa bật Workers AI binding. Vào Settings > Bindings > Add > Workers AI, đặt Variable name là AI."},503);
      let body;
      try { body = await request.json(); } catch { return json({error:"Dữ liệu gửi lên không hợp lệ."},400); }
      const topic = String(body.topic || "").trim().slice(0,3000);
      const genre = String(body.genre || "Kinh dị tâm linh").slice(0,100);
      const format = String(body.format || "Video ngắn 60 giây").slice(0,100);
      if (topic.length < 8) return json({error:"Hãy nhập chủ đề dài ít nhất 8 ký tự."},400);
      const outputs = [];
      const steps = [];
      const brief = `Chủ đề: ${topic}\nThể loại: ${genre}\nĐịnh dạng: ${format}`;
      const tasks = [
        ["AI Director","Tạo brief sản xuất ngắn, mục tiêu câu chuyện, đối tượng khán giả, điểm hấp dẫn và tiêu chí bàn giao.", ""],
        ["Story Writer","Viết bản thảo câu chuyện hoàn chỉnh theo brief. Có hook mạnh, diễn biến logic, cao trào và kết thúc đáng nhớ. Nếu video ngắn, viết lời thoại phù hợp thời lượng.", ""],
        ["Script Editor","Biên tập bản thảo: tăng hook 3 giây đầu, nhịp kể, tò mò và twist; chỉ ra bản đã chỉnh sửa, không chỉ nhận xét.", ""],
        ["Mystery Researcher","Kiểm tra các khẳng định thực tế trong bản thảo. Liệt kê điều nào là hư cấu, điều nào cần nguồn. Tuyệt đối không tạo nguồn hoặc khẳng định chưa kiểm chứng là sự thật.", ""],
        ["Video Director","Chuyển bản thảo thành storyboard theo cảnh: thời lượng, hình ảnh, góc máy, chuyển động và chữ trên màn hình.", ""],
        ["Voice & Sound","Đề xuất cách đọc lời dẫn, sắc thái giọng, nhạc nền và hiệu ứng âm thanh theo từng đoạn.", ""],
        ["Video Editor","Lập timeline dựng video: cảnh, thời gian, phụ đề, chuyển cảnh, âm thanh và nhịp cắt.", ""],
        ["Publisher","Đề xuất 3 tiêu đề, mô tả, hashtag và ý tưởng thumbnail phù hợp YouTube/TikTok. Không dùng tiêu đề gây hiểu lầm.", ""],
        ["Channel Analyst","Đề xuất hook A/B, chỉ số retention cần theo dõi và 3 cải tiến cho lần sản xuất tiếp theo.", ""]
      ];
      let context = brief;
      for (const [agent, task] of tasks) {
        try {
          const response = await env.AI.run(MODEL, {
            messages: [
              {role:"system",content:SYSTEM},
              {role:"user",content:`NHIỆM VỤ CỦA BẠN: ${agent}\n${task}\n\nBRIEF VÀ TÀI LIỆU TỪ CÁC BƯỚC TRƯỚC:\n${context.slice(-10500)}\n\nHãy tạo đầu ra rõ ràng, có tiêu đề và bàn giao cụ thể. Giới hạn khoảng 500 từ.`}
            ],
            max_tokens: 850,
            temperature: 0.7
          });
          const text = response?.response || response?.result?.response || JSON.stringify(response);
          outputs.push({agent, text});
          context += `\n\n--- ${agent} ---\n${text}`;
          steps.push({agent, ok:true});
        } catch (e) {
          outputs.push({agent,text:`Agent gặp lỗi: ${String(e.message || e)}`});
          steps.push({agent,ok:false});
          if (outputs.length === 1) return json({error:`Workers AI lỗi: ${String(e.message || e)}`},502);
        }
      }
      const final = outputs.map(x=>`━━━━━━━━ ${x.agent} ━━━━━━━━\n${x.text}`).join("\n\n");
      return json({ok:true,model:MODEL,steps,output:final,notice:"Nội dung do AI tạo; cần kiểm tra trước khi xuất bản."});
    }
    return new Response(PAGE, {headers:{"content-type":"text/html; charset=utf-8","cache-control":"no-store"}});
  }
};