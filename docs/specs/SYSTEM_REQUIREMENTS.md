# Đặc tả yêu cầu hệ thống Universal Bot

## Mục tiêu

Điều phối một Facebook Profile chính và tám Facebook Page thông qua một hệ thống AI trung tâm; hỗ trợ nghiên cứu Internet, kiểm chứng nguồn, sản xuất nội dung, quản lý quyền hình ảnh, xuất bản Page và tương tác trong giới hạn Meta cho phép.

## Yêu cầu chức năng

- FR-01: Quản lý kết nối Profile/Page tách biệt và hiển thị quyền đã cấp.
- FR-02: Nhận Webhook, xác minh chữ ký, lưu sự kiện và chống trùng.
- FR-03: Lưu tám Page dưới dạng tài sản độc lập; chưa gán vai trò/chủ đề mặc định.
- FR-04: Tạo tác vụ nghiên cứu từ lịch và yêu cầu điều phối.
- FR-05: Lưu nguồn với URL, tên nguồn, tác giả/tổ chức, ngày xuất bản/truy cập và ghi chú xác minh.
- FR-06: Tạo bản thảo có liên kết nguồn và lịch sử phiên bản.
- FR-07: Lưu hồ sơ quyền hình ảnh; chặn media chưa đủ căn cứ.
- FR-08: Lập lịch và xuất bản Page khi có token/quyền hợp lệ.
- FR-09: Theo dõi sự kiện và tương tác chỉ với thao tác được xác minh.
- FR-10: Có Dashboard cho tài sản, nội dung, lịch, tác vụ, nguồn và nhật ký.
- FR-11: Có pause theo module/Page và emergency stop toàn hệ thống.
- FR-12: Ghi audit log cho mọi hành động thay đổi dữ liệu hoặc gọi API bên ngoài.

## Yêu cầu phi chức năng

- NFR-01: Không lưu bí mật trong Git, frontend hoặc log.
- NFR-02: API nội bộ yêu cầu xác thực; quyền tối thiểu.
- NFR-03: Có timeout, retry có giới hạn, backoff và idempotency.
- NFR-04: Có health check, metrics, cảnh báo, backup và kiểm tra restore.
- NFR-05: Dịch vụ không phụ thuộc việc người dùng mở Dashboard.
- NFR-06: Nội dung tự động đăng phải truy vết được đến nguồn và hồ sơ quyền media.
- NFR-07: Mọi thao tác Meta bị ràng buộc bởi capability matrix và policy version.
- NFR-08: Có thể tắt riêng từng module, từng Page và toàn hệ thống.

## Ngoài phạm vi được phép

- Scraping Facebook, private API, giả lập đăng nhập hoặc browser automation để né giới hạn.
- Tự động reaction qua endpoint không hỗ trợ.
- Tự động đăng Profile khi endpoint chính thức không cho phép.
- Tự động sử dụng hình ảnh không rõ quyền.

## Tiêu chí nghiệm thu tổng thể

Hệ thống chỉ được coi là vận hành khi triển khai trên máy chủ có giám sát, có cấu hình Meta hợp lệ, các luồng được kiểm thử end-to-end, backup/restore thành công, quyền và audit được kiểm tra, và emergency stop hoạt động.

## Bổ sung yêu cầu Profile và tương tác

- FR-13: Nhận User feed Webhooks khi app được cấp quyền và Profile cài/ủy quyền app.
- FR-14: Lưu sự kiện Profile, lấy chi tiết bài viết qua user token có `user_posts` khi Meta cho phép.
- FR-15: Giữ Profile publishing ở chế độ thủ công vì User Feed edge không hỗ trợ tạo bài.
- FR-16: Hỗ trợ Page-to-Page comment theo điều kiện quyền, MODERATE task, giới hạn tần suất và emergency stop.
- FR-17: Không tự động reaction; không tự động bình luận lên Profile post khi chưa có kiểm thử quyền và chính sách.

## Bổ sung chiến lược tự động hóa theo Page

- FR-18: Lưu cấu hình biên tập độc lập cho từng Page: vai trò, độc giả, chủ đề, từ khóa, giọng điệu và nội dung cần tránh.
- FR-19: Chạy nghiên cứu định kỳ theo chu kỳ cấu hình; không chạy khi Page chưa bật hoặc chưa có chủ đề.
- FR-20: Tự tạo bản thảo gắn với Page đích sau khi có kết quả nghiên cứu và AI provider hợp lệ.
- FR-21: Có thể tự xuất bản theo chu kỳ chỉ với nội dung đã được kiểm chứng và phê duyệt; không cho phép tự bỏ qua bước phê duyệt.
- FR-22: Hỗ trợ bài văn bản và một ảnh đơn có hồ sơ quyền được phê duyệt. Story, video và bài nhiều ảnh chưa nằm trong phạm vi phát hành hiện tại.

- FR-23: Đọc Page Insights theo quyền `read_insights`, `pages_read_engagement` và Page task ANALYZE; không giả định mọi Page đều có dữ liệu.
