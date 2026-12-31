# DARK STORY AI STUDIO

Dự án công khai mã nguồn cho nền tảng tạo nội dung truyện kinh dị bằng nhiều vai trò AI Agent.

## Tình trạng hiện tại: AI Agent v1 (Beta)

- Giao diện web tiếng Việt, responsive.
- 9 vai trò AI chạy tuần tự qua Cloudflare Workers AI.
- Đầu ra gồm ý tưởng, kịch bản, biên tập, phân tích tính xác thực, storyboard, âm thanh, timeline dựng, metadata xuất bản và phân tích kênh.
- Chưa có lưu trữ lịch sử lâu dài, tạo file video/âm thanh, nghiên cứu web có trích dẫn, lịch chạy tự động hoặc đăng YouTube/TikTok.

## Triển khai Cloudflare Worker

1. Mở Cloudflare Dashboard → Workers & Pages.
2. Chọn Worker hiện có hoặc tạo Worker mới.
3. Dán toàn bộ nội dung `worker.js` vào trình soạn thảo code.
4. Trong Settings → Bindings, thêm **Workers AI** với biến tên chính xác là `AI`.
5. Deploy.
6. Mở `/api/health` trên tên miền Worker. Cần thấy `"ai":true`.

Model mặc định trong mã: `@cf/zai-org/glm-4.7-flash`. Nếu model không khả dụng trên tài khoản, chọn model đang được Cloudflare Workers AI hỗ trợ và sửa hằng số `MODEL`.

## Chi phí và an toàn

- Ưu tiên gói miễn phí; hạn mức và giá có thể thay đổi theo Cloudflare. Kiểm tra bảng giá/usage hiện hành trước khi chạy thường xuyên.
- Không bật thanh toán hoặc nâng cấp tự động nếu chưa được chủ dự án cho phép.
- Không commit API token, mật khẩu, cookie, mã 2FA hoặc thông tin bí mật.
- Kịch bản do AI tạo cần được con người kiểm tra, đặc biệt các nội dung được giới thiệu là sự kiện có thật.
- Không tự động xuất bản nội dung trong phiên bản này.

## Chạy thử

Nhập một ý tưởng tối thiểu 8 ký tự trên giao diện và nhấn **Chạy 9 AI Agent**.

## License

Chưa chỉ định license. Việc repository công khai không tự động cấp quyền sử dụng, sửa đổi hoặc phân phối lại. Chủ dự án cần chọn và thêm file LICENSE nếu muốn cấp phép mã nguồn mở.