# DARK STORY AI STUDIO — AI Agent v1 (Cloudflare Workers)

## Phiên bản này làm được gì?
- Có 9 Agent AI thật, gọi Cloudflare Workers AI theo từng vai trò.
- Quy trình: Director → Writer → Editor → Researcher → Video Director → Voice/Sound → Video Editor → Publisher → Analyst.
- Dashboard hiển thị tiến độ và kết quả.
- Không cần API key của bên thứ ba.

## Cần làm một lần trên Cloudflare
1. Mở https://dash.cloudflare.com/ và chọn **Workers & Pages**.
2. Mở Worker đang chạy tại `dark-story-ai-studio.toutec-co-jp.workers.dev`.
3. Chọn **Edit code** (hoặc **Quick edit**).
4. Mở file `worker.js` trong repository này, sao chép toàn bộ nội dung, dán đè mã hiện tại.
5. Chọn **Deploy** / **Save and deploy**.
6. Mở Worker → **Settings** → **Bindings** → **Add** → **Workers AI**.
7. Đặt **Variable name** chính xác là `AI`, lưu và deploy nếu Cloudflare yêu cầu.
8. Kiểm tra `/api/health` và xác nhận JSON có `"ai": true`.

## Chi phí và giới hạn
Workers AI có hạn mức miễn phí và giá có thể thay đổi. Theo dõi mục Workers AI > Usage trong Dashboard. Không bật thanh toán hoặc nâng cấp gói nếu chưa được chủ dự án cho phép.

Model mặc định: `@cf/zai-org/glm-4.7-flash`. Nếu Cloudflare báo model không khả dụng, cần đổi sang model đang được hỗ trợ trong Workers AI model catalog.

## Giới hạn rõ ràng
- Bản này chưa có cơ sở dữ liệu lưu lịch sử lâu dài.
- Chưa tạo file video/giọng nói, chưa tự đăng YouTube/TikTok.
- Nghiên cứu web độc lập chưa được kết nối; Researcher chỉ đánh giá và đánh dấu thông tin cần nguồn, không được coi là kiểm chứng sự kiện.
- Không tự động xuất bản. Người dùng cần kiểm tra kịch bản và bản quyền trước.

## Bảo mật
Không đặt API token, mật khẩu, cookie hay thông tin đăng nhập trong `worker.js` hoặc trong giao diện trình duyệt.