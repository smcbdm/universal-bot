# Universal Bot — Kế hoạch phát triển

Tài liệu này lưu các giai đoạn và quyết định triển khai đã được thống nhất cho Universal Bot. Đây là danh sách công việc đang chờ thực hiện, không phải nhật ký hoàn thành.

## Nguyên tắc quản lý kế hoạch

- Chỉ ghi những nội dung đã được người dùng xác nhận hoặc đã có trong kế hoạch trước đó. Điểm chưa rõ phải được hỏi, không tự suy đoán.
- Sau mỗi giai đoạn, kiểm tra sản phẩm và đối chiếu với phạm vi đã thống nhất.
- Chỉ xem một giai đoạn là hoàn thành khi các hạng mục thuộc giai đoạn đó đã được thực hiện và kiểm tra. Phải báo cáo rõ phần đã kiểm tra và phần còn giới hạn.
- Khi một giai đoạn được xác nhận hoàn thành, xóa toàn bộ mục của giai đoạn đó khỏi file này trong một commit riêng hoặc cùng commit bàn giao. Lịch sử Git lưu lại các phiên bản kế hoạch trước đó.
- Nếu phát sinh trở ngại khi ghi hoặc triển khai, lập kế hoạch khắc phục trong repository, theo dõi đến khi xử lý xong và xóa kế hoạch khắc phục khi đã đáp ứng đầy đủ yêu cầu.
- Không tự bổ sung tính năng, nền tảng, tiêu chí hoặc công nghệ chưa được thống nhất.

## Thiết kế đã thống nhất

- Sản phẩm: bot đa năng, phục vụ quy mô cá nhân với một người quản trị.
- Kênh nhắn tin: Facebook Messenger và Instagram Direct. Trong thiết kế này, “Message” được xác định là Facebook Messenger, không phải Apple Messages.
- Hạ tầng: cloud riêng.
- AI: mô hình hybrid, kết hợp API AI bên ngoài và mô hình AI cục bộ.
- Công nghệ nền tảng đã chọn: Node.js, TypeScript, NestJS 12, PostgreSQL + pgvector, Redis + BullMQ, Docker. Dashboard dự kiến dùng HTML/CSS/JS hoặc React; lựa chọn triển khai cụ thể cần được chốt khi bước vào phần dashboard.
- Kiến trúc: Channel Gateway; backend modules gồm Authentication, Conversation, AI Orchestrator, Workflow Engine, Memory Manager, Tool Manager, Notification và Audit/Security; lớp Cloud AI và Local AI; PostgreSQL và Redis.
- Luồng xử lý AI đi qua AI Orchestrator; không để hai mô hình tự trả lời song song. Rule Engine được ưu tiên đối với các quy tắc bắt buộc.
- Tool actions phải có phân quyền và audit; tác vụ nhạy cảm cần xác nhận.
- Không tự động hợp nhất danh tính Messenger và Instagram nếu chưa có xác minh hoặc sự đồng ý phù hợp.

## Các giai đoạn còn trong kế hoạch

### Giai đoạn 1 — Nền móng

Phạm vi đã nêu trong kế hoạch: repository, backend, cơ sở dữ liệu, API và nền tảng quản trị/phân quyền.

Đã thực hiện:
- Tạo repository GitHub smcbdm/universal-bot.
- Đưa bộ khung NestJS 12 + TypeScript lên nhánh main.
- Thêm cấu hình Dockerfile và Docker Compose.
- Thêm cấu hình PostgreSQL 17 + pgvector và Redis 7.
- Thêm health endpoint /api/v1/health và schema cơ sở dữ liệu ban đầu.
- Thêm Authentication owner-only: password hashing scrypt, JWT HS256 và endpoint `/auth/me`.
- Thêm liveness/readiness kiểm tra PostgreSQL và Redis.
- Thêm Vitest, 3 unit tests và GitHub Actions CI.
- Thêm `package-lock.json`; CI và Dockerfile cài đặt bằng `npm ci`.
- Thêm tài liệu kiến trúc.

Còn phải thực hiện hoặc xác minh:
- [Đã xác minh trên GitHub Actions] `npm ci` và build NestJS thành công.
- [Đã xác minh trên GitHub Actions] Docker Compose khởi chạy API, PostgreSQL và Redis; readiness và schema hoạt động.
- [Đã xác minh] 3/3 unit tests Authentication đạt; smoke test đăng nhập Owner, JWT, `/auth/me` và từ chối request thiếu token.
- [Đang chờ quyết định hạ tầng] Triển khai lên cloud riêng sau khi người dùng chọn nhà cung cấp.
- Redis queue client/BullMQ và kiểm thử bảo mật độc lập chưa thuộc phần đã nghiệm thu.

**Trạng thái:** Chưa hoàn thành. Không xóa giai đoạn này khỏi kế hoạch cho đến khi các hạng mục còn lại được xử lý và kiểm tra.

Báo cáo rà soát và kế hoạch khắc phục: [PHASE1_VALIDATION.md](./PHASE1_VALIDATION.md).

### Giai đoạn 2 — AI Core

Phạm vi đã thống nhất:
- Xây dựng AI Orchestrator làm đầu mối điều phối.
- Tích hợp mô hình AI qua API bên ngoài và mô hình AI cục bộ theo kiến trúc hybrid.
- Xử lý intent.
- Kết hợp AI với kịch bản/quy tắc; quy tắc bắt buộc được ưu tiên.
- Xây dựng Memory Manager.
- Hỗ trợ xử lý và phản hồi bằng tiếng Việt.

Chi tiết triển khai và tiêu chí nghiệm thu chưa được đặc tả đầy đủ; cần làm rõ trước khi triển khai các phần còn mơ hồ.

### Giai đoạn 3 — Workflow Engine

Phạm vi đã thống nhất:
- Xây dựng hệ thống kịch bản.
- Hỗ trợ điều kiện và các nhánh xử lý.
- Hỗ trợ chuyển tiếp cho người xử lý khi cần (handoff).
- Ghi log quá trình thực thi.

Chi tiết định dạng workflow, giao diện cấu hình và tiêu chí nghiệm thu cần được chốt trước khi triển khai.

### Giai đoạn 4 — Facebook Messenger

Phạm vi đã thống nhất:
- Tích hợp Facebook Messenger thông qua nền tảng Meta.
- Thiết lập Meta App và webhook.
- Xử lý quyền truy cập, token và luồng gửi/nhận tin nhắn.
- Kết nối kênh Messenger với Conversation, AI Orchestrator và Workflow Engine.

Các quyền, cấu hình Meta và điều kiện triển khai thực tế phải được kiểm tra theo tài liệu hiện hành khi thực hiện giai đoạn này.

### Giai đoạn 5 — Instagram Direct

Phạm vi đã thống nhất:
- Tích hợp Instagram Messaging API.
- Kết nối tài khoản Instagram Professional theo yêu cầu của nền tảng.
- Đồng bộ luồng hội thoại với hệ thống backend.
- Kết nối với AI Orchestrator và Workflow Engine.

Điều kiện tài khoản, quyền API và giới hạn nền tảng phải được xác minh trước khi triển khai.

### Giai đoạn 6 — Hoàn thiện và vận hành

Phạm vi đã nêu trong kế hoạch:
- Hoàn thiện Dashboard quản trị.
- Thống kê và quản lý người dùng.
- Monitoring.
- Sao lưu dữ liệu.
- Rà soát bảo mật.
- Kiểm tra tải và độ ổn định.

Phạm vi chi tiết, ngưỡng vận hành và tiêu chí nghiệm thu cần được thống nhất trước khi triển khai.

---

Chỉ xóa một giai đoạn khỏi phần kế hoạch đang hoạt động sau khi hoàn thành và kiểm tra thực tế. Không đánh dấu hoàn thành chỉ dựa trên việc tạo tệp, tạo commit hoặc viết xong mã nguồn.