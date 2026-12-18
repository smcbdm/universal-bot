# Triển khai Universal Bot

## Môi trường

Yêu cầu Docker Engine và Docker Compose plugin. Máy chủ production cần Linux, domain HTTPS, reverse proxy, firewall, backup PostgreSQL và giám sát container.

## Cấu hình bí mật

Sao chép `.env.example` thành `.env`. Tạo các giá trị ngẫu nhiên riêng cho `APP_SECRET_KEY`, `ADMIN_API_KEY`, `META_WEBHOOK_VERIFY_TOKEN`, `POSTGRES_PASSWORD`. Tạo khóa Fernet bằng:

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Gán kết quả cho `META_ACCESS_TOKEN_ENCRYPTION_KEY`. Thay mật khẩu trong cả `POSTGRES_PASSWORD` và `DATABASE_URL`; không dùng lại mật khẩu mẫu.

Không commit `.env`. Không gửi token hoặc App Secret qua issue/commit.

## Khởi chạy môi trường phát triển

```bash
docker compose up --build -d
docker compose ps
docker compose logs -f api worker
```

API container chạy Alembic migration trước khi mở cổng 8000. Worker chỉ khởi động sau khi API health check thành công. Kiểm tra `GET /health`.

## Meta OAuth

1. Tạo ứng dụng Meta dành cho use case quản lý Page.
2. Cấu hình Facebook Login và URL callback chính xác: `https://<domain>/api/v1/meta/oauth/callback`.
3. Gán App ID, App Secret, redirect URI và verify token trong `.env`.
4. Chỉ yêu cầu các quyền thực sự cần; việc sử dụng quyền với tài sản ngoài vai trò app có thể cần App Review/Advanced Access.
5. Mở Dashboard, nhập `ADMIN_API_KEY`, chọn Kết nối Facebook và cấp quyền.
6. Kiểm tra danh sách Page, token, quyền và Page tasks. Page mới được lưu ở trạng thái tắt.
7. Chỉ bật Page sau khi kiểm tra token và quyền; Profile không được bật tự động hóa.

## Search provider

Docker Compose đã khởi chạy SearXNG nội bộ; `SEARCH_BASE_URL` mặc định trỏ tới service này. `searxng/settings.yml` bật JSON output. Thay `SEARXNG_SECRET` bằng giá trị ngẫu nhiên riêng. Không công khai cổng SearXNG ra Internet.

## AI provider

Cấu hình `AI_BASE_URL`, `AI_API_KEY` và `AI_MODEL` cho dịch vụ tương thích Chat Completions. API key chỉ lưu ở biến môi trường của server. Nếu chưa cấu hình, tác vụ tạo bản thảo sẽ bị chặn rõ ràng.

## Bật tự động hóa

Mặc định `GLOBAL_AUTOMATION_ENABLED=false` và `PUBLISHING_ENABLED=false`. Chỉ thay đổi sau khi:
- App Meta đã được cấu hình và quyền được cấp.
- Đã kiểm tra Page token, Page task và quyền.
- Đã kiểm thử bản nháp, nguồn, quyền media và approval.
- Đã xác minh backup/restore, logs và emergency stop.

Bật cờ server rồi khởi động lại container; sau đó dùng API quản trị để resume và bật automation/publishing. Emergency stop trong Dashboard tắt ngay các cờ runtime. Cờ server vẫn là lớp khóa độc lập.

## Backup và cập nhật

Backup PostgreSQL định kỳ, mã hóa bản backup và kiểm tra khôi phục. Trước khi cập nhật image, đọc migration mới và tạo backup. Không chạy nhiều bản API cùng migration song song nếu chưa có quy trình migration lock.

## Production với HTTPS

1. Trỏ bản ghi DNS của `DOMAIN` về máy chủ.
2. Mở cổng TCP 80/443 và UDP 443 nếu dùng HTTP/3.
3. Đặt `DOMAIN` và `CORS_ORIGINS=https://<domain>` trong `.env`; đặt `META_REDIRECT_URI=https://<domain>/api/v1/meta/oauth/callback`.
4. Chạy:

```bash
docker compose -f docker-compose.yml -f docker-compose.production.yml up --build -d
```

Caddy tự cấp và gia hạn chứng chỉ TLS. API không còn public port 8000 trong cấu hình production override. Dữ liệu chứng chỉ nằm trong Docker volumes.

## Backup

Tạo backup bằng `sh scripts/backup-postgres.sh`. Phục hồi bằng `sh scripts/restore-postgres.sh backups/<file>.dump`; thao tác restore yêu cầu xác nhận và thay thế dữ liệu hiện tại. Lưu backup ở nơi riêng, mã hóa và kiểm tra phục hồi định kỳ.
