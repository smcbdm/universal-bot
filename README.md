# Universal Bot

Universal Bot điều phối một Facebook Profile chính và tám Facebook Page thông qua một hệ thống AI trung tâm.

## Mô hình vận hành

- Profile chính tiếp tục do chủ tài khoản đăng bài; User feed Webhooks có thể ghi nhận bài viết khi app được cài/ủy quyền và có `user_posts`.
- User Feed API không hỗ trợ tạo bài; hệ thống không tự đăng lên Profile.
- Tám Page có thể được kết nối riêng, kiểm tra quyền và quản lý trạng thái.
- AI trung tâm tiếp nhận tác vụ nghiên cứu, lưu nguồn, tạo bản thảo có bản đồ chứng cứ và chuyển nội dung qua các cổng kiểm tra. Mỗi Page có cấu hình biên tập và lịch nghiên cứu riêng; AI tạo bản thảo theo vai trò Page, tự đăng chỉ áp dụng với nội dung đã phê duyệt.
- Page publishing hỗ trợ bài văn bản và một ảnh đơn có hồ sơ quyền hợp lệ; yêu cầu Page token, Page task phù hợp, nội dung được phê duyệt và các lớp khóa an toàn đã bật.
- Page feed Webhooks hỗ trợ theo dõi bài đăng. Hệ thống có luồng bình luận Page-to-Page có điều kiện, giới hạn tần suất và khóa độc lập; reaction tự động không được bật.
- Có lịch xuất bản nội bộ, idempotency, chống đăng trùng và trạng thái `uncertain` khi không rõ kết quả API.

## Stack

- Python 3.12, FastAPI, SQLAlchemy 2, Alembic.
- PostgreSQL làm nguồn dữ liệu chuẩn.
- Redis Streams và worker riêng cho tác vụ nền.
- Dashboard HTML/CSS/JS được phục vụ cùng backend.
- Meta Graph API qua adapter riêng; token được mã hóa bằng Fernet.
- Search provider chạy nội bộ qua SearXNG Search API.
- Caddy cung cấp HTTPS tự động trong cấu hình production.
- AI provider cấu hình qua endpoint tương thích Chat Completions.

## Môi trường phát triển

1. Sao chép `.env.example` thành `.env`.
2. Tạo các khóa bí mật riêng; tạo Fernet key bằng `python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`.
3. Cập nhật `POSTGRES_PASSWORD` và đồng bộ giá trị đó trong `DATABASE_URL`.
4. Chạy `docker compose up --build -d`.
5. Mở `http://localhost:8000` và kiểm tra `/health`.

API tự chạy Alembic migrations trước khi phục vụ request. Worker chạy riêng và lấy tác vụ từ Redis Streams.

## Tài liệu điều hành

- [Nguyên tắc cốt lõi](CORE_PRINCIPLES.md)
- [Kế hoạch triển khai 11 giai đoạn](IMPLEMENTATION_PLAN.md)
- [Lộ trình tổng quan](ROADMAP.md)
- [Đặc tả yêu cầu](docs/specs/SYSTEM_REQUIREMENTS.md)
- [Kiến trúc hệ thống](docs/architecture/SYSTEM_ARCHITECTURE.md)
- [Luồng dữ liệu](docs/architecture/DATA_FLOWS.md)
- [Research và AI](docs/architecture/RESEARCH_AND_AI.md)
- [Publishing và safety](docs/architecture/PUBLISHING_AND_SAFETY.md)
- [Triển khai](docs/operations/DEPLOYMENT.md)
- [Thiết lập Meta App](docs/operations/META_APP_SETUP.md)
- [SearXNG](docs/operations/SEARXNG.md)
- [Ma trận khả năng Meta](docs/research/META_CAPABILITY_MATRIX.md)

## Trạng thái

Các module nền tảng, OAuth, quản lý Page, User/Page Webhooks, Research provider, AI draft provider, quyền media, hàng đợi, lịch đăng, Page publishing adapter, Page-to-Page comment adapter, Page Insights, Dashboard, analytics và emergency stop đã có mã nguồn ban đầu. CI đã chạy thành công ở bước compile Python, kiểm tra JavaScript, xác thực hai cấu hình Compose và chạy test suite. Các module chưa được nghiệm thu production; vẫn cần cấu hình dịch vụ ngoài, thử nghiệm với Meta App/Page thật, kiểm tra quyền và hoàn thiện các phần còn lại.

Mặc định automation và publishing đều tắt. Không đưa App Secret, access token, API key hoặc file `.env` lên Git.
