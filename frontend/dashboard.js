let adminKey = "";
async function checkHealth(){const el=document.getElementById("service-state");el.textContent="Đang kiểm tra API…";try{const response=await fetch("/health",{headers:{Accept:"application/json"}});if(!response.ok)throw new Error("HTTP "+response.status);const data=await response.json();el.textContent="API: "+data.status+" · "+data.service+" · Kết nối thành công";}catch(error){el.textContent="Chưa kết nối được API. Hãy kiểm tra dịch vụ backend.";}}
async function ensureKey(){if(!adminKey){adminKey=window.prompt("Nhập ADMIN_API_KEY đã cấu hình trên máy chủ:")||"";}return adminKey;}
async function loadAssets(){
 const key=await ensureKey();if(!key)return;
 const state=document.getElementById("meta-state"),list=document.getElementById("asset-list"),select=document.getElementById("page-select");
 try{
  const response=await fetch("/api/v1/admin/assets",{headers:{Authorization:"Bearer "+key}});
  const assets=await response.json();if(!response.ok)throw new Error(assets.detail||"Request failed");
  state.textContent="Dashboard đã xác thực. Page chỉ được bật sau khi kiểm tra quyền.";
  list.textContent=assets.length?assets.map(a=>a.asset_type.toUpperCase()+" · "+a.name+" · "+(a.is_enabled?"Đang bật":"Đang tắt")).join("\\n"):"Chưa có tài sản Meta.";
  window.pageAssetsCache=assets;select.replaceChildren(new Option("Chọn Page",""));
  const pages=assets.filter(a=>a.asset_type==="page"),profiles=assets.filter(a=>a.asset_type==="profile");
  for(const asset of pages){select.add(new Option(asset.name+" · "+(asset.is_enabled?"ON":"OFF"),String(asset.id)));}
  document.getElementById("page-count").textContent=pages.filter(x=>x.is_enabled).length+"/8";
  document.getElementById("profile-count").textContent=profiles.length;
  document.getElementById("page-status").textContent=pages.length?"PAGES ĐÃ KẾT NỐI":"PAGES CHƯA KẾT NỐI";
  document.getElementById("profile-status").textContent=profiles.length?"PROFILE ĐÃ KẾT NỐI":"PROFILE CHƯA KẾT NỐI";
  const statusResponse=await fetch("/api/v1/admin/status",{headers:{Authorization:"Bearer "+key}});
  const status=await statusResponse.json();if(statusResponse.ok){
   document.getElementById("ai-status").textContent=status.ai_provider_configured?"AI READY":"AI OFF";
   document.getElementById("ai-provider-status").textContent=status.ai_provider_configured?"PROVIDER ĐÃ CẤU HÌNH":"CHƯA CẤU HÌNH";
   document.getElementById("publishing-status").textContent=status.publishing_enabled?"READY":"LOCKED";
   document.getElementById("publishing-detail").textContent=status.publishing_enabled?"ĐÃ BẬT":"CHƯA BẬT";
   document.getElementById("worker-status").textContent=status.worker_alive?"ONLINE":"OFFLINE";
  }
 }catch(e){adminKey="";state.textContent="Không xác thực được hoặc API chưa sẵn sàng.";list.textContent="";throw e;}
}
document.getElementById("refresh").addEventListener("click",checkHealth);
document.getElementById("connect-meta").addEventListener("click",async()=>{const key=await ensureKey();if(!key)return;const state=document.getElementById("meta-state");state.textContent="Đang khởi tạo OAuth…";try{const response=await fetch("/api/v1/admin/meta/oauth/start",{method:"POST",headers:{Authorization:"Bearer "+key}});const data=await response.json();if(!response.ok)throw new Error(data.detail||"OAuth unavailable");window.location.assign(data.authorization_url);}catch(e){state.textContent="Không thể khởi tạo kết nối Meta: "+e.message;}});
checkHealth();

document.getElementById("load-assets").addEventListener("click",loadAssets);
document.getElementById("emergency-stop").addEventListener("click",async()=>{
 const key=await ensureKey();if(!key)return;
 if(!window.confirm("Dừng toàn bộ tự động hóa, xuất bản và tương tác?"))return;
 const state=document.getElementById("meta-state");
 try{const response=await fetch("/api/v1/admin/control/emergency-stop",{method:"POST",headers:{Authorization:"Bearer "+key}});
 const data=await response.json();if(!response.ok)throw new Error(data.detail||"Request failed");
 state.textContent="Emergency stop đã được kích hoạt. Mọi cờ tự động hóa đã tắt.";
 }catch(e){state.textContent="Không kích hoạt được emergency stop: "+e.message;}
});

async function loadProfilePosts(){
 const key=await ensureKey();if(!key)return;
 const list=document.getElementById("profile-post-list");list.textContent="Đang tải bài viết…";
 try{
  const response=await fetch("/api/v1/admin/profile-posts",{headers:{Authorization:"Bearer "+key}});
  const data=await response.json();if(!response.ok)throw new Error(data.detail||"Request failed");
  list.replaceChildren();
  if(!data.length){list.textContent="Chưa nhận được bài viết Profile qua User Webhooks.";return;}
  for(const post of data){
   const card=document.createElement("article");card.className="profile-post";
   const body=document.createElement("p");body.textContent=post.message||"Không có nội dung văn bản trong sự kiện.";
   const meta=document.createElement("small");meta.textContent=post.created_at;
   card.append(body,meta);
   if(post.permalink_url){const link=document.createElement("a");link.href=post.permalink_url;link.target="_blank";link.rel="noopener noreferrer";link.textContent="Mở bài viết";card.append(link);}
   list.append(card);
  }
 }catch(e){list.textContent="Không tải được bài viết: "+e.message;}
}
document.getElementById("load-profile-posts").addEventListener("click",loadProfilePosts);

async function adminPost(path){
 const key=await ensureKey();if(!key)return null;
 const response=await fetch(path,{method:"POST",headers:{Authorization:"Bearer "+key}});
 const data=await response.json();if(!response.ok)throw new Error(data.detail||"Request failed");return data;
}
async function runPageAction(path){
 const id=document.getElementById("page-select").value;
 if(!id){document.getElementById("meta-state").textContent="Hãy chọn một Page.";return;}
 try{const data=await adminPost(path.replace("{id}",id));document.getElementById("meta-state").textContent=JSON.stringify(data);await loadAssets();}
 catch(e){document.getElementById("meta-state").textContent="Thao tác thất bại: "+e.message;}
}
document.getElementById("subscribe-page-feed").addEventListener("click",()=>runPageAction("/api/v1/admin/assets/{id}/subscribe-feed-webhook"));
document.getElementById("enable-page").addEventListener("click",()=>runPageAction("/api/v1/admin/assets/{id}/enable"));
document.getElementById("disable-page").addEventListener("click",()=>runPageAction("/api/v1/admin/assets/{id}/disable"));
document.getElementById("subscribe-user-feed").addEventListener("click",async()=>{
 try{const data=await adminPost("/api/v1/admin/meta/subscribe-user-feed");document.getElementById("meta-state").textContent="User feed: "+JSON.stringify(data);}
 catch(e){document.getElementById("meta-state").textContent="Không đăng ký được User feed: "+e.message;}
});
document.getElementById("resume-system").addEventListener("click",async()=>{
 try{const data=await adminPost("/api/v1/admin/control/resume");document.getElementById("meta-state").textContent="System resumed; feature flags remain disabled. "+JSON.stringify(data);}
 catch(e){document.getElementById("meta-state").textContent=e.message;}
});
document.getElementById("enable-automation").addEventListener("click",async()=>{
 try{const data=await adminPost("/api/v1/admin/control/automation?enabled=true");document.getElementById("meta-state").textContent=JSON.stringify(data);}
 catch(e){document.getElementById("meta-state").textContent="Automation chưa thể bật: "+e.message;}
});
document.getElementById("enable-publishing").addEventListener("click",async()=>{
 try{const data=await adminPost("/api/v1/admin/control/publishing?enabled=true");document.getElementById("meta-state").textContent=JSON.stringify(data);}
 catch(e){document.getElementById("meta-state").textContent="Publishing chưa thể bật: "+e.message;}
});
document.getElementById("enable-interaction").addEventListener("click",async()=>{
 try{const data=await adminPost("/api/v1/admin/control/interaction?enabled=true");document.getElementById("meta-state").textContent=JSON.stringify(data);}
 catch(e){document.getElementById("meta-state").textContent="Interaction chưa thể bật: "+e.message;}
});

function requestKey(){return (window.crypto&&crypto.randomUUID)?crypto.randomUUID():String(Date.now())+"-"+Math.random().toString(16).slice(2);}
async function adminJson(path,body){
 const key=await ensureKey();if(!key)return null;
 const response=await fetch(path,{method:"POST",headers:{Authorization:"Bearer "+key,"Content-Type":"application/json"},body:JSON.stringify(body)});
 const data=await response.json();if(!response.ok)throw new Error(data.detail||"Request failed");return data;
}
async function loadSources(){
 const key=await ensureKey();if(!key)return;
 const list=document.getElementById("source-list");list.textContent="Đang tải nguồn…";
 try{
  const response=await fetch("/api/v1/admin/sources",{headers:{Authorization:"Bearer "+key}});
  const data=await response.json();if(!response.ok)throw new Error(data.detail||"Request failed");
  list.replaceChildren();
  if(!data.length){list.textContent="Chưa có nguồn.";return;}
  for(const source of data){
   const card=document.createElement("article");card.className="source-card";
   const title=document.createElement("b");title.textContent="#"+source.id+" · "+(source.title||source.publisher||source.url);
   const status=document.createElement("small");status.textContent="Trạng thái: "+((source.verification||{}).status||"unverified");
   const link=document.createElement("a");link.href=source.url;link.target="_blank";link.rel="noopener noreferrer";link.textContent="Mở nguồn";
   const verify=document.createElement("button");verify.textContent="Xác minh";
   verify.addEventListener("click",async()=>{
    if(!window.confirm("Bạn đã trực tiếp kiểm tra nguồn sơ cấp và ít nhất một nguồn đối chiếu?"))return;
    const urls=window.prompt("Nhập URL nguồn đối chiếu, mỗi dòng một URL:")||"";
    const note=window.prompt("Ghi chú kiểm chứng:")||"";
    if(!note.trim())return;
    try{await adminJson("/api/v1/admin/sources/"+source.id+"/verify",{primary_source_checked:true,corroborating_source_urls:urls.split(/\\r?\\n/).map(x=>x.trim()).filter(Boolean),conflicts_found:false,reviewer_note:note});await loadSources();}
    catch(e){alert("Không xác minh được: "+e.message);}
   });
   card.append(title,status,link,verify);list.append(card);
  }
 }catch(e){list.textContent="Không tải được nguồn: "+e.message;}
}
async function createResearchJob(){
 const query=document.getElementById("research-query").value.trim();if(!query)return;
 try{const result=await adminJson("/api/v1/admin/jobs",{job_type:"research.request",payload:{query},idempotency_key:requestKey()});document.getElementById("source-list").textContent="Đã tạo tác vụ nghiên cứu #"+result.id+". Tải nguồn lại sau khi worker xử lý.";}
 catch(e){document.getElementById("source-list").textContent="Không tạo được tác vụ: "+e.message;}
}
async function createDraftJob(){
 const query=document.getElementById("draft-query").value.trim();
 const ids=document.getElementById("draft-source-ids").value.split(",").map(x=>Number(x.trim())).filter(x=>Number.isInteger(x)&&x>0);
 if(!query||!ids.length)return;
 try{const targetAssetId=Number(document.getElementById("page-select").value)||null;const payload={query,source_ids:ids};if(targetAssetId)payload.target_asset_id=targetAssetId;const result=await adminJson("/api/v1/admin/jobs",{job_type:"content.draft",payload,idempotency_key:requestKey()});document.getElementById("content-list").textContent="Đã tạo tác vụ AI #"+result.id+". Tải bản thảo lại sau khi worker xử lý.";}
 catch(e){document.getElementById("content-list").textContent="Không tạo được bản thảo: "+e.message;}
}
async function loadContent(){
 const key=await ensureKey();if(!key)return;
 const list=document.getElementById("content-list");
 try{const response=await fetch("/api/v1/admin/content",{headers:{Authorization:"Bearer "+key}});const data=await response.json();if(!response.ok)throw new Error(data.detail||"Request failed");
 list.replaceChildren();if(!data.length){list.textContent="Chưa có bản thảo.";return;}
 for(const item of data){const row=document.createElement("article");row.className="content-card";const title=document.createElement("b");title.textContent="#"+item.id+" · "+item.title;const status=document.createElement("small");status.textContent="Trạng thái: "+item.status;const body=document.createElement("p");body.textContent=item.body||"";const evidence=document.createElement("small");evidence.textContent="Bản đồ chứng cứ: "+JSON.stringify(item.evidence_map||[]);row.append(title,status,body,evidence);list.append(row);}
 }catch(e){list.textContent="Không tải được bản thảo: "+e.message;}
}
async function validateContent(){
 const id=Number(document.getElementById("content-id").value);if(!Number.isInteger(id)||id<=0)return;
 try{const result=await adminJson("/api/v1/admin/jobs",{job_type:"content.validate",payload:{content_id:id},idempotency_key:requestKey()});document.getElementById("content-list").textContent="Đã gửi kiểm tra nội dung, tác vụ #"+result.id;}
 catch(e){document.getElementById("content-list").textContent="Không gửi được tác vụ: "+e.message;}
}
async function approveContent(){
 const id=Number(document.getElementById("content-id").value);if(!Number.isInteger(id)||id<=0)return;
 try{const result=await adminPost("/api/v1/admin/content/"+id+"/approve");document.getElementById("content-list").textContent="Đã phê duyệt: "+JSON.stringify(result);await loadContent();}
 catch(e){document.getElementById("content-list").textContent="Không phê duyệt được: "+e.message;}
}
async function schedulePublish(){
 const pageId=Number(document.getElementById("page-select").value);
 const contentId=Number(document.getElementById("publish-content-id").value);
 if(!pageId||!contentId){document.getElementById("content-list").textContent="Chọn Page và nhập Content ID.";return;}
 const local=document.getElementById("publish-schedule").value;
 const body={job_type:"publish.content",payload:{asset_id:pageId,content_id:contentId},idempotency_key:requestKey()};
 if(local){const date=new Date(local);if(Number.isNaN(date.getTime()))return;body.scheduled_for=date.toISOString();}
 try{const result=await adminJson("/api/v1/admin/jobs",body);document.getElementById("content-list").textContent="Đã tạo tác vụ xuất bản: "+JSON.stringify(result);}
 catch(e){document.getElementById("content-list").textContent="Không tạo được lịch đăng: "+e.message;}
}
document.getElementById("load-sources").addEventListener("click",loadSources);
document.getElementById("run-research").addEventListener("click",createResearchJob);
document.getElementById("create-draft").addEventListener("click",createDraftJob);
document.getElementById("load-content").addEventListener("click",loadContent);
document.getElementById("validate-content").addEventListener("click",validateContent);
document.getElementById("approve-content").addEventListener("click",approveContent);
document.getElementById("schedule-publish").addEventListener("click",schedulePublish);

async function loadStrategy(){
 const key=await ensureKey();if(!key)return;
 const id=Number(document.getElementById("page-select").value);
 const asset=(window.pageAssetsCache||[]).find(x=>x.id===id);
 if(!asset)return;
 try{
  const response=await fetch("/api/v1/admin/page-strategies",{headers:{Authorization:"Bearer "+key}});
  const data=await response.json();if(!response.ok)throw new Error(data.detail||"Request failed");
  const s=data.find(x=>x.asset_external_id===asset.external_id);
  document.getElementById("strategy-role").value=s?.editorial_role||"";
  document.getElementById("strategy-audience").value=s?.audience||"";
  document.getElementById("strategy-tone").value=s?.tone||"neutral";
  document.getElementById("strategy-research-interval").value=s?.research_interval_hours||24;
  document.getElementById("strategy-post-interval").value=s?.post_interval_hours||24;
  document.getElementById("strategy-topics").value=(s?.topics||[]).join("\\n");
  document.getElementById("strategy-keywords").value=(s?.keywords||[]).join("\\n");
  document.getElementById("strategy-prohibited").value=(s?.prohibited_topics||[]).join("\\n");
  document.getElementById("strategy-enabled").checked=!!s?.is_enabled;
  document.getElementById("strategy-auto-publish").checked=!!s?.auto_publish;
 }catch(e){document.getElementById("meta-state").textContent="Không tải được chiến lược: "+e.message;}
}
async function saveStrategy(){
 const id=Number(document.getElementById("page-select").value);if(!id)return;
 const lines=id=>document.getElementById(id).value.split(/\\r?\\n/).map(x=>x.trim()).filter(Boolean);
 const body={
  editorial_role:document.getElementById("strategy-role").value,
  audience:document.getElementById("strategy-audience").value,
  tone:document.getElementById("strategy-tone").value||"neutral",
  research_interval_hours:Number(document.getElementById("strategy-research-interval").value||24),
  post_interval_hours:Number(document.getElementById("strategy-post-interval").value||24),
  topics:lines("strategy-topics"),keywords:lines("strategy-keywords"),
  prohibited_topics:lines("strategy-prohibited"),
  is_enabled:document.getElementById("strategy-enabled").checked,
  auto_publish:document.getElementById("strategy-auto-publish").checked,
  require_human_approval:true
 };
 const key=await ensureKey();if(!key)return;
 try{const response=await fetch("/api/v1/admin/assets/"+id+"/strategy",{method:"PUT",headers:{Authorization:"Bearer "+key,"Content-Type":"application/json"},body:JSON.stringify(body)});const data=await response.json();if(!response.ok)throw new Error(data.detail||"Request failed");document.getElementById("meta-state").textContent="Đã lưu chiến lược: "+JSON.stringify(data);}
 catch(e){document.getElementById("meta-state").textContent="Không lưu được chiến lược: "+e.message;}
}
document.getElementById("load-strategy").addEventListener("click",loadStrategy);
document.getElementById("page-select").addEventListener("change",loadStrategy);
document.getElementById("save-strategy").addEventListener("click",saveStrategy);

async function adminGet(path){
 const key=await ensureKey();if(!key)return null;
 const response=await fetch(path,{headers:{Authorization:"Bearer "+key}});
 const data=await response.json();if(!response.ok)throw new Error(data.detail||"Request failed");return data;
}
async function loadAnalytics(){
 const box=document.getElementById("analytics-list");box.textContent="Đang tải…";
 try{const data=await adminGet("/api/v1/admin/analytics");box.textContent=JSON.stringify(data,null,2);}
 catch(e){box.textContent="Không tải được thống kê: "+e.message;}
}
async function loadJobs(){
 const box=document.getElementById("jobs-list");box.textContent="Đang tải…";
 try{const data=await adminGet("/api/v1/admin/jobs");box.replaceChildren();if(!data.length){box.textContent="Chưa có tác vụ.";return;}
 for(const job of data){const row=document.createElement("div");row.className="job-row";row.textContent="#"+job.id+" · "+job.job_type+" · "+job.status+" · attempts "+job.attempts;box.append(row);}
 }catch(e){box.textContent="Không tải được tác vụ: "+e.message;}
}
async function loadAudit(){
 const box=document.getElementById("audit-list");box.textContent="Đang tải…";
 try{const data=await adminGet("/api/v1/admin/audit");box.textContent=JSON.stringify(data,null,2);}
 catch(e){box.textContent="Không tải được audit log: "+e.message;}
}
document.getElementById("load-analytics").addEventListener("click",loadAnalytics);
document.getElementById("load-jobs").addEventListener("click",loadJobs);
document.getElementById("load-audit").addEventListener("click",loadAudit);

async function loadInsights(){
 const id=Number(document.getElementById("page-select").value);if(!id)return;
 const period=document.getElementById("insights-period").value;
 const box=document.getElementById("insights-list");box.textContent="Đang tải Page Insights…";
 try{const data=await adminGet("/api/v1/admin/assets/"+id+"/insights?period="+encodeURIComponent(period));box.textContent=JSON.stringify(data,null,2);}
 catch(e){box.textContent="Không tải được Insights: "+e.message;}
}
document.getElementById("load-insights").addEventListener("click",loadInsights);
