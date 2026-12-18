# Kiến trúc hệ thống Universal Bot

**Trạng thái:** Thiết kế nền tảng đã chọn; triển khai đang tiếp tục.

## Lựa chọn kiến trúc

Chọn kiến trúc modular monolith ở giai đoạn đầu, tách ranh giới module bằng package và hợp đồng nội bộ. Khi tải tăng, worker có thể tách thành tiến trình độc lập mà không phải thay đổi mô hình nghiệp vụ.

- API/backend: Python 3.12 + FastAPI.
- Dữ liệu giao dịch: PostgreSQL.
- Cache và hàng đợi: Redis; tác vụ dài chạy qua worker riêng.
- Tích hợp ngoài: HTTP clients có timeout, retry có giới hạn và bộ adapter theo nhà cung cấp.
- Meta: Graph API v27.0 tại thời điểm khảo sát; OAuth, Webhooks và Page token. Adapter Profile tách khỏi Page adapter.
- Triển khai: Docker image và Docker Compose cho dev; production triển khai trên máy chủ Linux với reverse proxy TLS, backup và giám sát.
- Dashboard: ứng dụng web riêng gọi API nội bộ; không chứa Meta token.

## Các module nghiệp vụ

1. Identity & Access — tài khoản quản trị, phiên, phân quyền.
2. Meta Connections — OAuth, Page assets, token vault, permission snapshots.
3. Event Intake — xác minh chữ ký Webhook, idempotency, lưu sự kiện.
4. AI Orchestrator — lập kế hoạch tác vụ, điều phối module, lưu trace và giới hạn hành động.
5. Research — tìm kiếm, lấy nội dung nguồn hợp lệ, chuẩn hóa và đánh giá độ tin cậy.
6. Content — biên tập, kiểm tra trùng lặp, phiên bản và phê duyệt.
7. Media Rights — hồ sơ tác giả, giấy phép, điều kiện ghi công, bằng chứng quyền sử dụng.
8. Publishing — lịch, hàng đợi, kiểm tra trước đăng, xuất bản Page qua API.
9. Interaction — chỉ chứa thao tác Meta đã được xác minh và cấp quyền.
10. Analytics & Operations — metrics, audit log, cảnh báo, chi phí và kiểm soát khẩn cấp.

## Nguyên tắc an toàn

- Không lưu token thô trong Git, frontend, log hoặc bảng dữ liệu thông thường.
- Mã hóa token bằng khóa quản lý ngoài ứng dụng; khóa không được commit.
- Mọi thao tác ghi lên Meta đều có idempotency key nội bộ, giới hạn tốc độ, audit log và công tắc tắt.
- Mặc định xuất bản và tương tác thật bị tắt cho đến khi hoàn tất cấu hình và kiểm thử.
- AI không được tự thay đổi quyền, mục tiêu, chính sách hay giới hạn đã cấu hình.
- Mỗi nội dung phải truy ngược được đến nguồn và hồ sơ quyền media.

## Ranh giới tài sản

Profile cá nhân và Page là hai adapter riêng. Chỉ bật chức năng cho tài sản khi có quyền cụ thể và kiểm thử thành công. Không suy rộng khả năng Page sang Profile.

## Sơ đồ thành phần

```text
Dashboard
    |
Internal API
    |
Orchestrator ---- Research ---- Source Registry
    |             Content ----- Media Rights
    |             Publishing -- Meta Page Adapter
    |             Interaction - Verified Actions
    |
PostgreSQL ---- Redis Queue/Cache
    |
Audit / Metrics / Alerts

Meta Webhooks -> Signature Verification -> Event Inbox -> Queue
```

## Điều kiện production

Cần domain HTTPS, máy chủ, secrets, database backup, giám sát, Meta App ID/Secret, quyền App Review và Page access do chủ tài khoản cấp. Không có các thông tin này trong repository.
