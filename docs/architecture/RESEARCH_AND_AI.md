# Research Engine và AI trung tâm

## Nghiên cứu

Research provider hiện hỗ trợ SearXNG Search API qua `SEARCH_BASE_URL`. Provider chỉ nhận endpoint cấu hình bởi quản trị viên, giới hạn truy vấn và số kết quả, chỉ nhận URL HTTPS từ kết quả và không tự truy cập URL do nguồn trả về trong giai đoạn này.

Mỗi kết quả được lưu với URL chuẩn hóa, tiêu đề, nhà xuất bản, trích đoạn và truy vấn đã tạo ra kết quả. Kết quả tìm kiếm luôn ở trạng thái `unverified`; thứ hạng tìm kiếm không phải bằng chứng xác thực.

Quản trị viên phải kiểm tra nguồn gốc, nguồn sơ cấp, nguồn đối chiếu và mâu thuẫn trước khi đánh dấu `corroborated`. Bản thảo chỉ được đưa qua cổng phê duyệt khi các nguồn được đánh dấu phù hợp.

## AI trung tâm

AI provider dùng endpoint tương thích Chat Completions có thể cấu hình. AI chỉ tạo bản thảo và bản đồ chứng cứ; không có quyền trực tiếp gọi Meta API. Kết quả phải đúng JSON schema và mọi claim trong `evidence_map` phải tham chiếu source ID đã cung cấp.

Tiêu đề, nội dung và trích đoạn từ Internet được coi là dữ liệu không đáng tin cậy. Chúng không được phép thay đổi chỉ dẫn hệ thống hoặc quyền công cụ.

## Chuỗi trạng thái nội dung

`draft → ready_for_review → approved`

- `draft`: AI tạo bản thảo; chưa đủ điều kiện đăng.
- `ready_for_review`: kiểm tra nguồn và quyền media đạt điều kiện tự động.
- `approved`: quản trị viên phê duyệt rõ ràng.
- Chỉ nội dung `approved` mới có thể được đưa vào hàng đợi xuất bản, và vẫn phải vượt qua policy gate tại worker.

## Quyền hình ảnh

Mọi media record mặc định chưa được phê duyệt. Quản trị viên phải lưu license hoặc chứng cứ cho phép sử dụng và xác nhận attribution. Việc có URL công khai không được coi là giấy phép.


## Tài liệu provider
- SearXNG Search API: https://docs.searxng.org/dev/search_api.html

## Chiến lược biên tập theo Page

Mỗi Page có cấu hình riêng: vai trò biên tập, đối tượng độc giả, chủ đề, từ khóa, giọng điệu, chủ đề cần tránh và chu kỳ nghiên cứu/đăng. Không tự gán chủ đề mặc định. Lịch nghiên cứu chỉ chạy khi Page đã được kết nối, bật và có ít nhất một chủ đề.

Khi nghiên cứu định kỳ hoàn tất, hệ thống có thể tự tạo bản thảo AI gắn với Page đích. Bản thảo vẫn ở trạng thái `draft`; nguồn phải được kiểm chứng và nội dung phải được phê duyệt trước khi xuất bản.

Nếu bật `auto_publish`, scheduler chỉ chọn nội dung đã phê duyệt, gắn đúng Page đích và chưa từng được xuất bản. Cờ server, runtime control, emergency stop và Page policy vẫn được áp dụng.
