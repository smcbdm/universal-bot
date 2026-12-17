# Giai đoạn 1 — Báo cáo rà soát và kế hoạch khắc phục

## Trạng thái

**Chưa nghiệm thu toàn bộ Giai đoạn 1.** GitHub Actions đã xác nhận cài dependencies, build NestJS, 3 unit tests và Docker Compose smoke test thành công. Chưa có cloud provider; triển khai cloud được hoãn theo lựa chọn kiểm thử cục bộ trước. Lockfile vẫn cần được tạo và commit.

## Môi trường kiểm tra hiện tại

- Người dùng xác nhận chưa chọn nhà cung cấp cloud; thống nhất hoàn thiện và kiểm thử cục bộ trước.
- Node.js: `v22.16.0` — có sẵn trong môi trường trợ lý.
- npm: `10.9.0` — có sẵn trong môi trường trợ lý.
- Docker Engine / Docker Compose: không có trong môi trường trợ lý.
- Thử clone repository qua HTTPS: thất bại vì môi trường trợ lý không phân giải được `github.com`.
- Chưa có máy chủ cloud; triển khai cloud không thuộc phạm vi kiểm thử hiện tại.

## Kết quả rà soát mã nguồn

| Hạng mục | Kết quả |
|---|---|
| Cấu trúc NestJS và TypeScript | `npm run build` thành công trên GitHub Actions. |
| Health endpoint | Liveness và readiness đã chạy thành công trong Docker Compose smoke test; readiness xác nhận PostgreSQL và Redis. |
| PostgreSQL | Kết nối pool và schema khởi tạo đã chạy thành công trong Docker Compose smoke test. |
| Redis | Kiểm tra PING qua TCP đã thành công trong Docker Compose smoke test; Redis client/queue runtime và BullMQ chưa triển khai. |
| Docker Compose | Build image và khởi chạy API/PostgreSQL/Redis thành công; smoke test readiness, đăng nhập, `/auth/me` và từ chối truy cập không token đều đạt. |
| Database schema | Có schema khởi tạo; chưa chạy trên PostgreSQL thực tế. |
| Authentication / authorization | Build thành công; 3/3 unit tests đạt; smoke test xác nhận login, bearer token và chặn endpoint khi thiếu token. Chưa kiểm thử bảo mật độc lập. |
| Dependency lock | `package-lock.json` đã được tạo và commit tự động sau khi CI thành công; Dockerfile và CI đang chuyển sang `npm ci`. |
| Kiểm thử tự động | Đã thêm Vitest config, 3 unit tests cho Authentication và GitHub Actions CI; workflow chưa có kết quả chạy xác nhận. |

## Các vấn đề cần khắc phục

### P1 — Kết nối dịch vụ

**Đã sửa cấu hình, chưa kiểm thử runtime.** Docker Compose hiện ghi đè `DATABASE_URL` và `REDIS_URL` bên trong API container để dùng hostname `postgres` và `redis`. `.env.example` giữ URL `localhost` cho trường hợp chạy API trực tiếp trên máy phát triển. Compose yêu cầu khai báo `POSTGRES_PASSWORD` thay vì âm thầm dùng mật khẩu mặc định. Cần xác nhận bằng `docker compose config` và chạy dịch vụ.

### P2 — Kiểm tra phụ thuộc

**Đã bổ sung mã, chờ kiểm thử runtime.** PostgreSQL dùng `pg.Pool`; Redis readiness gửi lệnh `PING` qua TCP. Liveness và readiness đã tách riêng. Redis queue client và BullMQ chưa được triển khai; phần đó thuộc phạm vi tích hợp queue, không được coi là đã hoàn tất.

### P3 — Authentication và phân quyền

**Đã bổ sung phiên bản nền, chờ build/test và kiểm thử bảo mật.** Hệ thống tạo một tài khoản owner từ biến môi trường khi khởi động lần đầu; mật khẩu được băm bằng scrypt; đăng nhập trả JWT HS256 có thời hạn một giờ; endpoint `/auth/me` yêu cầu bearer token. Không có đăng ký công khai. Đã thêm giới hạn 5 lần đăng nhập sai trong 15 phút theo IP trong bộ nhớ tiến trình; giới hạn này mất khi restart và không dùng thay thế rate limiting ở reverse proxy/WAF. Cần kiểm thử và rà soát bảo mật trước khi dùng trên môi trường công khai.

### P4 — Tính tái lập khi cài đặt

CI đã được cấu hình tạo và commit `package-lock.json` sau khi kiểm thử thành công. Sau khi lockfile xuất hiện, cần chuyển Dockerfile và CI sang `npm ci` để cài đặt tái lập.

### P5 — Kiểm thử và triển khai

CI lần đầu đã xác nhận xung đột peer dependency giữa `@nestjs/config@4` và NestJS 12. Sau khi nâng `@nestjs/config` lên 12.x và Joi lên 18, cài đặt dependencies đã thành công. Build đã thành công sau khi sửa cấu hình TypeScript 6 và kiểu dữ liệu. Jest không nạp được các package ESM của NestJS 12 nên đã chuyển sang Vitest. Lần build kế tiếp phát hiện cấu hình build TypeScript cần loại `vitest.config.ts` khỏi phạm vi biên dịch; đang sửa. Các mục này phải được chạy và lưu kết quả sau khi có môi trường phù hợp.

## Kế hoạch khắc phục

1. [Đã sửa, chờ kiểm thử] Chốt cấu hình môi trường cho hai cách chạy: API trong Docker Compose và API chạy trực tiếp trên máy phát triển; sửa `.env.example`, Compose và README tương ứng.
2. Bổ sung lớp cấu hình và kết nối PostgreSQL/Redis; xử lý lỗi khởi tạo và đóng kết nối đúng vòng đời ứng dụng.
3. Tách liveness và readiness; readiness phải xác nhận được PostgreSQL và Redis.
4. [Đã có bản triển khai ban đầu, chờ kiểm thử] Authentication owner-only với email/mật khẩu, scrypt, JWT và giới hạn đăng nhập theo IP trong tiến trình; kiểm tra cấu hình bí mật trước khi khởi động.
5. Tạo lockfile, chuyển Docker build sang cài đặt tái lập và rà soát cấu hình bảo mật.
6. Chạy build, test, Docker Compose, kiểm tra health/readiness, xác minh schema và kiểm tra việc không đưa secret vào Git.
7. Chạy thử trên cloud riêng, ghi lại kết quả và các giới hạn còn tồn tại.
8. Chỉ nghiệm thu Giai đoạn 1 khi các tiêu chí đã thống nhất được kiểm chứng. Sau khi xử lý hết các mục trong báo cáo này, xóa file kế hoạch khắc phục theo `CORE_PRINCIPLES.md`.

## Điều kiện cần để tiếp tục kiểm thử triển khai

- Môi trường có thể truy cập GitHub và npm registry.
- Docker Engine cùng Docker Compose plugin.
- Cloud chưa cần thiết ở giai đoạn kiểm thử cục bộ. Không gửi mật khẩu, private key hoặc token trực tiếp trong hội thoại hay repository.
- Xác nhận cơ chế Authentication và phân quyền quản trị mong muốn.

## Giới hạn của báo cáo

Báo cáo này dựa trên nội dung tệp đọc được từ GitHub và kiểm tra môi trường thực thi hiện có. Đây không phải kết quả kiểm thử runtime. Không có kết luận nào ở đây khẳng định dịch vụ đã chạy, schema đã áp dụng thành công hoặc cloud đã triển khai.