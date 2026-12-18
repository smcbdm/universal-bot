# Universal Bot

Hệ thống điều phối một Facebook Profile chính và tám Facebook Page qua một AI trung tâm. Các tích hợp Meta chỉ sử dụng API, OAuth và Webhooks được Meta công bố và cấp quyền.

## Kiến trúc

- Backend: Python 3.12, FastAPI, SQLAlchemy 2.
- Database: PostgreSQL.
- Queue/cache: Redis.
- Meta integration: Graph API v27.0 qua adapter riêng; Profile và Page không dùng chung giả định quyền.
- Deployment: Docker Compose.

## Chạy môi trường phát triển

1. Sao chép `.env.example` thành `.env`, thay các giá trị bí mật.
2. Chạy `docker compose up --build`.
3. Kiểm tra `http://localhost:8000/health`.

Không đưa access token, app secret hoặc admin key vào Git. Không bật xuất bản thật trước khi cấu hình OAuth, quyền Meta và kiểm thử trên Page thử nghiệm.

Mã nguồn hiện là nền tảng backend ban đầu. Tiến độ và tiêu chí nghiệm thu nằm trong `IMPLEMENTATION_PLAN.md`.
