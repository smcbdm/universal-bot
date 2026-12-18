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
  select.replaceChildren(new Option("Chọn Page",""));
  for(const asset of assets.filter(a=>a.asset_type==="page")){
   select.add(new Option(asset.name+" · "+(asset.is_enabled?"ON":"OFF"),String(asset.id)));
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
