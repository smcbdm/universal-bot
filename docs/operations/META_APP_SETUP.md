# Thiết lập Meta App

## Callback

Callback phải trùng tuyệt đối với `META_REDIRECT_URI` và được khai báo trong cấu hình Facebook Login. Production phải dùng HTTPS.

## Quyền yêu cầu

Luồng Page discovery và xuất bản hiện cần các quyền được khai báo trong `META_OAUTH_SCOPES`:
- `pages_show_list`
- `pages_read_engagement`
- `pages_manage_posts`
- `pages_manage_engagement` dành cho các luồng bình luận đã được xác minh.
- `pages_manage_metadata` để đăng ký Page feed Webhooks.
- `user_posts` để đọc bài viết Profile trong phạm vi Meta cho phép và nhận User feed Webhooks.
- `read_insights` để đọc Page Insights.

OAuth thành công không đồng nghĩa mọi Page task đã được cấp. Hệ thống lưu Page tasks từ `/me/accounts`; chỉ Page có `CREATE_CONTENT` mới đủ điều kiện bật xuất bản.

Quyền nâng cao và App Review phụ thuộc loại ứng dụng, người dùng và tài sản được quản lý. Không coi quyền trong chế độ development là bằng chứng app đã đủ điều kiện phục vụ tài sản ngoài vai trò app.

## Tách Profile và Page

User token được lưu mã hóa để nhận dạng tài khoản và kiểm tra các quyền đã cấp. Page token được lưu mã hóa riêng theo Page. Tự động xuất bản Profile bị khóa; nội dung Profile do người dùng đăng theo mô hình đã thống nhất.

## Xử lý token

Token không được trả về Dashboard hoặc API response. Token được mã hóa bằng Fernet trước khi lưu. Khi đổi khóa mã hóa, phải có quy trình giải mã và mã hóa lại trước khi thay khóa; nếu mất khóa, token cũ không thể giải mã.


## Tài liệu chính thức
- Graph API Versioning: https://developers.facebook.com/docs/graph-api/guides/versioning
- Graph API Explorer và trạng thái quyền: https://developers.facebook.com/docs/graph-api/guides/explorer
- Page Feed: https://developers.facebook.com/docs/graph-api/reference/page/feed/

- Page Webhooks setup: https://developers.facebook.com/docs/graph-api/webhooks/getting-started/webhooks-for-pages
- Page Subscribed Apps: https://developers.facebook.com/docs/graph-api/reference/page/subscribed_apps
- Object Comments: https://developers.facebook.com/docs/graph-api/reference/v27.0/object/comments/

## User feed Webhooks

Cấu hình User object và field `feed` trong Meta App Webhooks. Có thể đăng ký bằng endpoint quản trị `/api/v1/admin/meta/subscribe-user-feed`; endpoint dùng App access token ở server. Người dùng phải cài/ủy quyền app và cấp `user_posts`. Development mode chỉ phát sự kiện cho người có vai trò trên app; Live mode cần quyền tương ứng được Meta phê duyệt. User feed edge không hỗ trợ tạo bài; Profile vẫn đăng thủ công.

- User Webhooks: https://developers.facebook.com/docs/graph-api/webhooks/reference/user/
- App subscriptions edge: https://developers.facebook.com/docs/graph-api/webhooks/subscriptions-edge/
- User Feed: https://developers.facebook.com/docs/graph-api/reference/user/feed/

Page Insights cần Page access token của người có ANALYZE task, cùng `read_insights` và `pages_read_engagement`. Một số Page có thể không có dữ liệu nếu chưa đạt ngưỡng 100 lượt thích; phần lớn chỉ số cập nhật khoảng mỗi 24 giờ. Hệ thống hiện chỉ truy vấn `page_post_engagements` và `page_impressions` trong cửa sổ 30 ngày.

- Page Insights reference: https://developers.facebook.com/docs/graph-api/reference/insights/
- Insights API getting started: https://developers.facebook.com/docs/insights/get-started
