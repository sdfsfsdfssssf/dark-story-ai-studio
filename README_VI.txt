DARK STORY AI STUDIO — AI Agent v1 (Beta)

1. ĐÃ CÓ TRONG REPOSITORY
- worker.js: giao diện web và 9 AI Agent.
- wrangler.jsonc: cấu hình Worker và Workers AI binding tên AI.
- .github/workflows/deploy.yml: tự deploy khi push lên main.
- README.md: giới thiệu dự án.

2. CẦN THỰC HIỆN MỘT LẦN ĐỂ KẾT NỐI GITHUB VỚI CLOUDFLARE

A. Tạo Cloudflare API Token
1. Mở Cloudflare Dashboard: https://dash.cloudflare.com/
2. Vào My Profile / API Tokens (hoặc Account API Tokens).
3. Chọn Create Token.
4. Chọn template Edit Cloudflare Workers.
5. Giới hạn quyền trong đúng Cloudflare account dùng cho Worker.
6. Tạo token và sao chép token ngay lúc được hiển thị. Không gửi token trong chat, không commit vào GitHub.

B. Lấy Cloudflare Account ID
1. Mở Cloudflare Dashboard.
2. Chọn đúng tài khoản chứa Worker.
3. Tìm Account ID trong trang Overview hoặc phần thông tin tài khoản.
4. Sao chép Account ID.

C. Lưu 2 giá trị vào GitHub Secrets
1. Mở repository: https://github.com/sdfsfsdfssssf/dark-story-ai-studio
2. Chọn Settings → Secrets and variables → Actions.
3. Chọn New repository secret.
4. Tạo secret tên CLOUDFLARE_API_TOKEN, dán token Cloudflare.
5. Tạo secret thứ hai tên CLOUDFLARE_ACCOUNT_ID, dán Account ID.
6. Không tạo biến thường (Variables); phải dùng Repository secrets.

3. CHẠY DEPLOY
1. Mở tab Actions của repository.
2. Chọn workflow Deploy DARK STORY AI STUDIO.
3. Chọn Run workflow → Run workflow.
4. Chờ job Deploy Worker to Cloudflare hoàn tất màu xanh.

Từ những lần sau, mỗi commit/push vào nhánh main sẽ tự deploy.

4. KIỂM TRA SAU KHI DEPLOY
Mở:
https://dark-story-ai-studio.toutec-co-jp.workers.dev/api/health

Nếu thấy "ai": true là Workers AI binding đã được nhận. Sau đó mở:
https://dark-story-ai-studio.toutec-co-jp.workers.dev

5. CHI PHÍ VÀ GIỚI HẠN
Workers AI sử dụng hạn mức tài khoản và có thể tính phí theo chính sách Cloudflare hiện hành. Theo dõi usage trong Dashboard. Không tự nâng cấp gói hoặc bật thanh toán nếu chưa được chủ dự án cho phép.

6. GIỚI HẠN PHIÊN BẢN
- Chưa lưu lịch sử vào cơ sở dữ liệu.
- Chưa tự tạo file video hoặc âm thanh.
- Chưa có nghiên cứu web với nguồn trích dẫn độc lập.
- Chưa tự động đăng YouTube/TikTok.
- Phải kiểm tra nội dung AI và quyền sử dụng trước khi xuất bản.

BẢO MẬT: Không gửi API token, mật khẩu, cookie hoặc mã 2FA trong cuộc trò chuyện. Tạo và lưu token trực tiếp trong Cloudflare và GitHub Secrets.