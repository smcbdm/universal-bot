# Giai đoạn 1 — Báo cáo rà soát và kế hoạch khắc phục

## Trạng thái

**Đã hoàn tất và kiểm chứng phần nền móng cục bộ; chưa nghiệm thu triển khai cloud.** GitHub Actions chạy thành công `npm ci`, build NestJS, 3 unit tests và Docker Compose smoke test. `package-lock.json` đã được commit. Người dùng chưa chọn nhà cung cấp cloud nên phần triển khai cloud được hoãn.

## Môi trường kiểm tra hiện tại

- Người dùng xác nhận chưa chọn nhà cung cấp cloud; thống nhất hoàn thiện và kiểm thử cục bộ trước.
- GitHub Actions runner: Node.js `24.15.0`, npm `11.12.1`, Docker Engine và Docker Compose.
- Docker smoke test dùng PostgreSQL 17 + pgvector, Redis 7 và API container.
- Chưa triển khai lên máy chủ cloud hoặc kiểm thử trên thiết bị/máy cá nhân của người dùng.

## Kết quả rà soát mã nguồn

| Hạng mục | Kết quả |
|---|---|
| Cấu trúc NestJS và TypeScript | `npm run build` thành công trên GitHub Actions. |
| Health endpoint | Liveness và readiness đã chạy thành công trong Docker Compose smoke test; readiness xác nhận PostgreSQL và Redis. |
| PostgreSQL | Kết nối pool và schema khởi tạo đã chạy thành công trong Docker Compose smoke test. |
| Redis | Kiểm tra PING qua TCP đã thành công trong Docker Compose smoke test; Redis client/queue runtime và BullMQ chưa triển khai. |
| Docker Compose | Build image và khởi chạy API/PostgreSQL/Redis thành công; smoke test readiness, đăng nhập, `/auth/me` và từ chối truy cập không token đều đạt. |
| Database schema | Schema khởi tạo đã được áp dụng thành công trên PostgreSQL 17 trong Docker Compose smoke test. |
| Authentication / authorization | Build thành công; 3/3 unit tests đạt; smoke test xác nhận login, bearer token và chặn endpoint khi thiếu token. Chưa kiểm thử bảo mật độc lập. |
| Dependency lock | `package-lock.json` đã được commit; CI và cả hai stage Docker đều dùng `npm ci`. Lần CI mới nhất xác nhận cài đặt thành công. |
| Kiểm thử tự động | GitHub Actions thành công: 1 test suite, 3/3 tests đạt; Docker Compose smoke test cũng đạt. |

## Các vấn đề cần khắc phục

### P1 — Kết nối dịch vụ

**Đã sửa và kiểm thử runtime.** Docker Compose ghi đè `DATABASE_URL` và `REDIS_URL` bên trong API container để dùng hostname `postgres` và `redis`. `.env.example` giữ URL `localhost` cho trường hợp chạy API trực tiếp trên máy phát triển. Compose yêu cầu khai báo `POSTGRES_PASSWORD`. Docker smoke test xác nhận API kết nối được cả hai dịch vụ.

### P2 — Kiểm tra phụ thuộc

**Đã kiểm thử runtime.** PostgreSQL dùng `pg.Pool`; Redis readiness gửi lệnh `PING` qua TCP. Liveness và readiness đã tách riêng. Redis queue client và BullMQ chưa được triển khai; phần xử lý queue vẫn nằm ngoài phạm vi xác minh hiện tại.

### P3 — Authentication và phân quyền

**Đã build, unit test và smoke test.** Hệ thống tạo một tài khoản owner từ biến môi trường khi khởi động lần đầu; mật khẩu được băm bằng scrypt; đăng nhập trả JWT HS256 có thời hạn một giờ; endpoint `/auth/me` yêu cầu bearer token. Không có đăng ký công khai. Giới hạn 5 lần đăng nhập sai trong 15 phút theo IP hiện lưu trong bộ nhớ tiến trình; giới hạn này mất khi restart và không thay thế rate limiting ở reverse proxy/WAF. Cần rà soát bảo mật độc lập trước khi mở ra Internet.

### P4 — Tính tái lập khi cài đặt

`package-lock.json` đã được commit. CI và Dockerfile dùng `npm ci`; lần chạy mới nhất xác nhận cài đặt tái lập thành công.

### P5 — Kiểm thử và triển khai

Các xung đột peer dependency, cấu hình TypeScript và bộ test ESM đã được xử lý. CI mới nhất chạy thành công `npm ci`, build, 3 unit tests và Docker Compose smoke test. Runtime image cài dependencies production và báo 0 vulnerabilities; cây dependencies phát triển ghi nhận 2 lỗ hổng mức thấp trong lần cài đặt kiểm tra. Chưa có kết quả triển khai cloud.

## Kế hoạch khắc phục

1. [Hoàn thành và kiểm thử] Chốt cấu hình môi trường cho API trong Docker Compose và API chạy trực tiếp trên máy phát triển; cập nhật `.env.example`, Compose và README.
2. [Hoàn thành phần kết nối nền] Bổ sung PostgreSQL pool và kiểm tra Redis PING; Redis queue client/BullMQ chưa triển khai.
3. [Hoàn thành và kiểm thử] Tách liveness/readiness; readiness xác nhận PostgreSQL và Redis.
4. [Hoàn thành bản nền và kiểm thử] Authentication owner-only với email/mật khẩu, scrypt, JWT và giới hạn đăng nhập theo IP trong tiến trình.
5. [Hoàn thành] Tạo và commit lockfile; CI và Dockerfile sử dụng `npm ci`.
6. [Hoàn thành trên GitHub Actions] Build, unit tests, Docker Compose, readiness, schema, đăng nhập và bảo vệ endpoint đã được xác minh.
7. [Đang hoãn] Chưa có cloud provider; triển khai cloud sẽ thực hiện sau khi người dùng chọn nhà cung cấp.
8. Chỉ nghiệm thu Giai đoạn 1 khi các tiêu chí đã thống nhất được kiểm chứng. Sau khi xử lý hết các mục trong báo cáo này, xóa file kế hoạch khắc phục theo `CORE_PRINCIPLES.md`.

## Điều kiện cần để tiếp tục kiểm thử triển khai

- Khi người dùng muốn chạy tại máy cá nhân: cần Node.js `22.22.3+` hoặc Docker Engine cùng Docker Compose.
- Tạo `.env` từ `.env.example`, đặt `POSTGRES_PASSWORD`, `ADMIN_EMAIL`, `ADMIN_PASSWORD` (tối thiểu 12 ký tự) và `JWT_SECRET` (tối thiểu 32 ký tự). Không gửi các giá trị bí mật vào hội thoại hoặc commit `.env`.
- Chọn nhà cung cấp cloud trước khi thực hiện bước triển khai cloud.

## Giới hạn của báo cáo

Kết quả runtime được xác minh trong GitHub Actions runner bằng Docker Compose; không đồng nghĩa đã cài trên máy cá nhân của người dùng hoặc triển khai lên cloud. Cloud deployment vẫn chưa thực hiện.