# Personal Brand Video Toolkit (HeyGen)

Skill cho [Claude Code](https://claude.com/claude-code) tự động sản xuất video ngắn (dọc 720x1280) xây dựng thương hiệu cá nhân — avatar AI (HeyGen) nói kịch bản do Claude viết, kèm caption đồng bộ giọng nói và B-roll minh hoạ. Dùng được cho **bất kỳ ngành hàng nào** (không giới hạn 1 lĩnh vực cụ thể).

Đầu ra: 1 file `final.mp4` sẵn sàng đăng. **Không tự đăng bài** — việc đó bạn tự làm.

## Cần chuẩn bị trước

1. **Python 3.10+**
2. **FFmpeg** — cài và thêm vào PATH ([ffmpeg.org/download.html](https://ffmpeg.org/download.html))
3. **Font Montserrat ExtraBold** — cài vào hệ thống (dùng cho text overlay). Trên Windows mặc định script tìm ở `C:\Windows\Fonts\Montserrat-ExtraBold.ttf` — nếu dùng máy khác/hệ điều hành khác, sửa biến `FONT_BOLD` trong `scripts/compose_video.py`.
4. **[Claude Code](https://claude.com/claude-code)** — skill được thiết kế để Claude tự chạy các bước, không phải chạy tay từng lệnh.
5. Cài Python dependencies:
   ```
   pip install -r requirements.txt
   ```

## API key cần có (đều free)

Copy `.env.example` thành `.env`, điền:

- `HEYGEN_API_KEY` — [app.heygen.com](https://app.heygen.com) > Settings > API. Đây là dịch vụ **trả phí theo credit render**, không free hoàn toàn — cần có gói HeyGen đang hoạt động.
- `PEXELS_API_KEY` — [pexels.com/api](https://www.pexels.com/api/) (free)
- `PIXABAY_API_KEY` — [pixabay.com/api/docs](https://pixabay.com/api/docs/) (free, key hiện ngay trên trang docs khi đã đăng nhập)

## Cách dùng

1. Mở thư mục này bằng Claude Code
2. Gõ: *"làm video thương hiệu cá nhân cho ngành [ngành của bạn], chủ đề [chủ đề video]"*
3. Claude sẽ hỏi thêm vài thông tin (tên thương hiệu, avatar/voice ID trên HeyGen, CTA, hashtag...) rồi tự chạy hết pipeline — xem chi tiết từng bước tại [`.claude/skills/personal-brand-video/SKILL.md`](.claude/skills/personal-brand-video/SKILL.md)

Nếu chưa có avatar trên HeyGen: vào [app.heygen.com](https://app.heygen.com), tạo avatar (quay video mẫu hoặc chọn avatar có sẵn), mở avatar đó để lấy `avatar_id`, vào Voice Library lấy `voice_id`.

## Giới hạn đã biết

- Chỉ hỗ trợ **tiếng Việt** (phần align caption dùng Whisper `language="vi")
- Không tự đăng bài lên bất kỳ nền tảng nào — chỉ dừng ở `final.mp4`
- B-roll dạng "đồ hoạ sơ đồ" (nâng cao) cần Claude tự viết script minh hoạ riêng cho từng video — tốn thời gian hơn nhánh mặc định (Pexels/Pixabay stock)

## Cấu trúc

```
.claude/skills/personal-brand-video/SKILL.md   <- quy trình đầy đủ, Claude đọc file này
scripts/                                       <- các script Claude gọi trong quy trình
.env.example                                   <- copy thành .env, điền key riêng của bạn
```
