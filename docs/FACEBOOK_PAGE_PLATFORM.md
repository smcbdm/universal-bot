# Facebook Page Platform — Phạm vi và kiến trúc

## Quyết định sản phẩm

Universal Bot chỉ triển khai kênh Facebook thông qua API chính thức của Meta. Một tài khoản Facebook chính được dùng để đăng nhập OAuth và cấp quyền kết nối nhiều Facebook Page. Tài khoản này là danh tính kết nối, không phải đối tượng để bot tự động đọc hoặc trả lời Messenger cá nhân. Bot thực hiện hành động trong phạm vi từng Page đã kết nối.

Phạm vi được chọn gồm Messenger inbox của Page; bình luận và các thao tác phản hồi/kiểm duyệt được API cho phép; bài viết và các thao tác đọc, tạo, cập nhật, xóa hoặc lên lịch nếu endpoint hỗ trợ; thông tin và hoạt động quản trị Page có API công khai, đủ quyền và được Meta phê duyệt.

Phạm vi này không đồng nghĩa với toàn bộ chức năng có trong giao diện Facebook. Không lưu mật khẩu Facebook, không dùng private API, scraping hoặc giả lập thao tác người dùng.

## Mô hình kết nối

1. Owner đăng nhập Universal Bot và bắt đầu OAuth do Meta cung cấp.
2. Backend nhận callback có state chống CSRF, đổi authorization code và lấy danh sách Page mà tài khoản có thể truy cập.
3. Owner chọn Page cần kết nối.
4. Backend kiểm tra Page access token, permissions và Page tasks cần thiết theo từng năng lực.
5. Backend lưu token đã mã hóa, trạng thái kết nối, quyền và thông tin Page.
6. Backend đăng ký webhook subscriptions cần thiết cho từng Page.
7. Khi token bị thu hồi, hết hiệu lực hoặc quyền thay đổi, Page được đánh dấu cần kết nối lại/thiếu quyền; không tiếp tục gọi API bằng token không hợp lệ.

Không giả định mọi Page mà tài khoản nhìn thấy đều cấp đủ quyền cho mọi thao tác.

## Phân vùng dữ liệu multi-Page

- meta_connections: danh tính OAuth, Meta user reference, scopes, trạng thái, thời điểm xác thực và thu hồi.
- facebook_pages: page_id, tên, trạng thái kết nối, Page access token mã hóa, permissions, Page tasks và thời điểm kiểm tra token.
- page_webhook_subscriptions: Page, webhook fields, trạng thái đăng ký và lần xác minh gần nhất.
- page_events: sự kiện webhook, Page, loại sự kiện, mã chống trùng lặp, thời điểm nhận và trạng thái xử lý.
- conversations: luôn gắn page_id; định danh người nhắn chỉ có ý nghĩa trong phạm vi dữ liệu Page trừ khi có cơ chế liên kết được xác minh.
- messages: gắn conversation và Page.
- page_posts: bài viết, trạng thái xuất bản và lịch đăng.
- page_comments: bình luận, bài viết gốc, trạng thái xử lý và phản hồi.
- page_settings: cấu hình AI, tri thức, workflow, chính sách trả lời và quy tắc kiểm duyệt theo Page.
- audit_logs: Page, owner, hành động, đối tượng, kết quả, lý do từ chối và correlation ID; không ghi token/secret.

Mọi truy vấn và lệnh Page-scoped phải kiểm tra quyền với page_id ở backend. Không dựa vào Page ID do frontend gửi để quyết định quyền.

## Nhóm năng lực API

### Messenger
- Nhận sự kiện messages qua Page webhooks.
- Đọc và quản lý hội thoại trong phạm vi endpoint hỗ trợ.
- Gửi phản hồi theo chính sách nhắn tin Meta.
- Hỗ trợ handoff sang người quản trị và lưu audit theo Page.

### Bình luận và kiểm duyệt
- Nhận sự kiện feed/comment qua Page webhooks.
- Đọc bình luận thuộc nội dung Page trong phạm vi quyền.
- Trả lời bình luận; ẩn hoặc xóa khi endpoint và Page task cho phép.
- Không tự động ẩn/xóa dựa trên suy đoán không có quy tắc được Owner phê duyệt.

### Bài viết
- Đọc bài viết Page; tạo bài viết; cập nhật hoặc xóa khi endpoint hỗ trợ.
- Lên lịch và quản lý trạng thái xuất bản nếu API/đối tượng tương ứng hỗ trợ.
- Hỗ trợ văn bản, liên kết, ảnh/video theo API cụ thể; không mặc định mọi định dạng có cùng khả năng.

### Quản trị Page
- Đồng bộ thông tin Page và trạng thái quyền.
- Kiểm tra token, permissions, Page tasks và webhook subscription.
- Hiển thị quyền đang có/thiếu.
- Chỉ thực hiện tác vụ quản trị có endpoint công khai và được cấp quyền rõ ràng. Chức năng không có endpoint phù hợp được đánh dấu không hỗ trợ qua API.

## Kiến trúc backend

- MetaAuthModule: OAuth, callback, state/CSRF protection, token exchange và thu hồi.
- FacebookPagesModule: danh sách Page, registry, quyền và trạng thái kết nối.
- PageTokenVault: mã hóa token khi lưu; giải mã trong phạm vi thao tác API; che token khỏi log và AI context.
- PageWebhookModule: xác minh webhook, nhận sự kiện, chống replay/trùng lặp và enqueue.
- MessengerModule: hội thoại và gửi/nhận tin nhắn.
- PageCommentsModule: đọc, phản hồi và kiểm duyệt bình luận.
- PageContentModule: bài viết và lịch xuất bản.
- PageAdminCapabilities: capability registry, ánh xạ endpoint, permissions và Page tasks.
- AuditModule: nhật ký các hành động quan trọng.
- AIOrchestrator và WorkflowEngine: chỉ nhận context đã loại bỏ secret và giới hạn theo Page.

Webhook handler chỉ xác thực, ghi nhận và enqueue; không xử lý AI nặng trực tiếp trong HTTP request. Meta API adapter cần version pinning, timeout, retry có kiểm soát, rate-limit handling và phân loại lỗi OAuth/permission/policy.

## An toàn hành động

- Mặc định từ chối hành động nếu token, Page task hoặc permission không đủ.
- Không gửi tin nhắn ngoài cửa sổ, chính sách hoặc điều kiện opt-in do Meta quy định.
- Không spam bình luận, tin nhắn hoặc tương tác hàng loạt.
- Đăng/sửa/xóa bài viết, ẩn/xóa bình luận và thao tác quản trị có tác động bên ngoài phải qua policy checks; có thể yêu cầu Owner xác nhận tùy cấu hình và mức độ tác động.
- Mọi thao tác phải có audit record; dùng idempotency key khi API và loại hành động cho phép.
- Token không được đưa vào prompt, client logs, exception traces hoặc audit payload.

## Quyền Meta và phê duyệt

Danh sách quyền dự kiến, phải xác minh theo use case và phiên bản API tại thời điểm triển khai:

- pages_show_list: lấy danh sách Page người dùng có thể truy cập.
- pages_manage_metadata: quản lý webhook/subscription và metadata cần thiết.
- pages_read_engagement: đọc dữ liệu tương tác/nội dung Page theo phạm vi API.
- pages_read_user_content: đọc nội dung do người dùng đăng lên Page khi use case yêu cầu.
- pages_messaging: Messenger của Page.
- pages_manage_posts: tạo, cập nhật và xóa bài viết Page.
- pages_manage_engagement: tương tác/kiểm duyệt bình luận theo endpoint.

Chỉ thêm quyền hoặc feature khi có use case cụ thể. Page access token phải do người có Page task tương ứng cấp; các task có thể khác nhau theo Page, ví dụ MESSAGING, MODERATE, CREATE_CONTENT và MANAGE. Ứng dụng có thể cần App Review và Advanced Access trước khi hoạt động với Page/tài khoản ngoài nhóm vai trò của app. Không cam kết tính năng hoạt động trước khi kiểm tra quyền thực tế.

## Webhook và vận hành

- Đăng ký Page webhook fields cần thiết, phân biệt feed và messages theo tính năng.
- Xác minh chữ ký và tính hợp lệ của request theo tài liệu Meta.
- Chống trùng lặp webhook; xử lý retry và dead-letter queue.
- Theo dõi subscription, token validity, permission drift, webhook delivery và API errors.
- Một Page lỗi không được làm gián đoạn xử lý các Page khác.

## Trình tự phát triển

1. Hoàn thiện nền móng và kiểm thử Giai đoạn 1.
2. Xây dựng AI Core và Workflow Engine.
3. Triển khai Meta OAuth và multi-Page registry.
4. Triển khai webhook gateway và capability/permission checks.
5. Tích hợp Messenger.
6. Tích hợp comments/moderation.
7. Tích hợp Page posts/publishing.
8. Bổ sung tác vụ quản trị Page khác sau khi xác minh endpoint, quyền và use case.
9. Kiểm thử tích hợp, App Review/Advanced Access và vận hành.

## Tài liệu Meta tham chiếu

- Page Feed: https://developers.facebook.com/docs/graph-api/reference/page/feed/
- Webhooks for Pages: https://developers.facebook.com/docs/graph-api/webhooks/getting-started/webhooks-for-pages/
- Page Conversations: https://developers.facebook.com/docs/graph-api/reference/page/conversations/
- Object Comments: https://developers.facebook.com/docs/graph-api/reference/v27.0/object/comments/
- Messenger Quick Start: https://developers.facebook.com/docs/messenger-platform/getting-started/quick-start
- Webhooks overview: https://developers.facebook.com/docs/graph-api/webhooks/