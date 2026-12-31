# DARK STORY AI STUDIO

Dự án công khai mã nguồn cho nền tảng tạo nội dung truyện kinh dị bằng nhiều vai trò AI Agent.

## AI Agent v1 (Beta)

- Giao diện web tiếng Việt, responsive.
- 9 vai trò AI chạy tuần tự qua Cloudflare Workers AI.
- Kết quả gồm kịch bản, biên tập, kiểm tra yêu cầu xác minh, storyboard, âm thanh, timeline dựng và metadata xuất bản.
- Chưa có lưu trữ lịch sử lâu dài, tạo file video/âm thanh, nghiên cứu web có trích dẫn, lịch chạy tự động hoặc đăng YouTube/TikTok.

## Tự động triển khai

Repository đã có cấu hình Wrangler và GitHub Actions. Mỗi lần push lên nhánh `main`, GitHub Actions sẽ deploy Worker bằng Cloudflare Wrangler.

Cần thêm 2 GitHub Actions Secrets tại **Settings → Secrets and variables → Actions**:
- `CLOUDFLARE_API_TOKEN`
- `CLOUDFLARE_ACCOUNT_ID`

Tạo API Token trong Cloudflare với template **Edit Cloudflare Workers**, giới hạn đúng tài khoản cần deploy. Không đưa token vào mã nguồn hoặc chat.

## Cấu hình Cloudflare

- Worker name: `dark-story-ai-studio`
- Entrypoint: `worker.js`
- Workers AI binding: `AI` (đã khai báo trong `wrangler.jsonc`).
- workers.dev: bật.

Sau khi thêm Secrets, vào tab **Actions** của GitHub và chạy workflow **Deploy DARK STORY AI STUDIO** bằng **Run workflow**, hoặc push commit mới lên `main`.

## Kiểm tra

Mở `https://dark-story-ai-studio.toutec-co-jp.workers.dev/api/health`. Kết quả cần có `"ai":true`. Sau đó mở trang gốc và chạy thử một chủ đề ngắn.

## Chi phí và an toàn

Workers AI sử dụng hạn mức và có thể phát sinh phí theo chính sách Cloudflare hiện hành. Kiểm tra usage và giới hạn chi tiêu trong Dashboard; không nâng cấp hoặc bật thanh toán nếu chưa được chủ dự án cho phép. Không có cam kết mọi lượt chạy đều miễn phí.

Nội dung AI cần được con người kiểm tra trước khi xuất bản. Researcher trong bản này không tự xác minh sự kiện bằng nguồn web. Phiên bản hiện tại không tự đăng YouTube/TikTok.

## License

Chưa chỉ định license. Repository công khai không tự động cấp quyền sử dụng, sửa đổi hoặc phân phối lại. Thêm file LICENSE nếu muốn cấp phép mã nguồn mở.