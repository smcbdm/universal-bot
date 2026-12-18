# Lộ trình phát triển Universal Bot

> **Tài liệu tổng quan.** Kế hoạch điều hành chi tiết và trạng thái thực hiện được quản lý tại [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md). Khi tiếp tục dự án, đọc `CORE_PRINCIPLES.md` trước, sau đó đọc `IMPLEMENTATION_PLAN.md`; dùng tài liệu này để tra cứu tổng quan.


## 1. Mục tiêu và mô hình đã chốt

Universal Bot quản lý một trang cá nhân Facebook chính và 8 fanpage, với một hệ thống AI trung tâm xử lý thông tin và điều phối hoạt động.

Ba nguyên tắc vận hành:
1. Trang cá nhân chính đăng bài viết và story; các fanpage theo dõi nội dung và tương tác trong phạm vi Meta cho phép.
2. AI trung tâm tiếp nhận, nghiên cứu, phân tích, biên tập và điều phối thông tin.
3. Các fanpage tự tìm kiếm nguồn từ Internet, xử lý thông tin, đăng bài trên fanpage của mình; các fanpage khác tương tác chéo trong phạm vi được hỗ trợ.

Chưa gán vai trò, chủ đề hoặc nhiệm vụ cố định cho từng fanpage. Hệ thống phải hoạt động liên tục trên máy chủ, không phụ thuộc việc người dùng mở Dashboard hoặc bật máy tính cá nhân.

## 2. Nguyên tắc kỹ thuật

- Chỉ sử dụng API, Webhooks và cơ chế tích hợp được Meta công bố và cho phép.
- Không sử dụng private API, scraping Facebook, giả lập đăng nhập hoặc browser automation để thực hiện thao tác API không hỗ trợ.
- Không mặc định Profile cá nhân có khả năng API tương đương Facebook Page.
- Không mặc định fanpage có thể chọn mọi loại reaction, phản hồi story hoặc tương tác với mọi nội dung khác. Từng thao tác phải được xác minh theo API, quyền, Page task và chính sách hiện hành.
- Nội dung lấy từ Internet phải lưu nguồn gốc, thời điểm truy xuất và thông tin quyền sử dụng. Có URL không đồng nghĩa với có giấy phép sử dụng.
- Tự động hóa phải có nhật ký, giới hạn tốc độ, chống đăng trùng, xử lý lỗi và cơ chế dừng khẩn cấp.
- Không tự gán vai trò riêng cho từng fanpage khi người dùng chưa xác định.

## 3. Các giai đoạn phát triển

### Giai đoạn 0 — Khảo sát khả năng tích hợp Meta

**Mục tiêu:** Xác định thao tác nào được hỗ trợ hợp lệ đối với Profile cá nhân và 8 fanpage.

**Công việc:**
- Lập danh mục: đọc bài viết, nhận biết bài mới, đọc story, đăng bài, đăng story, reaction, bình luận, Messenger và lấy số liệu.
- Đối chiếu từng thao tác với tài liệu Meta Graph API, Webhooks và Messenger Platform hiện hành.
- Xác định quyền OAuth, Page task, quyền tiêu chuẩn/nâng cao và yêu cầu App Review.
- Kiểm tra riêng Profile cá nhân; không suy rộng từ API dành cho Page.
- Xác minh tương tác Page-to-Page, story và từng loại reaction.
- Lập ma trận trạng thái: được hỗ trợ, có điều kiện, không hỗ trợ hoặc chưa đủ căn cứ.

**Đầu ra:** META_CAPABILITY_MATRIX.md, có dẫn nguồn chính thức và ngày kiểm tra.

**Điều kiện hoàn tất:** Mỗi tính năng cốt lõi có kết luận và căn cứ. Tính năng không được hỗ trợ có phương án thay thế cần người dùng chấp thuận.

### Giai đoạn 1 — Đặc tả yêu cầu và kiến trúc tổng thể

**Mục tiêu:** Chuyển mô hình vận hành thành thiết kế có thể triển khai và kiểm thử.

**Công việc:**
- Xác định quyền quản trị và phạm vi truy cập Dashboard.
- Mô tả luồng dữ liệu giữa Profile chính, 8 fanpage, AI trung tâm và dịch vụ ngoài.
- Xác định thành phần hệ thống và trách nhiệm của từng thành phần.
- Thiết kế cấu hình riêng cho từng fanpage nhưng chưa gán vai trò nội dung cố định.
- Xác định dữ liệu lưu trữ, thời hạn lưu, nhật ký và yêu cầu bảo mật.
- Chốt công nghệ sau khi đánh giá yêu cầu vận hành và chi phí.

**Đầu ra:** SYSTEM_REQUIREMENTS.md, SYSTEM_ARCHITECTURE.md, sơ đồ luồng dữ liệu và danh sách quyết định kiến trúc.

**Điều kiện hoàn tất:** Luồng chính, thành phần, dữ liệu và giới hạn tích hợp nhất quán; quyết định chưa chốt được đánh dấu rõ.

### Giai đoạn 2 — Hạ tầng vận hành và nền tảng dữ liệu

**Mục tiêu:** Xây dựng nền tảng máy chủ hoạt động liên tục.

**Công việc:**
- Thiết lập môi trường phát triển, kiểm thử và vận hành.
- Thiết kế cơ sở dữ liệu cho kết nối, fanpage, nội dung, nguồn, lịch đăng, tác vụ và nhật ký.
- Thiết lập hàng đợi, lịch chạy, retry có giới hạn và xử lý tác vụ thất bại.
- Quản lý secrets, token, mã hóa dữ liệu nhạy cảm và phân quyền.
- Thiết lập sao lưu, giám sát, cảnh báo và phục hồi.
- Xây dựng cơ chế tạm dừng từng nhóm tự động hóa và dừng khẩn cấp.

**Đầu ra:** Hạ tầng triển khai, cơ sở dữ liệu, hàng đợi và tài liệu vận hành.

**Điều kiện hoàn tất:** Kiểm thử được triển khai lại, sao lưu, phục hồi, retry và cảnh báo.

### Giai đoạn 3 — Kết nối Meta và quản lý 8 fanpage

**Mục tiêu:** Thiết lập kết nối hợp lệ và quản lý tập trung các Page được cấp quyền.

**Công việc:**
- Thiết lập ứng dụng Meta và luồng OAuth.
- Kết nối các fanpage mà tài khoản ủy quyền có quyền quản lý.
- Quản lý token theo cơ chế được Meta hỗ trợ; không lưu token trong mã nguồn.
- Đọc thông tin Page và quyền hiện có.
- Thiết lập Webhooks cho sự kiện được hỗ trợ.
- Cảnh báo token hết hạn, mất quyền hoặc mất kết nối.
- Xử lý riêng Profile cá nhân theo kết quả Giai đoạn 0.

**Đầu ra:** Module Meta Connection, danh sách tài sản đã kết nối và báo cáo quyền truy cập.

**Điều kiện hoàn tất:** Kết nối, kiểm tra quyền, nhận sự kiện và xử lý mất kết nối thành công trong môi trường thử nghiệm.

### Giai đoạn 4 — Dashboard quản trị tập trung

**Mục tiêu:** Cung cấp giao diện theo dõi và điều khiển toàn hệ thống.

**Công việc:**
- Tổng quan trạng thái Profile chính, 8 fanpage và AI trung tâm.
- Theo dõi bài viết, lịch đăng, tác vụ và lỗi.
- Quản lý kết nối, quyền, cấu hình và trạng thái từng fanpage.
- Theo dõi nội dung nghiên cứu, nguồn tham khảo và quyền sử dụng.
- Quản lý lịch sử hoạt động và nhật ký.
- Tạm dừng, khởi động lại nhóm tác vụ và dừng khẩn cấp.

**Đầu ra:** Dashboard quản trị có phân quyền và dữ liệu vận hành thực.

**Điều kiện hoàn tất:** Dữ liệu hiển thị phản ánh đúng hệ thống; thao tác quản trị có nhật ký và kiểm tra quyền.

### Giai đoạn 5 — AI trung tâm và bộ điều phối

**Mục tiêu:** Xây dựng đầu mối AI điều phối quy trình giữa các module.

**Công việc:**
- Tiếp nhận sự kiện từ Meta, lịch chạy và nguồn nghiên cứu.
- Phân tích chủ đề, ngữ cảnh, độ tin cậy và mức độ liên quan.
- Điều phối nghiên cứu, biên tập, hình ảnh, xuất bản và phân tích.
- Quản lý trạng thái, mức ưu tiên, tài nguyên và lịch sử quyết định.
- Chống xử lý trùng, phát hiện vòng lặp và ngăn nội dung bị đăng lặp.
- Cấu hình mức tự động hóa và giới hạn an toàn.

**Đầu ra:** AI Orchestrator, bộ quản lý tác vụ và nhật ký quyết định.

**Điều kiện hoàn tất:** Một quy trình mẫu chạy xuyên suốt, truy vết được từng bước và phục hồi được khi module gặp lỗi.

### Giai đoạn 6 — Nghiên cứu Internet và kiểm chứng nguồn

**Mục tiêu:** Cho phép AI tìm kiếm thông tin Internet và tạo kho nguồn có thể kiểm tra.

**Công việc:**
- Tìm kiếm theo chủ đề và tiêu chí được cấu hình.
- Thu thập nội dung từ nguồn có thể truy cập hợp lệ.
- Lưu URL, tiêu đề, tác giả/tổ chức nếu có, thời điểm xuất bản và truy cập.
- Đối chiếu thông tin giữa các nguồn; phân biệt dữ kiện, nhận định và nội dung chưa xác minh.
- Phát hiện thông tin cũ, mâu thuẫn hoặc thiếu căn cứ.
- Gắn nguồn tham khảo với nội dung được biên tập.

**Đầu ra:** Research Engine, kho nguồn và hồ sơ kiểm chứng.

**Điều kiện hoàn tất:** Nội dung mẫu truy ngược được đến nguồn; thông tin chưa xác minh được đánh dấu rõ.

### Giai đoạn 7 — Sản xuất nội dung và quản lý quyền hình ảnh

**Mục tiêu:** Tạo nội dung phù hợp để phân phối trên các fanpage.

**Công việc:**
- Biên tập thông tin nghiên cứu thành bài viết.
- Kiểm tra tính chính xác, trùng lặp và phù hợp với kênh đăng.
- Tìm hình ảnh khi cần.
- Lưu nguồn ảnh, tác giả/chủ sở hữu, giấy phép, điều kiện sử dụng và bằng chứng kiểm tra.
- Phân biệt ảnh được phép dùng, ảnh cần xin phép và ảnh chưa rõ quyền.
- Chặn ảnh chưa xác định quyền sử dụng khỏi hàng đợi đăng tự động.
- Lưu phiên bản nội dung và lịch sử chỉnh sửa.

**Đầu ra:** Content Engine, Image Research Engine và kho nội dung có hồ sơ nguồn/quyền.

**Điều kiện hoàn tất:** Bài viết mẫu có nguồn thông tin, nguồn ảnh và căn cứ sử dụng; nội dung không đạt điều kiện không được xuất bản.

### Giai đoạn 8 — Xuất bản tự động cho 8 fanpage

**Mục tiêu:** Phân phối và đăng nội dung lên fanpage theo cấu hình.

**Công việc:**
- Quản lý lịch đăng và hàng đợi xuất bản.
- Chọn fanpage theo quy tắc được người dùng chốt.
- Kiểm tra nội dung, ảnh, quyền sử dụng và trạng thái kết nối.
- Đăng qua API chính thức được cấp quyền.
- Lưu ID bài đăng, thời điểm, fanpage đích và phản hồi API.
- Xử lý lỗi, retry có kiểm soát và ngăn đăng trùng.
- Tách riêng đăng bài và đăng story; chỉ triển khai loại nội dung có API hỗ trợ.

**Đầu ra:** Publishing Engine và lịch sử xuất bản tập trung.

**Điều kiện hoàn tất:** Kiểm thử đăng thành công, lỗi quyền, token hết hạn, timeout, retry và chống đăng trùng trên Page thử nghiệm.

### Giai đoạn 9 — Theo dõi nội dung và tương tác chéo

**Mục tiêu:** Xây dựng luồng theo dõi và tương tác giữa Profile chính với fanpage, cũng như giữa các fanpage.

**Công việc:**
- Nhận biết nội dung mới từ các nguồn API cho phép đọc.
- Phân tích nội dung trước khi quyết định tương tác.
- Xác định thao tác được hỗ trợ theo từng loại tài sản và nội dung.
- Tránh tương tác lặp, vòng lặp và hành vi hàng loạt thiếu ngữ cảnh.
- Lưu tài sản thực hiện, nội dung đích, thao tác, thời điểm và kết quả.
- Triển khai riêng luồng Profile-to-Page, Page-to-Page và Page tự tương tác với nội dung của mình theo khả năng thực tế.
- Không triển khai reaction cảm xúc, story reaction, bình luận hoặc thao tác khác nếu chưa có căn cứ API và quyền phù hợp.

**Đầu ra:** Interaction Engine và ma trận thao tác thực tế theo loại tài sản.

**Điều kiện hoàn tất:** Mỗi thao tác được kiểm thử bằng quyền hợp lệ, có nhật ký và giới hạn chống lặp. Tính năng không được hỗ trợ được đánh dấu không khả dụng, không giả lập.

### Giai đoạn 10 — Phân tích hiệu quả và vận hành 24/7

**Mục tiêu:** Theo dõi chất lượng hoạt động và duy trì hệ thống liên tục.

**Công việc:**
- Thu thập số liệu mà API cho phép truy cập.
- Phân tích hiệu suất nội dung theo fanpage và thời gian.
- Theo dõi lỗi, độ trễ, hàng đợi, chi phí dịch vụ và mức sử dụng AI.
- Phát hiện đăng trùng, lỗi tăng cao, mất kết nối hoặc nguồn không còn truy cập được.
- Thiết lập cảnh báo và tự phục hồi trong phạm vi an toàn.
- Đánh giá chất lượng nội dung và hiệu quả phân phối.
- Kiểm thử tải, bảo mật, sao lưu và phục hồi trước vận hành chính thức.

**Đầu ra:** Analytics Engine, hệ thống giám sát và quy trình vận hành liên tục.

**Điều kiện hoàn tất:** Hệ thống hoạt động không cần người dùng mở Dashboard; lỗi quan trọng được phát hiện, ghi nhận và cảnh báo; quy trình phục hồi đã được kiểm thử.

## 4. Các luồng vận hành chính

### Luồng A — Trang cá nhân chính đăng nội dung

1. Trang cá nhân chính đăng bài hoặc story.
2. Hệ thống nhận biết nội dung mới bằng phương thức Meta hỗ trợ.
3. AI trung tâm phân tích nội dung.
4. Hệ thống xác định fanpage nào có thể và được phép tương tác.
5. Interaction Engine thực hiện thao tác hợp lệ và lưu kết quả.

Nếu Profile cá nhân không cung cấp API hoặc sự kiện cần thiết, luồng này phải dùng phương án thay thế được người dùng chấp thuận; không tự động truy cập Profile bằng phương thức không chính thức.

### Luồng B — Fanpage tự nghiên cứu và đăng bài

1. AI trung tâm khởi tạo tác vụ nghiên cứu.
2. Research Engine tìm kiếm và thu thập nguồn Internet.
3. AI kiểm chứng, phân loại và biên tập thông tin.
4. Image Research Engine tìm ảnh và kiểm tra quyền sử dụng khi cần.
5. Content Engine hoàn thiện nội dung.
6. Publishing Engine chọn fanpage theo cấu hình đã chốt và đăng qua API.
7. Hệ thống lưu bài đăng, nguồn, quyền sử dụng và kết quả xuất bản.

### Luồng C — Các fanpage tương tác chéo

1. Hệ thống nhận biết nội dung mới trên fanpage được kết nối.
2. AI phân tích nội dung và quan hệ giữa các fanpage.
3. Bộ quy tắc xác định thao tác phù hợp, tránh vòng lặp và lặp lại.
4. Hệ thống chỉ thực hiện thao tác được API cho phép.
5. Kết quả được lưu để kiểm tra và phân tích.

## 5. Tiêu chuẩn nghiệm thu từng giai đoạn

Một giai đoạn chỉ hoàn tất khi đầu ra đã được tạo, kiểm tra theo tiêu chí đã nêu, các phần đã/chưa kiểm thử được phân biệt, giới hạn và quyết định còn bỏ ngỏ được ghi nhận. Kết quả phải được báo cáo trước khi chuyển sang giai đoạn tiếp theo.

Tạo tệp, ghi mã nguồn hoặc tạo commit không tự động đồng nghĩa với hoàn thành giai đoạn.

## 6. Các quyết định chưa được chốt

- Nhà cung cấp máy chủ, khu vực triển khai và ngân sách.
- Công nghệ backend, frontend, cơ sở dữ liệu và nhà cung cấp mô hình AI.
- Chủ đề, phong cách nội dung và nhiệm vụ riêng của từng fanpage.
- Tần suất nghiên cứu, số lượng bài và lịch đăng.
- Quy tắc chọn fanpage nhận một nội dung cụ thể.
- Phạm vi tự động hóa và giới hạn vận hành chi tiết.
- Phương án thay thế nếu Profile cá nhân không thể kết nối theo yêu cầu bằng API chính thức.

Không tự suy diễn các mục trên thành cấu hình đã được người dùng duyệt.

## 7. Thứ tự ưu tiên

Thực hiện theo thứ tự Giai đoạn 0 đến Giai đoạn 10. Giai đoạn 0 và 1 là điều kiện đầu vào để tránh xây dựng tính năng dựa trên giả định sai về API hoặc yêu cầu. Có thể chuẩn bị tài liệu cho các giai đoạn sau, nhưng không coi là đã triển khai khi chưa kiểm tra và nghiệm thu.
