# Quyết định kiến trúc

## ADR-001 — Modular monolith trước, worker tách riêng khi cần
**Trạng thái:** Đã chọn.  
**Quyết định:** FastAPI modular monolith, tiến trình worker độc lập cho tác vụ nền.  
**Lý do:** Giảm độ phức tạp vận hành ban đầu, vẫn giữ ranh giới module rõ.  
**Hệ quả:** Cần hợp đồng nội bộ và queue để tránh phụ thuộc trực tiếp giữa module.

## ADR-002 — PostgreSQL làm nguồn dữ liệu chuẩn
**Trạng thái:** Đã chọn.  
**Quyết định:** PostgreSQL lưu tài sản, nội dung, nguồn, quyền media, tác vụ và audit. Redis chỉ dùng queue/cache, không là nguồn dữ liệu chuẩn.  
**Hệ quả:** Phải có migration, backup và restore test trước production.

## ADR-003 — Meta adapters tách Profile và Page
**Trạng thái:** Đã chọn.  
**Quyết định:** Hai adapter có capability matrix riêng.  
**Lý do:** Quyền và endpoint của Profile không tương đương Page.  
**Hệ quả:** Mỗi hành động phải khai báo loại tài sản, quyền, điều kiện và bằng chứng.

## ADR-004 — Tắt xuất bản thật theo mặc định
**Trạng thái:** Đã chọn.  
**Quyết định:** Mọi endpoint ghi lên Meta bị vô hiệu hóa cho đến khi có cấu hình hợp lệ, kiểm thử Page thử nghiệm và bật cờ vận hành.  
**Hệ quả:** Có thể phát triển và kiểm thử nội bộ trước khi có token thật.

## ADR-005 — AI không tự thực thi hành động ngoài policy
**Trạng thái:** Đã chọn.  
**Quyết định:** AI chỉ đề xuất/điều phối; Policy Gate quyết định có cho phép tác vụ hay không.  
**Hệ quả:** Cần audit quyết định và phiên bản policy.
