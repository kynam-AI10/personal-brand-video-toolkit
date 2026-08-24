---
name: personal-brand-video
description: Sản xuất video ngắn (dọc 720x1280) xây dựng thương hiệu cá nhân dùng avatar AI HeyGen — cho BẤT KỲ ngành hàng nào (không giới hạn trading/tài chính). Kích hoạt khi user muốn "làm video thương hiệu cá nhân", "tạo video HeyGen cho ngành...", "video giới thiệu chuyên môn dùng avatar AI", hoặc muốn tái sử dụng pipeline avatar+caption+B-roll đã có cho một khách hàng/ngành mới. Quy trình: viết kịch bản theo brief → gọi HeyGen multi-scene → align caption theo Whisper → chọn B-roll (Pexels mặc định, sơ đồ đồ hoạ nâng cao) → ghép video ra file final.mp4. KHÔNG bao gồm đăng bài — đó là việc riêng, ngoài phạm vi skill này.
---

# Video thương hiệu cá nhân (HeyGen) — cho bất kỳ ngành hàng nào

Pipeline này đã chạy thành công qua hàng chục video thật (ngành trading/tài chính), phần lõi kỹ thuật hoàn toàn generic. Skill này tổng quát hoá lại để dùng cho **ngành hàng bất kỳ** (F&B, bất động sản, làm đẹp, giáo dục, coaching...), chỉ cần đổi brief.

**Ngôn ngữ**: pipeline hỗ trợ tiếng Việt, tiếng Anh hoặc tự nhận diện. Skill này dùng `--language vi`; pipeline Forex global dùng `--language en`.

**Trước khi bắt đầu**: các API key dùng chung (`HEYGEN_API_KEY`, `PEXELS_API_KEY`, `PIXABAY_API_KEY`) đọc từ `.env` ở root project. Nếu ngành/khách hàng mới dùng **tài khoản HeyGen khác** (không phải cùng subscription hiện tại), phải hỏi user và tự tay đổi `HEYGEN_API_KEY` trong `.env` trước khi chạy — skill không tự động multi-tenant việc này. `PIXABAY_API_KEY` lấy free tại https://pixabay.com/api/docs/ (không giới hạn số request, 100 req/60s) — nếu `.env` chưa có key này, chỉ cần báo user thêm vào trước khi dùng nhánh Pixabay ở bước 5.

## Bước 0 — Thu thập brief (hỏi user trực tiếp, không cần file config)

Hỏi (hoặc suy ra từ hội thoại) các thông tin sau trước khi viết kịch bản:

1. **Ngành hàng / chủ đề chuyên môn** của thương hiệu cá nhân
2. **Tên thương hiệu, handle** (dùng làm footer video, ví dụ `@tenkênh`)
3. **Chủ đề video này** cụ thể (1 insight/khái niệm/case study)
4. **Avatar ID + Voice ID trên HeyGen** — nếu user chưa có avatar, hướng dẫn họ tạo avatar trên app.heygen.com trước, lấy `avatar_id` (mở avatar → copy ID) và `voice_id` (Voice Library → copy ID). Có thể dùng 1 avatar duy nhất (video đơn giản) hoặc nhiều avatar để rotate qua các scene (ví dụ 3-6 look khác nhau của cùng 1 người, để video đỡ nhàm khi xem nhiều đoạn liên tiếp).
5. **CTA cố định** (câu kêu gọi hành động lặp lại mỗi video, ví dụ "Comment ABC để nhận XYZ")
6. **Hashtag chuẩn** của thương hiệu (dùng cho `meta.json`, việc đăng bài user tự làm riêng)

Sau khi có đủ, tạo folder `workspace/content/<YYYY-MM-DD>/<slug>/` (slug ASCII không dấu từ tiêu đề).

## Bước 1 — Viết kịch bản

Claude tự viết trực tiếp (không cần nguồn Excel/bên ngoài), theo cấu trúc đã kiểm chứng:

- **Hook** (1 câu mở đầu gây chú ý) → **thân bài** (1-2 đoạn insight/giải thích) → **CTA cố định** → **câu chốt** (kêu gọi lưu/chia sẻ/follow)
- **Tổng độ dài ~550–650 ký tự (5–6 câu)** — video HeyGen ở tốc độ đọc bình thường + speed-up 1.2x (bước 2) sẽ ra <60 giây. Đừng chạm sát ngưỡng 59s, thà ngắn hơn còn hơn bị cắt.
- Số/phần trăm viết dạng số trong bản hiển thị (`13 năm`, `50%`), không viết chữ.

Ghi ra 2 file trong folder video:

**`script_scenes.json`** — 1 scene = 1 đoạn = 1 avatar look, dùng cho HeyGen multi-scene:
```json
{
  "scenes": [
    { "label": "hook", "text": "..." },
    { "label": "explanation_1", "text": "..." },
    { "label": "cta_intro", "text": "..." },
    { "label": "outro", "text": "..." }
  ]
}
```

**`subtitle_phrases.json`** — mỗi câu 2 dạng, dùng để align caption chính xác vào audio ở bước 3:
```json
[
  { "spoken": "Xin chào, tôi có mười ba năm kinh nghiệm...", "display": "Xin chào, tôi có 13 năm kinh nghiệm..." }
]
```
- `spoken`: viết đúng như audio đọc ra miệng (số viết chữ) — giúp Whisper word-matching chính xác hơn
- `display`: text hiển thị trong caption (số viết dạng số)

## Bước 2 — Tạo avatar video (HeyGen)

```powershell
$env:PYTHONUTF8=1; python scripts/heygen_generate_multiscene.py "<dir>/script_scenes.json" "<dir>" <slug> "<title>" 0 --avatars "<avatar_id_1>,<avatar_id_2>,..." --voice <voice_id>
```

- `--avatars`, `--voice` là **bắt buộc** (script không có avatar/voice mặc định sẵn — lấy từ bước 0).
- Chỉ cần 1 avatar_id trong `--avatars` nếu muốn video dùng 1 look xuyên suốt (không rotate).
- Poll HeyGen ~4-10 phút cho multi-scene, script tự chờ và download về `<dir>/<title>.mp4`.

Sau khi có video gốc, speed-up 1.2x:
```powershell
ffmpeg -i avatar.mp4 -vf "scale=720:1280,setpts=PTS/1.2" -filter:a "atempo=1.2" avatar_fast.mp4
```

## Bước 3 — Align caption chính xác vào audio

```powershell
python scripts/transcribe_align_news.py <dir>/avatar_fast.mp4 <dir>/subtitle_phrases.json <dir>/timestamps.json <dir>/captions_base.ass <dir>/transcript_raw.txt --language vi
```

Script này (đã fully generic, không đụng gì) chạy Whisper word-level, fuzzy-match từng câu trong `subtitle_phrases.json` vào đúng khoảng audio, in ra `match_score` (0-1) mỗi câu. **Câu nào score <0.85 → nghe lại audio đoạn đó**, có thể avatar đọc lệch kịch bản. Nếu `RuntimeError: Could not align phrase` → sửa `spoken` cho khớp thực tế rồi chạy lại.

## Bước 4 — Tô vàng từ khoá cốt lõi (khuyến nghị, không bắt buộc)

Chọn 2-4 từ khoá cốt lõi của chủ đề video này (khái niệm chính, không phải từ lặp lại chung chung). Viết script nhỏ áp dụng regex, tag **theo từng từ riêng lẻ** (không wrap cả cụm — `generate_captions.py` cắt caption theo nhóm 6 từ, cụm dài có thể bị cắt giữa 2 card):

```python
import re, json
KEYWORDS = ["từ khoá 1", "từ khoá 2"]
pattern = re.compile("|".join(re.escape(k) for k in KEYWORDS), re.IGNORECASE)
def repl(m):
    return " ".join(f"{{\\c&H00FFFF&}}{w}{{\\c&HFFFFFF&}}" for w in m.group(0).split())

data = json.load(open("<dir>/timestamps.json", encoding="utf-8"))
for seg in data:
    seg["text"] = pattern.sub(repl, seg["text"])
json.dump(data, open("<dir>/timestamps_highlighted.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
```

Rồi chạy lại caption generator trên bản đã tô màu:
```powershell
python scripts/generate_captions.py <dir>/timestamps_highlighted.json <dir>/captions.ass
```
(Nếu bỏ qua bước này, đổi tên `captions_base.ass` từ bước 3 thành `captions.ass`.)

## Bước 5 — B-roll (hình minh hoạ chèn giữa video)

**Mặc định — Pexels stock** (chạy được ngay cho mọi ngành hàng):

Với mỗi scene, chọn 1 câu query tiếng Anh mô tả đúng hình ảnh cần minh hoạ, tải về:
```powershell
python scripts/pexels_search.py "<query tiếng Anh>" workspace/charts/<slug>/pexels/<slot_name>.mp4
```
- Nếu Pexels trả về clip ID trùng với clip đã dùng trước đó **trong cùng thương hiệu** → thử đổi hẳn chủ đề query (không chỉ đổi từ đồng nghĩa) trước; nếu vẫn không ra clip mới hoặc Pexels hết kết quả phù hợp, chuyển sang nguồn dự phòng dưới đây.

**Dự phòng — Pixabay** (khi Pexels hết kết quả mới hoặc trùng ID nhiều lần):
```powershell
python scripts/pixabay_search.py "<query tiếng Anh>" workspace/charts/<slug>/pexels/<slot_name>.mp4
```
- Cùng cách gọi và cùng thư mục output (`pexels/`) với Pexels — `compose_video.py` đọc `type: "pexels"` từ thư mục đó, không quan tâm clip lấy từ nguồn nào.
- Khác Pexels, API Pixabay không lọc được orientation trực tiếp — script tự lọc client-side để chỉ lấy clip portrait, nên có thể ít kết quả hơn hoặc trả "No portrait video found" với query quá hẹp; nếu vậy đổi query rộng/khác hướng hơn.
- Kho ảnh/video khác hẳn Pexels (không trùng nguồn) nên rất hợp để tránh lặp B-roll giữa các video liên tiếp của cùng thương hiệu.

**Nâng cao — đồ hoạ sơ đồ (schematic diagram)**: chỉ dùng khi ngành cần giải thích khái niệm kỹ thuật/trừu tượng (tài chính, giáo dục, kỹ thuật...) mà ảnh stock không diễn đạt được. Copy khung code tại [`references/broll_diagram_template.py`](references/broll_diagram_template.py), viết thành `scripts/generate_<slug>_broll.py` riêng cho video này (mỗi video 1 script riêng, không dùng chung 1 file cho nhiều video), điền nội dung minh hoạ cụ thể, chạy để sinh PNG vào `workspace/charts/<slug>/`.

**Viết `broll_slots.json`** — mỗi slot là 1 khoảng thời gian trong video được che bởi B-roll:
```json
{
  "slots": [
    { "name": "slot_01_hook",    "start": 0.0,  "end": 5.2,  "type": "pexels" },
    { "name": "slot_02_concept", "start": 5.2,  "end": 12.4, "type": "chart" }
  ]
}
```
`type: "pexels"` đọc từ `workspace/charts/<slug>/pexels/<name>.mp4`, `type: "chart"` đọc từ `workspace/charts/<slug>/<name>.png` (hoặc `.mp4` nếu có bản animated).

**Bắt buộc**: các slot liền kề phải nối khít nhau — `end` của slot trước = `start` của slot sau. Nếu để hở (kể cả 0.1-3s), avatar gốc sẽ lộ ra chớp nhoáng giữa 2 đoạn B-roll (bug đã gặp thực tế nhiều lần trong pipeline gốc).

## Bước 6 — Text overlay (tiêu đề lớn chồng trên video)

Style đã cố định sẵn trong `compose_video.py` (font Montserrat-ExtraBold, fontsize 60, borderw 5, band nền tối tự giãn theo số dòng) — bước này chỉ cần viết **nội dung**, không cần đụng code:

```json
{
  "overlays": [
    { "text": "CÂU HOOK\nNGẮN GỌN", "start": 0.07, "end": 2.95, "color": "yellow" },
    { "text": "KHÁI NIỆM CHÍNH", "start": 5.2, "end": 9.0, "color": "red" },
    { "text": "Follow ngay!", "start": 40.7, "end": 43.45, "color": "red" }
  ]
}
```
- 1 overlay cho hook mở đầu, 1 overlay riêng cho mỗi khái niệm/case chính (nếu video so sánh N trường hợp thì mỗi trường hợp 1 overlay), 1 overlay CTA/outro.
- **Giữ đầy đủ ý nghĩa** — không cắt ngắn câu để ép vừa 1-2 dòng, cứ chia thêm dòng bằng `\n`, band tự giãn thêm 80px mỗi dòng vượt quá 2.
- Màu có sẵn: `yellow` (trung tính/mặc định), `red` (cảnh báo/tương phản), `green` (tích cực), `white` (trung lập).
- Tránh đặt overlay trùng thời điểm với 1 slot B-roll kiểu `chart` đã tự có tiêu đề bên trong ảnh (gây chồng chữ).

## Bước 7 — Ghép video

```powershell
python scripts/compose_video.py <dir>/avatar_fast.mp4 <dir>/broll_slots.json workspace/charts/<slug> <dir>/captions.ass "<handle thương hiệu>" <dir>/final.mp4 <dir>/text_overlays.json
```
Dùng nguyên script, không cần sửa gì — `footer_text` (tham số thứ 5) chính là handle/tên thương hiệu sẽ hiện ở đáy video suốt clip.

## Bước 8 — meta.json (kết thúc skill tại đây)

Viết `<dir>/meta.json` rồi dừng — skill này chỉ lo tới khi có `final.mp4` sẵn sàng, **không tự đăng bài**. Việc đăng lên Facebook/TikTok/YouTube là bước riêng, ngoài phạm vi skill này (làm thủ công, hoặc dùng script/skill đăng bài khác nếu project đó có sẵn).

```json
{
  "title": "...",
  "slug": "...",
  "date": "YYYY-MM-DD",
  "caption": "Caption đầy đủ cho Facebook/TikTok...",
  "hashtags": "#hashtag1 #hashtag2 ..."
}
```

## Checklist QA trước khi báo hoàn thành

- [ ] Tổng thời lượng video khớp `ffprobe -show_entries format=duration` với timestamp cuối cùng trong `timestamps.json` — không có câu nào bị Whisper bỏ sót
- [ ] Trích frame tại các mốc có overlay/annotation để check bằng mắt (`ffmpeg -ss <t> -frames:v 1 -i final.mp4 frame.png`) — không tràn viền, không đè caption
- [ ] Mọi câu trong `subtitle_phrases.json` có `match_score` ≥ 0.85 (bước 3)
- [ ] `broll_slots.json` không có khoảng hở giữa các slot liền kề
- [ ] Video <60 giây

## Tham khảo thêm

- [`references/broll_diagram_template.py`](references/broll_diagram_template.py) — khung code đồ hoạ sơ đồ (nâng cao, bước 5)
