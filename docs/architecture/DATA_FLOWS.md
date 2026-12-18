# Luồng dữ liệu Universal Bot

## A. Profile chính → AI → Page

1. Profile đăng nội dung.
2. Adapter Profile chỉ nhận dữ liệu qua endpoint/Webhook được Meta cấp quyền.
3. Event Inbox xác minh chữ ký, chống trùng và lưu sự kiện.
4. AI phân tích ngữ cảnh, mức liên quan và chính sách.
5. Interaction Policy kiểm tra thao tác có API hỗ trợ hay không.
6. Chỉ hành động đã được bật và kiểm thử mới được đưa vào queue.

Nếu Profile không cung cấp API cần thiết, luồng tự động hóa dừng ở mức dữ liệu có thể truy cập hợp lệ; không scraping.

## B. Internet → AI → Page

1. Scheduler tạo nhiệm vụ nghiên cứu theo cấu hình.
2. Research Engine tìm nguồn và lưu URL, tiêu đề, tác giả/tổ chức, ngày xuất bản, ngày truy cập và trích đoạn cần thiết.
3. Verification Engine đối chiếu dữ kiện, gắn trạng thái tin cậy và ghi nhận mâu thuẫn.
4. Content Engine tạo bản thảo gắn source IDs.
5. Media Rights kiểm tra giấy phép và điều kiện sử dụng ảnh.
6. Policy Gate kiểm tra trùng lặp, nguồn, bản quyền, giới hạn đăng và trạng thái Page.
7. Publishing Queue gửi lệnh đăng đến Page adapter.
8. Kết quả API và ID bài đăng được lưu.

## C. Page ↔ Page

1. Page Webhooks/Graph API cung cấp sự kiện feed được cấp quyền.
2. Event Inbox lưu sự kiện và chống trùng.
3. Orchestrator xác định ngữ cảnh.
4. Interaction Policy đối chiếu ma trận thao tác Meta.
5. Chỉ hành động được hỗ trợ mới được enqueue; reaction tự động bị vô hiệu hóa theo khảo sát hiện tại.

## D. Vòng đời tác vụ

`PENDING → VALIDATING → QUEUED → RUNNING → SUCCEEDED`

Nhánh lỗi: `RETRY_WAIT → FAILED`; lỗi quyền hoặc chính sách chuyển `BLOCKED`. Tác vụ ghi lên Meta phải chống chạy trùng và không retry mù khi kết quả request không rõ.

## E. Profile chính → hệ thống

1. Profile chính vẫn đăng thủ công.
2. User feed Webhook nhận sự kiện khi app đã được đăng ký object `user`, field `feed`, người dùng đã cài/ủy quyền app và cấp permission tương ứng.
3. Worker dùng user token có `user_posts` để lấy chi tiết bài viết khi Meta cho phép; sự kiện và bài viết được lưu vào Profile inbox.
4. Nếu không có quyền hoặc Meta không trả chi tiết, hệ thống giữ sự kiện thô và không tự truy cập bằng scraping.
5. Việc Page bình luận vào Profile post chưa được tự động bật; chỉ triển khai sau khi kiểm thử endpoint, quyền và chính sách trên tài khoản thực.

## F. Page ↔ Page

1. Page feed Webhooks báo sự kiện feed.
2. Worker chỉ xét bài do chính Page đích đăng và thuộc các Page đã kết nối.
3. AI tạo bình luận có nội dung cụ thể; nếu không có đóng góp thực chất thì bỏ qua.
4. Chọn một Page nguồn theo cơ chế luân phiên xác định; giới hạn tối đa 5 bình luận/Page/24 giờ và một bình luận/Page nguồn trên mỗi bài.
5. Comment API chỉ chạy khi Page nguồn và Page đích đều có MODERATE task, Page token có quyền phù hợp và interaction switches đang bật.
