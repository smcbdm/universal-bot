# Giai đoạn 1 — Báo cáo rà soát và kế hoạch khắc phục

## Trạng thái

**Chưa nghiệm thu.** Đã rà soát tĩnh các tệp trên nhánh `main`. Chưa thực hiện được build, test, Docker Compose hoặc kiểm tra trên cloud riêng.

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
| Cấu trúc NestJS và TypeScript | Có bộ khung; chưa build được để xác nhận biên dịch. |
| Health endpoint | Có `GET /api/v1/health`; chỉ trả trạng thái API, không kiểm tra phụ thuộc. |
| PostgreSQL | Có image và schema SQL; backend chưa có mã khởi tạo kết nối trong phần mã nguồn đã rà soát. |
| Redis | Có service trong Compose; backend chưa có mã khởi tạo kết nối trong phần mã nguồn đã rà soát. |
| Docker Compose | Đã sửa hostname kết nối nội bộ cho API sang `postgres` và `redis`, đồng thời yêu cầu đặt `POSTGRES_PASSWORD`; chưa chạy được để xác nhận. |
| Database schema | Có schema khởi tạo; chưa chạy trên PostgreSQL thực tế. |
| Authentication / authorization | Chưa thấy module hoặc cơ chế xác thực và phân quyền quản trị trong mã nguồn hiện tại. |
| Dependency lock | Chưa thấy `package-lock.json`; cài đặt chưa được khóa theo lockfile. |
| Kiểm thử tự động | Có script Jest nhưng chưa thấy bộ test được xác nhận; chưa chạy `npm test`. |

## Các vấn đề cần khắc phục

### P1 — Kết nối dịch vụ

**Đã sửa cấu hình, chưa kiểm thử runtime.** Docker Compose hiện ghi đè `DATABASE_URL` và `REDIS_URL` bên trong API container để dùng hostname `postgres` và `redis`. `.env.example` giữ URL `localhost` cho trường hợp chạy API trực tiếp trên máy phát triển. Compose yêu cầu khai báo `POSTGRES_PASSWORD` thay vì âm thầm dùng mật khẩu mặc định. Cần xác nhận bằng `docker compose config` và chạy dịch vụ.

### P2 — Backend chưa xác minh phụ thuộc

Health endpoint hiện chỉ xác nhận tiến trình API phản hồi. Cần bổ sung kiểm tra readiness riêng cho PostgreSQL và Redis sau khi có kết nối thật; không báo hệ thống sẵn sàng khi các phụ thuộc bắt buộc chưa hoạt động.

### P3 — Authentication và phân quyền

Roadmap Giai đoạn 1 yêu cầu hoàn thiện và kiểm tra Authentication cùng phân quyền quản trị. Mã nguồn hiện tại chưa thể hiện phần này. Cần chốt cơ chế xác thực, cách lưu thông tin quản trị và chính sách phân quyền trước khi triển khai, không tự chọn thay người dùng.

### P4 — Tính tái lập khi cài đặt

Cần tạo và commit `package-lock.json`, sau đó chuyển quy trình build/cài đặt container sang `npm ci` để sử dụng dependency đã khóa. Việc này phải được kiểm tra trên môi trường có quyền truy cập npm registry.

### P5 — Kiểm thử và triển khai

Chưa có kết quả build, test, khởi chạy container, áp dụng schema hoặc kiểm tra endpoint thực tế. Các mục này phải được chạy và lưu kết quả sau khi có môi trường phù hợp.

## Kế hoạch khắc phục

1. [Đã sửa, chờ kiểm thử] Chốt cấu hình môi trường cho hai cách chạy: API trong Docker Compose và API chạy trực tiếp trên máy phát triển; sửa `.env.example`, Compose và README tương ứng.
2. Bổ sung lớp cấu hình và kết nối PostgreSQL/Redis; xử lý lỗi khởi tạo và đóng kết nối đúng vòng đời ứng dụng.
3. Tách liveness và readiness; readiness phải xác nhận được PostgreSQL và Redis.
4. Làm rõ với người dùng cơ chế Authentication và phân quyền quản trị, sau đó mới triển khai.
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