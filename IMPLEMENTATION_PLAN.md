# Kế hoạch triển khai chi tiết Universal Bot

> **Vai trò tài liệu:** Đây là tài liệu điều hành triển khai chính của dự án. Khi tiếp tục công việc, phải đọc `CORE_PRINCIPLES.md` trước, sau đó đọc tài liệu này. `ROADMAP.md` chỉ dùng để xem tổng quan và không thay thế kế hoạch chi tiết này.
>
> **Trạng thái hiện tại:** Đã lập kế hoạch; chưa có giai đoạn kỹ thuật nào được nghiệm thu chỉ vì tài liệu này được tạo.

## 1. Mô hình vận hành bắt buộc

Hệ thống được xây dựng theo đúng ba nguyên tắc:

1. **Trang cá nhân Facebook chính đăng bài.** Tám fanpage theo dõi nội dung từ trang cá nhân chính và tương tác khi phương thức chính thức của Meta cho phép.
2. **Một hệ thống AI trung tâm xử lý thông tin.** AI tiếp nhận dữ liệu, nghiên cứu, phân tích, kiểm chứng, biên tập và điều phối các quy trình.
3. **Tám fanpage tự nghiên cứu và đăng bài.** Hệ thống tìm nguồn từ Internet, xử lý nội dung, tìm hình ảnh khi cần, lưu thông tin nguồn và quyền sử dụng, sau đó tự động đăng lên fanpage. Các fanpage khác tương tác chéo trong phạm vi được hỗ trợ.

Không tự gán chủ đề, vai trò hoặc nhiệm vụ cố định cho từng fanpage. Việc phân công nội dung phải dựa trên cấu hình được người dùng duyệt sau này.

Hệ thống phải vận hành liên tục trên hạ tầng máy chủ, không phụ thuộc máy tính cá nhân hoặc việc người dùng mở Dashboard.

## 2. Thứ tự tài liệu phải đọc

Mỗi lần tiếp tục dự án, thực hiện theo thứ tự:

1. `CORE_PRINCIPLES.md` — nguyên tắc bắt buộc khi nghiên cứu, thiết kế, ghi repository và nghiệm thu.
2. `IMPLEMENTATION_PLAN.md` — kế hoạch triển khai chi tiết, trạng thái công việc và điều kiện chuyển giai đoạn.
3. `ROADMAP.md` — tổng quan các giai đoạn và luồng vận hành.
4. Các tài liệu chuyên môn được giai đoạn hiện tại tham chiếu.

Nếu tài liệu có nội dung mâu thuẫn, không tự chọn cách hiểu. Xác định điểm mâu thuẫn, kiểm tra lịch sử thay đổi và hỏi người dùng khi đó là quyết định thuộc quyền người dùng.

## 3. Quy tắc quản lý tiến độ

### 3.1. Trạng thái

Mỗi giai đoạn và đầu việc chỉ được dùng một trong các trạng thái:

- **CHƯA THỰC HIỆN:** Chưa bắt đầu công việc.
- **ĐANG THỰC HIỆN:** Đã bắt đầu nhưng chưa đáp ứng đầy đủ điều kiện nghiệm thu.
- **CHỜ QUYẾT ĐỊNH:** Cần người dùng xác nhận một vấn đề ảnh hưởng đến thiết kế hoặc phạm vi.
- **BỊ CHẶN:** Không thể tiếp tục do thiếu quyền, dữ liệu, tài liệu, dịch vụ hoặc điều kiện phụ thuộc.
- **ĐÃ KIỂM TRA:** Đã thực hiện kiểm tra nhưng chưa đủ điều kiện nghiệm thu toàn giai đoạn.
- **ĐÃ NGHIỆM THU:** Đầu ra và tất cả tiêu chí nghiệm thu đã được kiểm tra, có bằng chứng.
- **KHÔNG ÁP DỤNG:** Chỉ dùng khi có lý do rõ ràng và được ghi nhận; không dùng để bỏ qua một đầu việc khó.

Không tự chuyển trạng thái sang **ĐÃ NGHIỆM THU** khi chỉ mới tạo tài liệu, mã nguồn hoặc commit.

### 3.2. Hồ sơ của mỗi giai đoạn

Mỗi giai đoạn phải có:

- Mục tiêu và phạm vi.
- Điều kiện đầu vào.
- Danh sách đầu việc có thứ tự.
- Đầu ra cụ thể.
- Tiêu chí nghiệm thu có thể kiểm tra.
- Kết quả kiểm thử và bằng chứng.
- Rủi ro, giới hạn và quyết định còn bỏ ngỏ.
- Trạng thái cuối cùng.

Nếu phát sinh sự cố ghi repository hoặc trở ngại kỹ thuật, lập kế hoạch khắc phục theo nguyên tắc trong `CORE_PRINCIPLES.md`. Khi khắc phục xong, kiểm tra lại và xử lý tài liệu khắc phục đã hết hiệu lực theo đúng nguyên tắc.

### 3.3. Cách làm việc

- Hoàn thành và kiểm tra từng giai đoạn trước khi chuyển sang giai đoạn tiếp theo.
- Có thể nghiên cứu trước các giai đoạn sau, nhưng phải ghi rõ đó là nghiên cứu chuẩn bị, không phải kết quả triển khai.
- Không tự chọn nhà cung cấp, công nghệ, ngân sách, lịch đăng, chủ đề hoặc quy tắc phân phối khi người dùng chưa chốt.
- Mọi kết nối, quyền truy cập và thao tác với tài khoản thật phải có sự cho phép phù hợp.
- Không đưa token, mật khẩu, khóa API hoặc dữ liệu xác thực vào repository.
- Chỉ dùng API, Webhooks và phương thức tích hợp công khai, chính thức, được nền tảng cho phép. Không dùng private API, scraping Facebook, giả lập đăng nhập hoặc browser automation để thực hiện hành động mà API không hỗ trợ.
- Với mỗi khả năng Meta, phải ghi rõ tài sản áp dụng (Profile hay Page), thao tác, endpoint/sản phẩm API, quyền cần thiết, điều kiện sử dụng, giới hạn, nguồn tài liệu chính thức và ngày xác minh.
- Không mặc định khả năng của Facebook Page cũng áp dụng cho Profile cá nhân. Không cam kết trước về story, reaction cụ thể, Page-to-Page interaction hoặc các thao tác chưa được xác minh.
- Nguồn Internet và hình ảnh phải có hồ sơ xuất xứ. URL đơn thuần không chứng minh quyền sử dụng.
- Tự động hóa phải có chống trùng, giới hạn tốc độ, nhật ký, xử lý lỗi, cơ chế tạm dừng và dừng khẩn cấp.

## 4. Kế hoạch theo giai đoạn

## Giai đoạn 0 — Khảo sát khả năng tích hợp Meta

**Trạng thái:** ĐANG THỰC HIỆN

**Mục tiêu:** Xác định bằng tài liệu chính thức và thử nghiệm hợp lệ những gì hệ thống có thể làm với Profile cá nhân chính và tám Facebook Page.

**Điều kiện đầu vào:**
- Ba nguyên tắc vận hành tại mục 1 đã được giữ nguyên.
- Có thể truy cập tài liệu dành cho nhà phát triển của Meta.
- Chưa cần cấp token hoặc kết nối tài khoản thật để bắt đầu nghiên cứu tài liệu.

**Đầu việc theo thứ tự:**

0.1. Lập danh mục tài sản và luồng cần khảo sát:
- Profile cá nhân chính đăng bài viết và story.
- Tám Page đọc/nhận biết nội dung mới từ Profile.
- Page đọc nội dung của Page khác.
- Page đăng bài viết và nội dung đa phương tiện.
- Page đăng story.
- Page tương tác với bài viết của Profile hoặc Page khác.
- Bình luận, trả lời bình luận, Messenger và số liệu phân tích nếu thuộc phạm vi sản phẩm.

0.2. Tìm tài liệu Meta chính thức cho từng nhóm chức năng. Ghi tiêu đề, URL, phiên bản API nếu có, ngày truy cập và phần tài liệu chứng minh kết luận.

0.3. Lập ma trận riêng cho Profile cá nhân và Facebook Page. Không gộp hai loại tài sản vào một kết luận.

0.4. Với từng thao tác, xác định:
- Có API chính thức hay không.
- Đối tượng được phép gọi API.
- Endpoint hoặc sản phẩm API liên quan.
- Quyền OAuth, Page task và cấp truy cập cần có.
- Điều kiện App Review hoặc Advanced Access.
- Giới hạn, ngoại lệ và điều chưa rõ.
- Cách kiểm chứng bằng thử nghiệm hợp lệ.

0.5. Xác minh riêng việc nhận biết bài viết/story từ Profile. Nếu không có Webhook hoặc API đọc phù hợp, ghi rõ điều đó và liệt kê phương án hợp lệ có thể cân nhắc; không tự chọn phương án thay người dùng.

0.6. Xác minh từng kiểu tương tác. Không suy luận rằng API đọc reaction đồng nghĩa API có thể tạo reaction; không suy luận rằng có thể bình luận trên Page đồng nghĩa có thể tương tác với Profile hoặc story.

0.7. Xác định điều kiện đăng bài và story cho Page, bao gồm quyền, loại nội dung, giới hạn và phản hồi API.

0.8. Rà soát chính sách nền tảng, giới hạn tốc độ và điều kiện sử dụng liên quan đến tự động hóa, nội dung và Messenger.

0.9. Tổng hợp kết luận, đánh dấu các tính năng: **ĐƯỢC HỖ TRỢ**, **CÓ ĐIỀU KIỆN**, **KHÔNG ĐƯỢC HỖ TRỢ**, **CHƯA ĐỦ CĂN CỨ**.

**Đầu ra bắt buộc:**
- `docs/research/META_CAPABILITY_MATRIX.md` (đã tạo bản khảo sát tài liệu sơ bộ; chưa nghiệm thu).
- Danh mục nguồn tài liệu Meta chính thức.
- Danh sách rủi ro và phương án thay thế cần người dùng quyết định.

**Tiêu chí nghiệm thu:**
- Có kết luận riêng cho Profile và Page.
- Các chức năng cốt lõi đều có nguồn và ngày xác minh.
- Không có tính năng chưa xác minh nào được mô tả như khả năng chắc chắn.
- Các điểm cần người dùng quyết định được liệt kê rõ.

**Điều kiện chuyển giai đoạn:** Người dùng đã xem các giới hạn ảnh hưởng trực tiếp đến mô hình vận hành và quyết định cách xử lý các điểm không được Meta hỗ trợ.

---

## Giai đoạn 1 — Đặc tả yêu cầu và kiến trúc hệ thống

**Trạng thái:** ĐANG THỰC HIỆN

**Mục tiêu:** Chuyển ba nguyên tắc vận hành thành yêu cầu chức năng, phi chức năng và kiến trúc có thể kiểm thử.

**Điều kiện đầu vào:** Giai đoạn 0 đã nghiệm thu; các giới hạn Meta đã được phản ánh trong phạm vi sản phẩm.

**Đầu việc theo thứ tự:**

1.1. Viết đặc tả mục tiêu, phạm vi, đối tượng sử dụng và ba luồng vận hành chính.

1.2. Xác định các nhóm chức năng: quản lý tài sản Meta, AI trung tâm, nghiên cứu Internet, quản lý nguồn, xử lý hình ảnh/quyền sử dụng, sản xuất nội dung, xuất bản, tương tác, giám sát và phân tích.

1.3. Mô tả luồng dữ liệu từ Profile chính đến AI trung tâm và các Page; luồng nghiên cứu Internet đến xuất bản; luồng tương tác chéo giữa các Page.

1.4. Thiết kế kiến trúc logic: giao diện quản trị, backend/API nội bộ, bộ điều phối AI, các worker, hàng đợi, cơ sở dữ liệu, kho tệp, bộ kết nối Meta và dịch vụ bên ngoài.

1.5. Xác định ranh giới giữa quyết định của AI, quy tắc tự động và cấu hình do người dùng quản lý. Không để AI tự sửa quyền, phạm vi hoặc chính sách nền tảng.

1.6. Xác định mô hình dữ liệu cấp cao: tài khoản, Profile, Page, token tham chiếu an toàn, bài đăng, nội dung, nguồn, giấy phép, tác vụ, lịch đăng, tương tác, sự kiện, nhật ký và kết quả phân tích.

1.7. Xác định yêu cầu bảo mật, phân quyền, quyền riêng tư, lưu giữ/xóa dữ liệu, sao lưu, phục hồi và kiểm toán.

1.8. Xác định yêu cầu vận hành liên tục: độ sẵn sàng mục tiêu cần người dùng chốt, giám sát, cảnh báo, xử lý lỗi và khôi phục.

1.9. So sánh lựa chọn công nghệ theo yêu cầu, khả năng bảo trì, chi phí và mức độ phù hợp. Đề xuất trước, chỉ chốt khi có đủ căn cứ và sự đồng ý cần thiết.

1.10. Lập danh sách quyết định kiến trúc (ADR); mỗi quyết định ghi bối cảnh, phương án, hệ quả và trạng thái.

**Đầu ra bắt buộc:**
- `docs/specs/SYSTEM_REQUIREMENTS.md`
- `docs/architecture/SYSTEM_ARCHITECTURE.md`
- `docs/architecture/DATA_FLOWS.md`
- `docs/architecture/DECISIONS.md`
- Sơ đồ thành phần và luồng dữ liệu.

**Tiêu chí nghiệm thu:**
- Ba luồng vận hành được mô tả xuyên suốt và không mâu thuẫn.
- Mỗi yêu cầu có cách kiểm chứng.
- Phân biệt rõ Profile/Page và tính năng được/không được hỗ trợ.
- Công nghệ hoặc ngân sách chưa duyệt được đánh dấu là đề xuất, không phải quyết định.

**Điều kiện chuyển giai đoạn:** Đặc tả và kiến trúc được rà soát; các quyết định ảnh hưởng lớn đến chi phí, dữ liệu và quyền truy cập được người dùng chấp thuận.

---

## Giai đoạn 2 — Hạ tầng, dữ liệu và nền tảng vận hành

**Trạng thái:** ĐANG THỰC HIỆN

**Mục tiêu:** Chuẩn bị môi trường máy chủ và nền tảng dữ liệu để các thành phần có thể chạy liên tục, độc lập với thiết bị của người dùng.

**Điều kiện đầu vào:** Giai đoạn 1 đã xác định kiến trúc và công nghệ được duyệt.

**Đầu việc theo thứ tự:**

2.1. Chọn nhà cung cấp máy chủ, khu vực triển khai và cấu hình theo ngân sách đã duyệt.

2.2. Tách môi trường phát triển, kiểm thử và vận hành; quy định cách cấu hình và phát hành.

2.3. Thiết lập repository structure, quy tắc nhánh, kiểm tra tự động và quy trình review phù hợp.

2.4. Triển khai nền tảng backend tối thiểu và cấu hình môi trường.

2.5. Thiết kế, tạo schema dữ liệu và cơ chế migration có thể kiểm soát.

2.6. Thiết lập hàng đợi và worker; định nghĩa trạng thái tác vụ, retry có giới hạn, backoff, timeout và dead-letter handling.

2.7. Thiết lập scheduler cho tác vụ định kỳ và cơ chế khóa chống chạy trùng.

2.8. Thiết lập quản lý secrets và token an toàn; không ghi bí mật vào Git, log hoặc thông báo lỗi.

2.9. Thiết lập log có cấu trúc, metrics, health checks và cảnh báo.

2.10. Thiết lập backup, kiểm tra khả năng restore và quy trình phục hồi.

2.11. Xây dựng cơ chế dừng khẩn cấp toàn hệ thống và tạm dừng theo module/Page.

2.12. Kiểm thử triển khai lại, khởi động lại worker, mất kết nối cơ sở dữ liệu, tác vụ lỗi và phục hồi.

**Đầu ra bắt buộc:**
- Môi trường máy chủ và triển khai.
- Schema dữ liệu ban đầu và migration.
- Hàng đợi, scheduler, logging, monitoring.
- Tài liệu triển khai, backup/restore và xử lý sự cố.

**Tiêu chí nghiệm thu:**
- Dịch vụ có thể triển khai và khởi động lại theo quy trình.
- Worker xử lý tác vụ đúng trạng thái; retry không tạo tác vụ trùng.
- Bí mật không xuất hiện trong repository hoặc log.
- Backup được tạo và restore thử thành công.
- Cơ chế tạm dừng và dừng khẩn cấp đã được kiểm tra.

**Điều kiện chuyển giai đoạn:** Hạ tầng đạt kiểm tra vận hành cơ bản và có quy trình phục hồi được ghi lại.

---

## Giai đoạn 3 — Kết nối Meta và quản lý tài sản

**Trạng thái:** ĐANG THỰC HIỆN

**Mục tiêu:** Kết nối hợp lệ các Page và xử lý riêng khả năng tích hợp Profile chính theo kết quả Giai đoạn 0.

**Điều kiện đầu vào:** Hạ tầng sẵn sàng; ứng dụng Meta, quyền và tài khoản thử nghiệm được chuẩn bị hợp lệ.

**Đầu việc theo thứ tự:**

3.1. Thiết lập ứng dụng Meta theo yêu cầu sản phẩm và chính sách hiện hành.

3.2. Xây dựng luồng OAuth, callback, kiểm tra state và xử lý từ chối quyền.

3.3. Xây dựng quy trình liệt kê và kết nối Page mà tài khoản ủy quyền có quyền quản lý.

3.4. Lưu thông tin tài sản và tham chiếu token trong kho bí mật; không lưu token thô trong cơ sở dữ liệu thông thường nếu không có biện pháp bảo vệ đã duyệt.

3.5. Kiểm tra quyền và Page task thực tế; không giả định tài khoản có quyền chỉ vì OAuth thành công.

3.6. Xây dựng cơ chế kiểm tra token, thu hồi quyền, hết hạn và mất kết nối.

3.7. Đăng ký, xác thực và tiếp nhận Webhooks được hỗ trợ; xác minh chữ ký và chống xử lý sự kiện lặp.

3.8. Chuẩn hóa sự kiện Meta thành định dạng nội bộ.

3.9. Tách adapter Profile và Page. Chỉ triển khai adapter Profile cho các thao tác được xác minh ở Giai đoạn 0.

3.10. Kiểm thử kết nối, ngắt quyền, token không hợp lệ, webhook trùng và sự kiện sai định dạng.

**Đầu ra bắt buộc:**
- Module Meta Connection.
- Danh mục tài sản đã kết nối và trạng thái quyền.
- Bộ tiếp nhận Webhooks.
- Báo cáo kiểm thử kết nối.

**Tiêu chí nghiệm thu:**
- OAuth xử lý đúng thành công, từ chối và lỗi.
- Page được liệt kê đúng theo quyền thực tế.
- Token không lộ trong log hoặc repository.
- Webhook được xác thực, chống trùng và ghi nhật ký.
- Các thao tác Profile chưa được hỗ trợ không xuất hiện như chức năng hoạt động.

**Điều kiện chuyển giai đoạn:** Kết nối Page thử nghiệm và luồng sự kiện đạt kiểm thử; quyền cần thiết được xác nhận.

---

## Giai đoạn 4 — Dashboard quản trị

**Trạng thái:** ĐANG THỰC HIỆN

**Mục tiêu:** Cung cấp nơi quản lý tập trung, theo dõi hoạt động và điều khiển các chức năng đã triển khai.

**Điều kiện đầu vào:** Có API nội bộ, dữ liệu tài sản và trạng thái kết nối từ Giai đoạn 3.

**Đầu việc theo thứ tự:**

4.1. Xác định nhóm người dùng, quyền truy cập và thao tác quản trị.

4.2. Thiết kế trang tổng quan cho Profile, tám Page, AI trung tâm, hàng đợi và tình trạng dịch vụ.

4.3. Xây dựng trang quản lý tài sản: kết nối, quyền, trạng thái token và lỗi.

4.4. Xây dựng trang theo dõi tác vụ: chờ, đang chạy, hoàn tất, thất bại và bị chặn.

4.5. Xây dựng khu vực nội dung: bản nháp, nguồn, hình ảnh, lịch đăng và lịch sử xuất bản.

4.6. Xây dựng nhật ký hoạt động và lịch sử quyết định của AI.

4.7. Xây dựng điều khiển tạm dừng/tiếp tục theo module hoặc Page và nút dừng khẩn cấp.

4.8. Hiển thị rõ tính năng chưa được Meta hỗ trợ hoặc đang chờ quyền; không hiển thị như tính năng sẵn sàng.

4.9. Kiểm thử phân quyền, dữ liệu sai lệch, trạng thái tải, lỗi API và thao tác quản trị.

**Đầu ra bắt buộc:**
- Dashboard quản trị.
- Hệ thống phân quyền.
- Màn hình trạng thái và nhật ký.

**Tiêu chí nghiệm thu:**
- Dữ liệu giao diện khớp với dữ liệu backend.
- Người không đủ quyền không thể thực hiện thao tác quản trị.
- Mọi thao tác thay đổi trạng thái đều có nhật ký.
- Dừng khẩn cấp hoạt động và có thể xác nhận trạng thái sau khi dừng.

**Điều kiện chuyển giai đoạn:** Các luồng quản trị cốt lõi được kiểm thử trên môi trường staging.

---

## Giai đoạn 5 — AI trung tâm và bộ điều phối

**Trạng thái:** ĐANG THỰC HIỆN

**Mục tiêu:** Xây dựng một đầu mối AI điều phối các engine, thay vì để từng Page vận hành bằng những quy trình rời rạc.

**Điều kiện đầu vào:** Hạ tầng, dữ liệu, API nội bộ và Dashboard nền tảng sẵn sàng.

**Đầu việc theo thứ tự:**

5.1. Xác định nhiệm vụ của AI trung tâm, phạm vi được phép quyết định và giới hạn không được vượt qua.

5.2. Thiết kế bộ điều phối nhận yêu cầu từ lịch chạy, sự kiện Meta và các tác vụ nội bộ.

5.3. Định nghĩa hợp đồng dữ liệu giữa Orchestrator và từng engine.

5.4. Xây dựng quản lý tác vụ, trạng thái, ưu tiên, phụ thuộc và dấu vết thực thi.

5.5. Thiết kế cơ chế chọn công cụ theo nhiệm vụ; tách dữ liệu nguồn khỏi chỉ dẫn hệ thống để tránh nội dung Internet điều khiển AI.

5.6. Xây dựng kiểm soát chất lượng đầu ra, kiểm tra schema và xử lý kết quả không hợp lệ.

5.7. Xây dựng idempotency, phát hiện vòng lặp, giới hạn số lần thử và giới hạn tài nguyên.

5.8. Ghi lại lý do quyết định, đầu vào tham chiếu, phiên bản mô hình/cấu hình và kết quả.

5.9. Tạo bộ kiểm thử tình huống: thiếu dữ liệu, nguồn mâu thuẫn, engine lỗi, phản hồi chậm và tác vụ lặp.

5.10. Chạy thử quy trình nội bộ chưa thực hiện hành động trên Facebook.

**Đầu ra bắt buộc:**
- AI Orchestrator.
- Định nghĩa hợp đồng engine.
- Bộ quản lý tác vụ và nhật ký quyết định.
- Bộ kiểm thử điều phối.

**Tiêu chí nghiệm thu:**
- Một tác vụ mẫu đi qua nhiều engine và truy vết được.
- Kết quả sai schema hoặc thiếu căn cứ bị chặn.
- Lỗi module không làm mất trạng thái tác vụ.
- Nội dung không đáng tin cậy từ Internet không được xem là chỉ dẫn điều khiển hệ thống.

**Điều kiện chuyển giai đoạn:** Quy trình điều phối mẫu chạy ổn định trong staging, có log và kiểm soát lỗi.

---

## Giai đoạn 6 — Nghiên cứu Internet và quản lý nguồn

**Trạng thái:** ĐANG THỰC HIỆN

**Mục tiêu:** Cho phép AI tìm kiếm thông tin trên Internet, lưu hồ sơ nguồn và đánh giá mức độ có thể sử dụng của thông tin.

**Điều kiện đầu vào:** AI trung tâm có thể tạo và điều phối tác vụ nghiên cứu.

**Đầu việc theo thứ tự:**

6.1. Xác định cách tìm kiếm: dịch vụ tìm kiếm, nguồn dữ liệu trực tiếp hoặc API công khai phù hợp. Việc chọn nhà cung cấp phải dựa trên đánh giá và phê duyệt.

6.2. Định nghĩa tiêu chí tìm kiếm, phạm vi chủ đề và giới hạn truy xuất.

6.3. Xây dựng Research Engine để tìm, lấy và chuẩn hóa dữ liệu từ nguồn được phép truy cập.

6.4. Lưu tối thiểu URL, tiêu đề, tác giả/tổ chức nếu có, ngày xuất bản nếu có, ngày truy cập, trích đoạn/dữ liệu liên quan và thông tin nhận dạng nguồn.

6.5. Gắn từng mệnh đề hoặc nhóm dữ kiện trong bản nghiên cứu với nguồn hỗ trợ tương ứng.

6.6. Đối chiếu nhiều nguồn khi cần; phân biệt dữ kiện được xác nhận, nhận định, nội dung quảng bá và thông tin chưa đủ căn cứ.

6.7. Phát hiện nguồn cũ, nội dung mâu thuẫn, trang không truy cập được và nội dung có dấu hiệu không đáng tin cậy.

6.8. Lưu phiên bản kết quả nghiên cứu để có thể truy nguyên khi nội dung nguồn thay đổi.

6.9. Thiết lập chính sách không sao chép nguyên văn vượt quá giới hạn hợp lý; nội dung xuất bản phải được biên tập độc lập và dẫn nguồn phù hợp.

6.10. Kiểm thử với tập chủ đề đa dạng và các tình huống nguồn sai, thiếu ngày, trùng lặp hoặc mâu thuẫn.

**Đầu ra bắt buộc:**
- Research Engine.
- Kho nguồn tham khảo.
- Hồ sơ nghiên cứu có liên kết giữa luận điểm và nguồn.
- Quy tắc đánh giá nguồn.

**Tiêu chí nghiệm thu:**
- Có thể truy ngược các dữ kiện quan trọng đến nguồn.
- Nguồn thiếu căn cứ hoặc mâu thuẫn được đánh dấu.
- Không biến nội dung chưa xác minh thành dữ kiện chắc chắn.
- Lịch sử truy xuất và phiên bản kết quả có thể kiểm tra.

**Điều kiện chuyển giai đoạn:** Bộ nghiên cứu thử nghiệm đáp ứng tiêu chí truy xuất nguồn và kiểm chứng.

---

## Giai đoạn 7 — Sản xuất nội dung và kiểm soát quyền hình ảnh

**Trạng thái:** ĐANG THỰC HIỆN

**Mục tiêu:** Chuyển kết quả nghiên cứu thành nội dung có thể xuất bản và bảo đảm hình ảnh có hồ sơ quyền sử dụng.

**Điều kiện đầu vào:** Research Engine và kho nguồn hoạt động; tiêu chí nội dung chưa được người dùng chốt phải được giữ ở dạng cấu hình chờ duyệt.

**Đầu việc theo thứ tự:**

7.1. Xác định cấu trúc dữ liệu nội dung: tiêu đề, phần thân, định dạng, nguồn, hình ảnh, Page dự kiến và trạng thái.

7.2. Xây dựng Content Engine tạo bản nháp từ hồ sơ nghiên cứu.

7.3. Kiểm tra từng dữ kiện quan trọng có nguồn hỗ trợ; phát hiện nội dung suy diễn, khẳng định quá mức hoặc không nhất quán.

7.4. Kiểm tra trùng lặp với kho nội dung đã có.

7.5. Xây dựng cơ chế biên tập theo cấu hình nội dung được người dùng duyệt; không tự tạo phong cách hoặc chủ đề cố định cho từng Page.

7.6. Xây dựng Image Research Engine để tìm ảnh từ nguồn phù hợp.

7.7. Lưu hồ sơ ảnh: URL gốc, trang chứa ảnh, tác giả/chủ sở hữu nếu xác định được, giấy phép, điều kiện sử dụng, yêu cầu ghi công, ngày kiểm tra và bằng chứng liên quan.

7.8. Phân loại quyền: được phép dùng theo điều kiện đã xác minh; cần xin phép; không được phép; chưa xác định.

7.9. Chặn ảnh ở trạng thái cần xin phép, không được phép hoặc chưa xác định khỏi quy trình xuất bản tự động.

7.10. Kiểm tra quyền đối với nội dung văn bản và tài liệu bên thứ ba khi cần; việc truy cập công khai không tự động tạo quyền tái sử dụng.

7.11. Lưu phiên bản, lịch sử biên tập và quan hệ giữa nội dung với nguồn.

7.12. Kiểm thử các trường hợp ảnh không có giấy phép rõ ràng, giấy phép yêu cầu ghi công, nguồn bị gỡ và dữ kiện không có nguồn.

**Đầu ra bắt buộc:**
- Content Engine.
- Image Research Engine.
- Kho nội dung và hồ sơ nguồn/quyền sử dụng.
- Bộ kiểm tra chất lượng trước xuất bản.

**Tiêu chí nghiệm thu:**
- Bản nháp có thể truy ngược đến nguồn nghiên cứu.
- Hồ sơ hình ảnh thể hiện căn cứ quyền sử dụng và điều kiện ghi công.
- Tài sản chưa rõ quyền bị chặn khỏi xuất bản tự động.
- Có thể khôi phục phiên bản nội dung và lịch sử biên tập.

**Điều kiện chuyển giai đoạn:** Quy trình tạo nội dung thử nghiệm vượt qua kiểm tra chất lượng và kiểm tra quyền.

---

## Giai đoạn 8 — Lập lịch và xuất bản tự động trên tám fanpage

**Trạng thái:** ĐANG THỰC HIỆN

**Mục tiêu:** Tự động đưa nội dung đạt điều kiện lên các Page được cấu hình, thông qua API chính thức.

**Điều kiện đầu vào:** Meta Connection, AI Orchestrator, Research Engine và Content Engine đã được kiểm tra.

**Đầu việc theo thứ tự:**

8.1. Xác định dữ liệu lịch đăng và trạng thái xuất bản.

8.2. Xây dựng Publishing Engine nhận nội dung đã đạt điều kiện.

8.3. Thiết kế quy tắc chọn Page nhận nội dung. Các quy tắc về chủ đề, tần suất và phân phối cần người dùng duyệt; không tự gán vai trò cho Page.

8.4. Kiểm tra trước xuất bản: Page đích, quyền, trạng thái kết nối, nội dung, nguồn, quyền hình ảnh, định dạng và giới hạn nền tảng.

8.5. Xây dựng hàng đợi và lịch đăng, có khả năng tạm dừng hoặc hủy tác vụ trước khi gửi.

8.6. Gửi nội dung bằng endpoint chính thức phù hợp với loại bài đăng đã xác minh.

8.7. Lưu ID bài đăng, Page đích, thời điểm gửi, phản hồi API và trạng thái cuối.

8.8. Xử lý timeout theo cách kiểm tra trạng thái trước khi retry để tránh đăng trùng.

8.9. Phân biệt lỗi có thể thử lại, lỗi quyền, lỗi dữ liệu và lỗi chính sách.

8.10. Tách kiểm thử đăng bài viết và đăng story; chỉ triển khai loại nội dung đã xác minh có API phù hợp.

8.11. Kiểm thử trên Page thử nghiệm trước khi mở rộng sang các Page còn lại.

**Đầu ra bắt buộc:**
- Publishing Engine.
- Lịch đăng và hàng đợi xuất bản.
- Nhật ký xuất bản và báo cáo lỗi.

**Tiêu chí nghiệm thu:**
- Đăng thử thành công trên Page được cấp quyền.
- Kiểm tra đúng Page đích và nội dung gửi.
- Retry không tạo bài trùng.
- Quyền hình ảnh và nguồn được kiểm tra trước xuất bản.
- Lỗi quyền hoặc nội dung không hợp lệ được chặn và ghi log.

**Điều kiện chuyển giai đoạn:** Quy trình xuất bản thử nghiệm ổn định và quy tắc phân phối đã được người dùng chấp thuận.

---

## Giai đoạn 9 — Theo dõi và tương tác giữa Profile/Page

**Trạng thái:** ĐANG THỰC HIỆN

**Mục tiêu:** Triển khai các luồng theo dõi và tương tác theo đúng khả năng đã xác minh, không giả lập chức năng nền tảng không cung cấp.

**Điều kiện đầu vào:** Ma trận Meta được cập nhật; Meta Connection và cơ chế sự kiện hoạt động; quy tắc tương tác được người dùng duyệt.

**Đầu việc theo thứ tự:**

9.1. Xây dựng bộ tiếp nhận và chuẩn hóa nội dung mới từ các nguồn API cho phép.

9.2. Phân loại sự kiện theo nguồn: Profile chính, từng Page và loại nội dung.

9.3. Xây dựng bộ phân tích ngữ cảnh để xác định nội dung có liên quan và thao tác phù hợp.

9.4. Đối chiếu thao tác dự kiến với ma trận quyền và khả năng API trước khi thực hiện.

9.5. Xây dựng Interaction Engine chỉ gọi những thao tác đã được xác minh.

9.6. Thiết kế giới hạn tần suất, chống tương tác lặp, chống vòng lặp Page-to-Page và tránh hành vi tương tác hàng loạt thiếu ngữ cảnh.

9.7. Lưu nguồn sự kiện, Page thực hiện, nội dung đích, loại thao tác, thời điểm, phản hồi API và kết quả.

9.8. Kiểm thử riêng từng cặp luồng: Profile-to-Page, Page-to-Page và Page với nội dung của chính Page đó.

9.9. Chỉ đưa story, reaction cụ thể, bình luận hoặc Messenger vào triển khai khi quyền và API cho phép đã được xác minh. Nếu không, đánh dấu không khả dụng.

9.10. Kiểm tra cơ chế dừng, giới hạn và xử lý lỗi khi Meta từ chối thao tác.

**Đầu ra bắt buộc:**
- Interaction Engine.
- Cấu hình quy tắc tương tác.
- Nhật ký tương tác.
- Báo cáo tính năng hỗ trợ và không hỗ trợ.

**Tiêu chí nghiệm thu:**
- Mỗi thao tác thực tế có căn cứ API và quyền.
- Không có thao tác không được hỗ trợ được giả lập.
- Không phát sinh vòng lặp hoặc tương tác trùng trong các kịch bản kiểm thử.
- Có thể truy vết và dừng luồng tương tác.

**Điều kiện chuyển giai đoạn:** Các luồng tương tác được phép đã qua kiểm thử và giới hạn vận hành đã được duyệt.

---

## Giai đoạn 10 — Phân tích, bảo mật và vận hành 24/7

**Trạng thái:** ĐANG THỰC HIỆN

**Mục tiêu:** Hoàn thiện khả năng theo dõi hiệu quả, phát hiện sự cố và duy trì hệ thống liên tục.

**Điều kiện đầu vào:** Các engine cốt lõi đã tích hợp; dữ liệu vận hành thực tế hoặc dữ liệu staging đủ để kiểm tra.

**Đầu việc theo thứ tự:**

10.1. Xác định chỉ số có thể thu thập hợp lệ từ API và log nội bộ.

10.2. Xây dựng Analytics Engine phân tích kết quả theo Page, nội dung, thời gian và nguồn.

10.3. Phân biệt số liệu Meta cung cấp với chỉ số nội bộ do hệ thống tự tính.

10.4. Theo dõi độ trễ, tỷ lệ lỗi, hàng đợi, worker, token, chi phí dịch vụ và mức sử dụng AI.

10.5. Thiết lập cảnh báo cho mất kết nối, token lỗi, lỗi xuất bản, nguồn không truy cập được, nội dung trùng và hàng đợi tồn đọng.

10.6. Xây dựng tự phục hồi có giới hạn; không tự động lặp vô hạn hoặc bỏ qua lỗi quyền/chính sách.

10.7. Kiểm thử tải, bảo mật, phân quyền, backup/restore và tình huống mất dịch vụ phụ thuộc.

10.8. Kiểm tra cơ chế dừng khẩn cấp và khôi phục có kiểm soát.

10.9. Đánh giá chất lượng nội dung và nguồn theo tiêu chí đã duyệt.

10.10. Chuẩn bị quy trình vận hành, xử lý sự cố, cập nhật phiên bản và quản lý chi phí.

10.11. Chạy thử liên tục trong thời gian được thống nhất; ghi nhận lỗi và kết quả.

10.12. Chỉ chuyển sang vận hành chính thức khi các tiêu chí an toàn, chất lượng, phục hồi và quyền truy cập đạt yêu cầu.

**Đầu ra bắt buộc:**
- Analytics Engine nội bộ và endpoint Page Insights có điều kiện.
- Dashboard giám sát, audit log và trạng thái worker heartbeat.
- Health checks cho API, worker, database và queue.
- Cảnh báo và quy trình xử lý sự cố.
- Cấu hình HTTPS production, backup/restore và hồ sơ kiểm thử bảo mật, tải, phục hồi.
- Tài liệu vận hành liên tục.

**Tiêu chí nghiệm thu:**
- Dữ liệu phân tích có nguồn gốc và phân biệt rõ số liệu nội bộ/Meta.
- Sự cố quan trọng được phát hiện và ghi nhận.
- Worker và tác vụ có thể phục hồi theo quy trình.
- Dừng khẩn cấp và backup/restore đã được kiểm thử.
- Hệ thống chạy liên tục mà không phụ thuộc việc người dùng mở Dashboard.
- Các giới hạn còn lại được công khai trước khi vận hành chính thức.

**Điều kiện hoàn tất dự án:** Người dùng xem xét báo cáo nghiệm thu tổng thể và chấp thuận vận hành chính thức.

---

## 5. Các luồng nghiệp vụ xuyên suốt

### Luồng A — Profile chính đăng bài

1. Profile chính đăng bài viết hoặc story bằng phương thức người dùng đang sử dụng.
2. Hệ thống chỉ nhận biết nội dung bằng API, Webhooks hoặc phương thức chính thức đã được xác minh.
3. AI trung tâm phân tích nội dung và xác định Page có liên quan theo cấu hình được duyệt.
4. Interaction Engine kiểm tra quyền và khả năng thao tác.
5. Thực hiện thao tác hợp lệ, lưu nhật ký và kết quả.

Nếu không có phương thức chính thức để nhận biết nội dung Profile, phải dừng tại điểm đó và trình bày phương án hợp lệ để người dùng quyết định. Không tự chuyển sang scraping hoặc browser automation.

### Luồng B — Fanpage tự tìm nguồn và đăng bài

1. AI trung tâm khởi tạo tác vụ nghiên cứu.
2. Research Engine tìm kiếm và thu thập nguồn Internet.
3. AI kiểm chứng thông tin và tạo hồ sơ nghiên cứu.
4. Content Engine tạo bản nháp.
5. Image Research Engine tìm hình ảnh và kiểm tra quyền khi cần.
6. Hệ thống kiểm tra chất lượng, nguồn và điều kiện sử dụng.
7. Publishing Engine chọn Page theo quy tắc đã duyệt và đăng bài.
8. Lưu nội dung, nguồn, quyền hình ảnh, Page đích và phản hồi xuất bản.

### Luồng C — Các fanpage tương tác chéo

1. Hệ thống nhận biết nội dung mới của Page qua phương thức được phép.
2. AI phân tích nội dung và ngữ cảnh.
3. Bộ quy tắc xác định thao tác hợp lệ, tránh lặp và vòng lặp.
4. Interaction Engine thực hiện thao tác được hỗ trợ.
5. Lưu kết quả để kiểm tra và phân tích.

## 6. Quyết định cần người dùng chốt

Các mục sau chưa được coi là quyết định đã duyệt:

- Nhà cung cấp máy chủ, khu vực triển khai và ngân sách.
- Ngôn ngữ, framework, cơ sở dữ liệu, hàng đợi và nhà cung cấp AI.
- Tên/chủ đề/phong cách và nhiệm vụ riêng của từng fanpage.
- Nguồn Internet ưu tiên và dịch vụ tìm kiếm.
- Tần suất nghiên cứu, số lượng bài và lịch đăng.
- Quy tắc phân phối nội dung giữa tám fanpage.
- Phạm vi tự động hóa cụ thể và giới hạn tần suất.
- Phương án thay thế khi Profile chính không có API cần thiết.
- Chính sách lưu trữ dữ liệu, thời hạn lưu và các yêu cầu riêng tư.
- Thời gian chạy thử và tiêu chí vận hành chính thức.

Khi một quyết định cần thiết cho đầu việc hiện tại, chuyển trạng thái đầu việc sang **CHỜ QUYẾT ĐỊNH**, nêu các phương án và hệ quả, sau đó chờ người dùng. Không tự điền giá trị mặc định.

## 7. Trạng thái khởi tạo

| Giai đoạn | Nội dung | Trạng thái |
|---|---|---|
| 0 | Khảo sát khả năng tích hợp Meta | ĐANG THỰC HIỆN |
| 1 | Đặc tả yêu cầu và kiến trúc | ĐANG THỰC HIỆN |
| 2 | Hạ tầng, dữ liệu và nền tảng vận hành | ĐANG THỰC HIỆN |
| 3 | Kết nối Meta và quản lý tài sản | ĐANG THỰC HIỆN |
| 4 | Dashboard quản trị | ĐANG THỰC HIỆN |
| 5 | AI trung tâm và bộ điều phối | ĐANG THỰC HIỆN |
| 6 | Nghiên cứu Internet và quản lý nguồn | ĐANG THỰC HIỆN |
| 7 | Sản xuất nội dung và kiểm soát quyền hình ảnh | ĐANG THỰC HIỆN |
| 8 | Lập lịch và xuất bản tự động | CHƯA THỰC HIỆN |
| 9 | Theo dõi và tương tác Profile/Page | CHƯA THỰC HIỆN |
| 10 | Phân tích, bảo mật và vận hành 24/7 | ĐANG THỰC HIỆN |

## 8. Cập nhật tài liệu sau mỗi lần làm việc

Sau mỗi phiên triển khai:

1. Cập nhật trạng thái đầu việc và giai đoạn.
2. Ghi rõ tệp, module hoặc cấu phần đã thay đổi.
3. Ghi kết quả kiểm tra, cách kiểm tra và bằng chứng.
4. Liệt kê lỗi, giới hạn, rủi ro và quyết định còn chờ.
5. Chỉ chuyển sang **ĐÃ NGHIỆM THU** khi mọi tiêu chí của giai đoạn đạt yêu cầu.
6. Đọc lại nội dung đã ghi trên GitHub để xác nhận commit và nội dung thực tế.
7. Báo cáo cho người dùng phần hoàn tất, phần chưa hoàn tất và bước kế tiếp.

Không xóa lịch sử quyết định hoặc ghi đè trạng thái theo cách làm mất dấu vết. Khi thay đổi phạm vi đã được duyệt, cập nhật tài liệu và ghi lý do thay đổi.
