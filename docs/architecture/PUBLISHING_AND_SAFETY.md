# Publishing Engine và kiểm soát an toàn

## Phạm vi hiện tại

Publishing adapter hiện triển khai bài viết văn bản qua Page Feed edge và bài đơn ảnh qua Page Photos edge. Ảnh phải có MediaRights record được phê duyệt; nhiều ảnh trong một bài, story và video chưa được bật.

Interaction adapter hiện hỗ trợ bình luận Page-to-Page có điều kiện qua Object Comments edge. Không tự động thả reaction. Luồng bình luận yêu cầu Page nguồn và Page đích cùng được kết nối bởi tài khoản được ủy quyền, Page nguồn và Page đích đều có MODERATE task, Page token nguồn có `pages_manage_engagement`, và thử nghiệm thành công trên cặp Page thật.

Yêu cầu của Meta đối với Page Feed publishing gồm Page access token, quyền `pages_manage_posts`, `pages_read_engagement`, `pages_show_list` và Page task `CREATE_CONTENT`. Mỗi Page phải được kiểm tra độc lập.

## Các lớp khóa

1. `GLOBAL_AUTOMATION_ENABLED` — cờ server, mặc định false.
2. `PUBLISHING_ENABLED` — cờ server, mặc định false.
3. `system_controls.emergency_stop` — mặc định true.
4. `system_controls.automation_enabled` và `publishing_enabled` — mặc định false.
5. Asset Page phải được kích hoạt sau khi kiểm tra token và task.
6. Nội dung phải ở trạng thái approved.
7. Tương tác phải vượt qua interaction policy, quyền và giới hạn tần suất.
7. Nguồn phải corroborated; media rights phải approved.

## Chống đăng trùng

Mỗi cặp Page/nội dung có idempotency key duy nhất. Trước khi gửi request, publication record được ghi trạng thái `submitting`. Nếu kết quả mạng không rõ, trạng thái chuyển `uncertain`; worker không gửi lại tự động vì có thể tạo bài trùng. Cần đối chiếu Page feed trước khi xử lý thủ công.

## Dừng khẩn cấp

Emergency stop tắt automation, publishing và interaction flags trong database. Server flags vẫn là khóa độc lập. Emergency stop không thể thu hồi request đã gửi đến Meta trước thời điểm dừng.


## Tài liệu chính thức
- Page Feed publishing: https://developers.facebook.com/docs/graph-api/reference/page/feed/
- Page Photos publishing: https://developers.facebook.com/docs/graph-api/reference/page/photos/
