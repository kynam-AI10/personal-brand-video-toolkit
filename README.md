# Personal Brand Video Toolkit + Global Forex Workflow

Toolkit tự động sản xuất video ngắn dọc bằng HeyGen, Whisper, B-roll và FFmpeg. Repo giữ nguyên workflow thương hiệu cá nhân đã dùng trong thực tế, đồng thời bổ sung một pipeline riêng cho kênh Forex global:

```text
Apify competitor research
→ content brief nguyên bản
→ English script
→ HeyGen avatar
→ Whisper caption alignment
→ Forex infographic/stock B-roll
→ FFmpeg composition
→ final.mp4 + Instagram carousel
```

Đầu ra: 1 file `final.mp4` sẵn sàng đăng. **Không tự đăng bài** — việc đó bạn tự làm.

## Cần chuẩn bị trước

1. **Python 3.10+**
2. **FFmpeg** — cài và thêm vào PATH ([ffmpeg.org/download.html](https://ffmpeg.org/download.html))
3. **Font Montserrat ExtraBold** — cài vào hệ thống hoặc đặt `VIDEO_FONT_BOLD` trong `.env`.
4. **Codex hoặc Claude Code** — skill được đóng gói cho cả hai môi trường.
5. Cài Python dependencies:
   ```
   pip install -r requirements.txt
   ```

## API key cần có (đều free)

Copy `.env.example` thành `.env`, điền:

- `HEYGEN_API_KEY` — [app.heygen.com](https://app.heygen.com) > Settings > API. Đây là dịch vụ **trả phí theo credit render**, không free hoàn toàn — cần có gói HeyGen đang hoạt động.
- `PEXELS_API_KEY` — [pexels.com/api](https://www.pexels.com/api/) (free)
- `PIXABAY_API_KEY` — [pixabay.com/api/docs](https://pixabay.com/api/docs/) (free, key hiện ngay trên trang docs khi đã đăng nhập)
- `APIFY_API_TOKEN` — [console.apify.com](https://console.apify.com/) (dùng cho bước nghiên cứu đối thủ Forex)

Không commit `.env`. Repo chỉ lưu `.env.example`.

## Cách dùng

1. Mở thư mục này bằng Codex hoặc Claude Code
2. Gõ: *"làm video thương hiệu cá nhân cho ngành [ngành của bạn], chủ đề [chủ đề video]"*
3. Claude sẽ hỏi thêm vài thông tin (tên thương hiệu, avatar/voice ID trên HeyGen, CTA, hashtag...) rồi tự chạy hết pipeline — xem chi tiết từng bước tại [`.claude/skills/personal-brand-video/SKILL.md`](.claude/skills/personal-brand-video/SKILL.md)

Nếu chưa có avatar trên HeyGen: vào [app.heygen.com](https://app.heygen.com), tạo avatar, mở avatar để lấy `avatar_id`, rồi lấy `voice_id` trong Voice Library.

## Cách dùng pipeline Forex global

1. Tạo config local:

   ```powershell
   Copy-Item config/competitors.example.json config/competitors.json
   Copy-Item config/brand.example.json config/brand.json
   Copy-Item .env.example .env
   ```

2. Điền token/key vào `.env`, thương hiệu vào `config/brand.json`, và danh sách đối thủ vào `config/competitors.json`.
3. Chạy nghiên cứu:

   ```powershell
   python scripts/research_forex_competitors.py --config config/competitors.json
   ```

4. Trong Codex, yêu cầu: `Dùng $forex-global-video-pipeline làm video Forex global từ research mới nhất.`

Skill sẽ không viết kịch bản nếu chưa có research brief mới. Mỗi topic mặc định tạo hai đầu ra:

- Reel/video 9:16: giữ workflow kịch bản, HeyGen, caption và edit như pipeline anh Công.
- Instagram carousel 1:1: 2–10 slide, mặc định 4–7 slide, dùng visual Forex nền trắng đã chuẩn hóa.

Chart kỹ thuật dùng `$forex-broll-image`; ảnh cuộn dùng `$forex-instagram-carousel`.

Test offline nhanh:

```powershell
python scripts/research_forex_competitors.py --self-test
python scripts/generate_forex_broll.py --self-test
python scripts/generate_forex_carousel.py --self-test
python scripts/validate_video_project.py --self-test
python scripts/package_check.py
```

Ví dụ đã chạy end-to-end nằm tại [`examples/order-flow-from-candles/`](examples/order-flow-from-candles/). Ví dụ chỉ giữ brief, script, subtitle và visual contract; không chứa video, avatar/voice ID hay credential.

## Giới hạn đã biết

- Caption hỗ trợ tiếng Việt, tiếng Anh hoặc tự nhận diện qua `--language`.
- Không tự đăng bài lên bất kỳ nền tảng nào — chỉ dừng ở `final.mp4`
- Apify và HeyGen là dịch vụ có quota/credit; chỉ chạy khi người dùng yêu cầu.

## Cấu trúc

```
.codex/skills/forex-global-video-pipeline/     <- skill điều phối Forex global
.codex/skills/forex-competitor-research/       <- research gate bằng Apify
.codex/skills/forex-broll-image/               <- ảnh B-roll chart kiểu infographic
.codex/skills/forex-instagram-carousel/         <- ảnh cuộn Instagram 1:1
.claude/skills/                                <- entrypoint tương thích Claude Code
config/                                        <- config mẫu, không chứa ID/token thật
templates/                                     <- JSON spec mẫu cho B-roll
scripts/                                       <- các script dùng trong pipeline
examples/order-flow-from-candles/              <- golden example đã test, không có media/key
docs/                                          <- hướng dẫn cộng tác và GitHub
.env.example                                   <- copy thành .env, điền key riêng
```

Đọc [docs/VISUAL_SYSTEM.md](docs/VISUAL_SYSTEM.md) để giữ đồng bộ hình ảnh, [docs/COLLABORATION.md](docs/COLLABORATION.md) trước khi làm chung và [docs/GITHUB_UPLOAD.md](docs/GITHUB_UPLOAD.md) trước khi push.
