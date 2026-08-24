# Upload và làm chung trên GitHub

Thư mục toolkit này đã là một Git repository. Trước khi push, luôn chạy kiểm tra trong `docs/COLLABORATION.md`.

## Cập nhật repository hiện có

```powershell
cd "D:\Agent - Skill\Agent video thương hiệu cá nhân (tạo tool)\distribution\personal-brand-video-toolkit"
git status
python scripts/package_check.py
git add .
git diff --cached --check
git commit -m "feat: add global Forex research and B-roll workflow"
git pull --rebase origin main
git push origin main
```

Repository hiện có thể xem bằng:

```powershell
git remote -v
```

## Dùng repository mới

1. Tạo một repository trống trên GitHub, không thêm README hoặc `.gitignore` từ giao diện.
2. Thay remote:

```powershell
git remote rename origin old-origin
git remote add origin https://github.com/<username>/<repo-name>.git
git push -u origin main
```

Chỉ dùng `git remote set-url origin ...` nếu chắc chắn không cần giữ remote cũ.

## Mời Nhi

Trên GitHub mở `Settings → Collaborators → Add people`, nhập tài khoản GitHub của Nhi và gửi lời mời. Nhi clone repo, tạo `.env` riêng và làm việc trên branch `video/<slug>`.

## Lưu ý bảo mật

- Không upload `.env`, API key, OAuth JSON, cookies, Chrome profile, raw competitor downloads hoặc video render.
- Nếu một token từng bị hiển thị hoặc commit, hãy thu hồi/rotate token trước, sau đó mới tiếp tục.
- GitHub không phải nơi chia sẻ file MP4 dung lượng lớn; dùng Drive cho media và GitHub cho code, skill, JSON spec, brief và tài liệu.
