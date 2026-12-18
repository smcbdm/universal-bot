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
- Kênh: Facebook בלבד thông qua Meta Platform. Một tài khoản Facebook chính kết nối OAuth để quản lý nhiều Facebook Page. Page là đối tượng trực tiếp nhận sự kiện và thực hiện hành động; tài khoản Facebook cá nhân không phải hộp thư bot.
- Phạm vi mỗi Page: Messenger, bình luận, bài viết và các thao tác quản trị Page mà API Meta công khai, tài khoản được cấp quyền và Meta phê duyệt. Không đồng nghĩa với toàn bộ chức năng trong giao diện Facebook.
- Không tự động hóa inbox cá nhân, không dùng mật khẩu Facebook, scraping hoặc private API.
- Hạ tầng: cloud riêng.
- AI: mô hình hybrid, kết hợp API AI bên ngoài và mô hình AI cục bộ.
- Công nghệ nền tảng đã chọn: Node.js, TypeScript, NestJS 12, PostgreSQL + pgvector, Redis + BullMQ, Docker. Dashboard dự kiến dùng HTML/CSS/JS hoặc React; lựa chọn triển khai cụ thể cần được chốt khi bước vào phần dashboard.
- Kiến trúc: Channel Gateway; backend modules gồm Authentication, Conversation, AI Orchestrator, Workflow Engine, Memory Manager, Tool Manager, Notification và Audit/Security; lớp Cloud AI và Local AI; PostgreSQL và Redis.
- Luồng xử lý AI đi qua AI Orchestrator; không để hai mô hình tự trả lời song song. Rule Engine được ưu tiên đối với các quy tắc bắt buộc.
- Tool actions phải có phân quyền và audit; tác vụ nhạy cảm cần xác nhận.
- Dữ liệu, token, cấu hình, workflow và lịch sử được cô lập theo Page; không tự động hợp nhất danh tính người dùng giữa các Page.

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

### Giai đoạn 4 — Facebook Page Platform

Phạm vi đã thống nhất:
- Meta OAuth: kết nối một tài khoản Facebook chính, lấy danh sách Page, kiểm tra Page tasks và quản lý vòng đời token.
- Multi-Page Registry: kết nối, đồng bộ, tạm ngưng và gỡ Page; lưu quyền và webhook riêng từng Page.
- Webhook Gateway: xác minh, tiếp nhận, chống trùng lặp và đưa sự kiện vào hàng đợi.
- Messenger: nhận, phân loại, quản lý và phản hồi hội thoại Page.
- Bình luận: đọc, phản hồi, ẩn hoặc xóa khi endpoint và quyền cho phép.
- Bài viết: đọc, tạo, cập nhật, xóa và quản lý lịch đăng nếu API hỗ trợ.
- Quản trị Page: thông tin, trạng thái và tác vụ quản trị có endpoint công khai; không giả định mọi chức năng trên giao diện Facebook đều có API.
- Cô lập dữ liệu, token, cấu hình và lịch sử theo Page; tích hợp với AI, workflow, audit và dashboard.

Các quyền dự kiến tùy use case: pages_show_list, pages_manage_metadata, pages_read_engagement, pages_read_user_content, pages_messaging, pages_manage_posts, pages_manage_engagement. Page access token phải do người có Page task phù hợp cấp. App Review/Advanced Access có thể cần thiết. Tất cả hành động phải tuân thủ chính sách Meta, giới hạn API và điều kiện nhắn tin tại thời điểm triển khai.

### Giai đoạn 5 — Hoàn thiện và vận hành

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