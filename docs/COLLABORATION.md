# Quy trình cộng tác với Nhi

## Thiết lập một lần trên mỗi máy

```powershell
git clone <repo-url>
cd personal-brand-video-toolkit
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
Copy-Item config/brand.example.json config/brand.json
Copy-Item config/competitors.example.json config/competitors.json
```

Mỗi người tự điền `.env` và config local. Không gửi token qua GitHub, chat hoặc file ZIP.

## Phân chia công việc

- Research owner: cập nhật danh sách đối thủ, chạy Apify, deep-analyze ít nhất ba ứng viên và tạo `content_brief.md`.
- Script owner: viết English script từ brief đã duyệt, không mở rộng hoặc sao chép transcript đối thủ.
- Visual owner: tạo B-roll spec, render chart, chọn stock và kiểm tra tính đúng kỹ thuật.
- Carousel owner: chuyển content brief thành 4–7 slide vuông, không chép transcript video thành từng slide.
- Editor/QA owner: caption alignment, broll slots, overlays, compose và visual QA.

Một người có thể giữ nhiều vai trò, nhưng mỗi artifact phải có một owner rõ ràng.

## Branch và commit

Mỗi video dùng branch riêng:

```powershell
git switch main
git pull --rebase origin main
git switch -c video/<slug>
```

Commit theo artifact, ví dụ:

```text
research: add breakout-and-retest brief
script: draft English short
visual: add deterministic chart specs
docs: record QA result
```

Không commit file video/âm thanh/render. Nếu cần chia sẻ media, dùng Drive và đặt link trong file project nhỏ đã được thống nhất.

Blotato, HeyGen, Apify, OAuth và các nền tảng xuất bản phải dùng token trong `.env` local của từng người. Không chia sẻ `.env` giữa hai máy và không đưa token vào JSON spec, prompt, issue hoặc commit.

## Handoff contract

Research → Script:

- `research_brief.json` mới không quá 7 ngày.
- `content_brief.md` có ít nhất ba nguồn ứng viên và một content gap.

Script → Visual:

- `script_scenes.json` và `subtitle_phrases.json` đã duyệt.
- Mỗi đoạn thoại được gắn visual type dự kiến.

Visual → Edit:

- PNG nằm đúng `workspace/charts/<slug>/` trên máy dựng hoặc được chia sẻ qua Drive.
- `broll_slots.json` không có khoảng hở ngoài ý đồ.

Brief → Carousel:

- `carousel_spec.json` dùng cùng promise và thuật ngữ với Reel.
- Mỗi slide có một quan hệ trực quan; ảnh xuất 1080x1080.
- Slide đầu có giá trị độc lập, slide cuối có CTA phù hợp.

Edit → QA:

- Chạy `scripts/validate_video_project.py`.
- Kiểm tra frame tại hook, mỗi B-roll kỹ thuật và CTA.
- Kiểm tra toàn bộ carousel ở kích thước thật và thumbnail điện thoại.
- Xác nhận video dưới 60 giây, caption khớp và không có credential trong `git status`.

## Kiểm tra trước khi push

```powershell
git status --short
git diff --check
git grep -n -I -E "(APIFY_API_TOKEN|HEYGEN_API_KEY|PEXELS_API_KEY|PIXABAY_API_KEY)=" -- ':!*.example'
git ls-files | Select-String -Pattern "(^|/)(\.env|scripts/auth/)|token|client_secret|cookies|\.mp4$|\.wav$"
python scripts/package_check.py
```

Hai lệnh cuối không được trả về credential hoặc media nhạy cảm.
