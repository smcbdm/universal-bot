# Universal Bot

Universal Bot điều phối một Facebook Profile chính và tám Facebook Page thông qua một hệ thống AI trung tâm.

## Mô hình vận hành

- Profile chính tiếp tục do chủ tài khoản đăng bài; hệ thống chỉ xử lý dữ liệu Profile trong giới hạn API/Webhook được Meta cấp.
- Tám Page có thể được kết nối riêng, kiểm tra quyền và quản lý trạng thái.
- AI trung tâm tiếp nhận tác vụ nghiên cứu, lưu nguồn, tạo bản thảo có bản đồ chứng cứ và chuyển nội dung qua các cổng kiểm tra.
- Page publishing chỉ được phép với Page token hợp lệ, Page task phù hợp, nội dung được phê duyệt và các lớp khóa an toàn đã bật.
- Tương tác tự động chỉ được triển khai khi từng thao tác đã có căn cứ API và quyền cụ thể. Reaction tự động không được bật.

## Stack

- Python 3.12, FastAPI, SQLAlchemy 2, Alembic.
- PostgreSQL làm nguồn dữ liệu chuẩn.
- Redis Streams và worker riêng cho tác vụ nền.
- Dashboard HTML/CSS/JS được phục vụ cùng backend.
- Meta Graph API qua adapter riêng; token được mã hóa bằng Fernet.
- Search provider chạy nội bộ qua SearXNG Search API.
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

Các module nền tảng, OAuth, quản lý Page, Research provider, AI draft provider, quyền media, hàng đợi, publishing adapter và emergency stop đã có mã nguồn ban đầu. Chúng chưa được nghiệm thu production. Cần cấu hình dịch vụ ngoài, chạy CI, kiểm thử với Meta App/Page thử nghiệm và hoàn thiện các module còn lại trước khi coi sản phẩm là hoàn tất.

Mặc định automation và publishing đều tắt. Không đưa App Secret, access token, API key hoặc file `.env` lên Git.
