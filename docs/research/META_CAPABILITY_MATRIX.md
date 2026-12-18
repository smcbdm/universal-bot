# Ma trận khả năng tích hợp Meta — Universal Bot

**Ngày khảo sát:** 2026-12-19  
**Phạm vi:** 01 Facebook Profile chính, 08 Facebook Page.  
**Nguồn:** Tài liệu Meta for Developers; các trang Graph API được tra cứu hiển thị phiên bản v27.0 tại thời điểm khảo sát.  
**Trạng thái tài liệu:** Kết quả khảo sát tài liệu công khai, chưa thay thế kiểm thử trên ứng dụng Meta và tài sản thật.

## 1. Quy ước kết luận

- **ĐƯỢC HỖ TRỢ:** Tài liệu chính thức mô tả endpoint hoặc cơ chế phù hợp với thao tác.
- **CÓ ĐIỀU KIỆN:** Có cơ chế chính thức nhưng phụ thuộc quyền, vai trò, loại tài sản, trạng thái ứng dụng hoặc sự đồng ý của chủ dữ liệu.
- **KHÔNG ĐƯỢC HỖ TRỢ:** Tài liệu chính thức nêu rõ thao tác không được hỗ trợ trên endpoint đang xét.
- **CHƯA ĐỦ CĂN CỨ:** Chưa tìm thấy tài liệu chính thức đủ để kết luận thao tác cụ thể; không triển khai dựa trên suy đoán.

## 2. Ma trận theo loại tài sản

| Nghiệp vụ | Facebook Profile chính | Facebook Page | Kết luận triển khai |
|---|---|---|---|
| Đọc bài viết | **CÓ ĐIỀU KIỆN.** `GET /{user-id}/posts` yêu cầu User access token và `user_posts`; endpoint chỉ trả bài do app user tạo trên Timeline và bài người đó được gắn thẻ. | **CÓ ĐIỀU KIỆN.** `GET /{page-id}/feed`; cần Page task phù hợp và `pages_read_engagement`, `pages_read_user_content`. Đọc Page không quản lý cần Page Public Content Access. | Tạo adapter riêng Profile/Page; không coi Profile feed là nguồn đọc không giới hạn. |
| Nhận biết bài viết mới | **CÓ ĐIỀU KIỆN.** User Webhooks có trường `feed`; sự kiện chỉ đến khi app có quyền tương ứng và chủ dữ liệu cấp quyền. | **CÓ ĐIỀU KIỆN.** Page Webhooks có trường `feed`; Page phải cài app và đăng ký trường sự kiện, quyền tương ứng phải được cấp. | Webhook là phương thức ưu tiên; phải lưu sự kiện và xử lý idempotent. |
| Đọc story (Facebook Stories) | **CHƯA ĐỦ CĂN CỨ.** Tài liệu User Posts và User Webhooks đã kiểm tra không xác nhận khả năng đọc nội dung Facebook Stories theo yêu cầu dự án. | **CHƯA ĐỦ CĂN CỨ.** Chưa xác minh được endpoint hiện hành cho phép đọc story của Page khác hoặc toàn bộ story cần theo dõi. | Không đưa tính năng đọc story vào cam kết sản phẩm cho đến khi có tài liệu endpoint và quyền cụ thể. |
| Đăng bài viết | **KHÔNG ĐƯỢC HỖ TRỢ qua User Posts edge.** Tài liệu `/{user-id}/posts` ghi rõ Creating không được hỗ trợ. | **CÓ ĐIỀU KIỆN.** `POST /{page-id}/feed`; Page access token, Page task `CREATE_CONTENT`, `pages_manage_posts`, `pages_read_engagement`, `pages_show_list`. | Tự động xuất bản triển khai cho Page; Profile tiếp tục đăng thủ công trừ khi có cơ chế chính thức khác được xác minh. |
| Đăng ảnh lên Page | Không áp dụng cho Profile trong phạm vi endpoint đã xác minh. | **CÓ ĐIỀU KIỆN.** `POST /{page-id}/photos`; cần Page access token, `CREATE_CONTENT`, `pages_read_engagement`, `pages_manage_posts`, `pages_show_list`. | Có thể dùng cho pipeline xuất bản ảnh sau khi kiểm tra quyền sử dụng ảnh. |
| Đăng story | **CHƯA ĐỦ CĂN CỨ.** | **CHƯA ĐỦ CĂN CỨ.** | Tách story khỏi xuất bản feed; không dùng endpoint đăng bài thường để tuyên bố có thể đăng story. |
| Đọc reaction | **CÓ ĐIỀU KIỆN.** Phụ thuộc loại object, token và quyền được cấp. | **CÓ ĐIỀU KIỆN.** Có endpoint đọc reactions; có thể yêu cầu Page Public Content Access tùy object. | Chỉ dùng để phân tích khi quyền cho phép. |
| Tạo reaction | **KHÔNG ĐƯỢC HỖ TRỢ qua Post Reactions edge.** Tài liệu ghi Creating/Updating không được hỗ trợ. | **KHÔNG ĐƯỢC HỖ TRỢ qua Post Reactions edge.** | Loại bỏ tự động thả reaction khỏi thiết kế API. Không dùng browser automation hoặc private API thay thế. |
| Đọc bình luận Page post | Không kết luận cho Profile từ tài liệu Page. | **CÓ ĐIỀU KIỆN.** Có endpoint đọc comments của Page post; quyền và Page task phụ thuộc trường dữ liệu. | Có thể xây dựng luồng đọc bình luận cho Page đã cấp quyền. |
| Tạo bình luận Page-to-Page | **CHƯA ĐỦ CĂN CỨ** trong vai trò Profile. | **CHƯA ĐỦ CĂN CỨ** cho trường hợp Page A đăng bình luận lên bài Page B. Tài liệu Page Post Comments được tra cứu mô tả đọc và ghi rõ endpoint đó không hỗ trợ Creating. | Không tự động bình luận chéo cho đến khi xác minh được endpoint tạo comment phù hợp với chính xác loại token và đối tượng. |
| Messenger | Không áp dụng cho Profile cá nhân như một Page sender. | **CÓ ĐIỀU KIỆN.** Messenger Send API dùng Page access token và yêu cầu người nhận đã cho phép/khởi tạo hội thoại; phải tuân thủ chính sách cửa sổ nhắn tin và loại thông điệp. | Có thể thiết kế module Messenger riêng; không dùng để gửi tin nhắn hàng loạt tùy ý. |
| Đọc Page Insights | Không áp dụng cho Profile cá nhân trong mô hình hiện tại. | **CÓ ĐIỀU KIỆN.** Page access token, `read_insights`, `pages_read_engagement` và Page task `ANALYZE`. Dữ liệu Insights chỉ có cho Page đạt ngưỡng tối thiểu 100 likes; phần lớn metrics cập nhật mỗi 24 giờ, truy vấn since/until tối đa 90 ngày. | Dashboard hiện đọc `page_post_engagements` và `page_impressions` trong 30 ngày; không dùng metrics đã deprecated. |

## 3. Kết luận kiến trúc

### 3.1. Phần có thể triển khai trên cơ sở tài liệu hiện có

1. Kết nối và quản lý tám Page thông qua OAuth, Page access token và quyền thực tế.
2. Đọc feed của Page được quản lý; nhận sự kiện feed qua Page Webhooks.
3. Đăng bài văn bản và ảnh lên Page qua Graph API.
4. Đọc bình luận/reaction trong phạm vi quyền và loại object cho phép.
5. Tích hợp Messenger theo điều kiện người dùng chủ động khởi tạo hoặc cho phép hội thoại.

### 3.2. Phần phải giới hạn hoặc loại khỏi tự động hóa

1. Không thiết kế tự động đăng bài lên Profile cá nhân qua `/{user-id}/posts`; tài liệu ghi endpoint này không hỗ trợ tạo bài.
2. Không thiết kế tự động tạo reaction qua Post Reactions edge; tài liệu ghi rõ không hỗ trợ Creating/Updating.
3. Chưa cam kết đọc/đăng Facebook Stories.
4. Chưa cam kết Page A có thể bình luận hoặc tương tác trên bài Page B chỉ vì Page Feed và Comments có API đọc.
5. Không dùng scraping, private API, giả lập đăng nhập hoặc browser automation để thay thế chức năng Meta không cung cấp.

### 3.3. Điều chỉnh luồng vận hành

- **Profile → AI → Page:** chỉ tự động nhận nội dung Profile trong phạm vi User Posts/User Webhooks được cấp quyền và thử nghiệm thành công. Với nội dung Profile không truy cập được, giữ luồng đăng thủ công hoặc chờ phương án hợp lệ được xác minh; không thu thập bằng scraping.
- **Internet → AI → Page:** tiếp tục là luồng tự động hóa chính; nội dung phải qua kiểm chứng, kiểm tra bản quyền hình ảnh, kiểm soát trùng lặp và điều kiện xuất bản.
- **Page ↔ Page:** có thể theo dõi feed của Page được cấp quyền; thao tác tạo reaction bị loại. Bình luận chéo chỉ được bật khi endpoint và quyền cụ thể được xác minh.

## 4. Nguồn tài liệu Meta đã tra cứu

Tất cả nguồn dưới đây là tài liệu Meta for Developers, truy cập ngày 2026-12-19.

1. Graph API — User Posts: https://developers.facebook.com/docs/graph-api/reference/user/posts/  
   Endpoint `GET /{user-id}/posts`, giới hạn dữ liệu, yêu cầu User access token và `user_posts`; Creating/Updating/Deleting không hỗ trợ.

2. Graph API — Page Feed: https://developers.facebook.com/docs/graph-api/reference/page/feed/  
   Đọc feed, Page task, quyền `pages_read_engagement` và `pages_read_user_content`, Page Public Content Access và giới hạn dữ liệu.

3. Graph API — Page Feed Publishing: https://developers.facebook.com/docs/graph-api/reference/page/feed/  
   `POST /{page-id}/feed`, Page access token, `CREATE_CONTENT`, `pages_manage_posts`, `pages_read_engagement`, `pages_show_list`.

4. Webhooks: https://developers.facebook.com/docs/graph-api/webhooks  
   Cơ chế User/Page Webhooks, quyền cần có, HTTPS, App Review và Development Mode.

5. Webhooks for Pages: https://developers.facebook.com/docs/graph-api/webhooks/getting-started/webhooks-for-pages/  
   Trường `feed`, điều kiện cài app trên Page và ví dụ sự kiện feed.

6. Webhooks Reference — User: https://developers.facebook.com/docs/graph-api/webhooks/reference/user/  
   Danh mục trường User Webhooks, bao gồm `feed`.

7. Graph API — Post Reactions: https://developers.facebook.com/docs/graph-api/reference/post/reactions/  
   Đọc reactions; Creating và Updating không được hỗ trợ.

8. Graph API — Page Post Comments: https://developers.facebook.com/docs/graph-api/reference/pagepost/comments/  
   Đọc comments; endpoint này không hỗ trợ Creating.

9. Graph API — Object Comments: https://developers.facebook.com/docs/graph-api/reference/object/comments/  
   Endpoint tạo bình luận trên các object được hỗ trợ; yêu cầu Page access token, MODERATE task và `pages_manage_engagement`.

10. Graph API — Page Photos: https://developers.facebook.com/docs/graph-api/reference/page/photos/  
   Đăng ảnh Page, yêu cầu quyền và Page task.

11. Messenger Platform — Send API: https://developers.facebook.com/docs/messenger-platform/send-messages/  
    Điều kiện gửi tin nhắn, Page access token và sự cho phép/khởi tạo hội thoại từ người nhận.

12. Graph API Overview: https://developers.facebook.com/docs/graph-api/overview  
    Tổng quan cơ chế Graph API.

## 5. Những nội dung chưa được kiểm chứng

- Quyền cụ thể mà tài khoản quản trị hiện tại có đối với từng Page.
- Trạng thái ứng dụng Meta hiện có, App Review, Advanced Access và Business Verification.
- Khả năng nhận sự kiện User Webhooks với chính Profile chính sau khi cấp quyền thật.
- Endpoint và quyền cho Page Stories/Story publishing trong cấu hình ứng dụng dự án.
- Khả năng tạo bình luận bằng Page token trên bài đăng của Page khác.
- Các giới hạn tốc độ cụ thể áp dụng cho ứng dụng, Page và quyền thực tế.
- Các metrics Insights cần thiết cho Analytics.

Các mục này cần kiểm thử bằng ứng dụng Meta và tài sản thử nghiệm được ủy quyền. Không có token hoặc quyền tài khoản thật trong giai đoạn nghiên cứu tài liệu này.

## 6. Trạng thái Giai đoạn 0

**ĐANG THỰC HIỆN — khảo sát tài liệu công khai đã có kết quả sơ bộ.**

Chưa nghiệm thu Giai đoạn 0 vì các điểm chưa đủ căn cứ và điều kiện thử nghiệm thực tế còn tồn tại. Điều kiện chuyển Giai đoạn 1 vẫn là người dùng xem các giới hạn ảnh hưởng đến mô hình vận hành và quyết định cách xử lý.


## Bổ sung khảo sát Webhooks và bình luận (2026-12-19)

- Page Webhooks có thể phát sự kiện feed khi bài viết, reaction, share hoặc bình luận thay đổi. Cần đăng ký field `feed` ở cấp ứng dụng và subscribe từng Page qua `/{page-id}/subscribed_apps`; quyền yêu cầu gồm `pages_manage_metadata` và `pages_show_list`, cùng Page task phù hợp.
- Object Comments edge hỗ trợ POST bình luận trên các đối tượng PagePost/Post được hỗ trợ. Yêu cầu Page access token của người có MODERATE task trên Page đích và `pages_manage_engagement`.
- Ma trận không coi các điều kiện trên là bằng chứng rằng mọi cặp Page A→B đều dùng được. Phải kiểm thử token của Page nguồn trên bài Page đích, cùng tài khoản quản lý và Page task thực tế.

Nguồn bổ sung:
- https://developers.facebook.com/docs/graph-api/webhooks/getting-started/webhooks-for-pages
- https://developers.facebook.com/docs/graph-api/reference/page/subscribed_apps
- https://developers.facebook.com/docs/graph-api/reference/v27.0/object/comments/


## Bổ sung khảo sát User Webhooks và User Feed (2026-12-19)

- User Webhooks hỗ trợ object `user` và field `feed`; app subscription có thể được tạo qua `/{app-id}/subscriptions` bằng App access token, callback HTTPS và verify token.
- User Webhook chỉ có hiệu lực với người dùng đã cài/ủy quyền app và chỉ gửi dữ liệu khi app có permission tương ứng, người dùng đã cấp quyền. Ở Development mode, chỉ nhận các sự kiện thử nghiệm hoặc từ người có vai trò trên app.
- `GET /{user-id}/feed` có thể đọc feed khi đáp ứng quyền; `user_posts` là permission liên quan. Tuy nhiên `/{user-id}/feed` không hỗ trợ Creating hoặc Updating. Vì vậy Profile chính vẫn do người dùng đăng thủ công.
- Hệ thống đã bổ sung luồng nhận User feed Webhooks và thử lấy chi tiết bài viết qua user token. Chỉ coi là hoạt động sau khi Meta cấp `user_posts`, app được cấu hình đúng và thử nghiệm thực tế.

Nguồn bổ sung:
- https://developers.facebook.com/docs/graph-api/webhooks/reference/user/
- https://developers.facebook.com/docs/graph-api/webhooks/subscriptions-edge/
- https://developers.facebook.com/docs/graph-api/reference/user/feed/
- https://developers.facebook.com/docs/graph-api/reference/v27.0/post/
