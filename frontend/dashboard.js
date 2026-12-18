let adminKey = "";
async function checkHealth(){const el=document.getElementById("service-state");el.textContent="Đang kiểm tra API…";try{const response=await fetch("/health",{headers:{Accept:"application/json"}});if(!response.ok)throw new Error("HTTP "+response.status);const data=await response.json();el.textContent="API: "+data.status+" · "+data.service+" · Kết nối thành công";}catch(error){el.textContent="Chưa kết nối được API. Hãy kiểm tra dịch vụ backend.";}}
async function ensureKey(){if(!adminKey){adminKey=window.prompt("Nhập ADMIN_API_KEY đã cấu hình trên máy chủ:")||"";}return adminKey;}
async function loadAssets(){const key=await ensureKey();if(!key)return;const state=document.getElementById("meta-state");const list=document.getElementById("asset-list");try{const response=await fetch("/api/v1/admin/assets",{headers:{Authorization:"Bearer "+key}});if(!response.ok)throw new Error("HTTP "+response.status);const assets=await response.json();state.textContent="Đã xác thực Dashboard. Tài sản kết nối sẽ ở trạng thái tắt cho đến khi kiểm tra quyền.";list.textContent=assets.length?assets.map(a=>a.asset_type.toUpperCase()+" · "+a.name+" · "+(a.is_enabled?"Đang bật":"Đang tắt")).join("\\n"):"Chưa có tài sản Meta."; }catch(e){adminKey="";state.textContent="Không xác thực được hoặc API chưa sẵn sàng.";list.textContent="";}}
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
