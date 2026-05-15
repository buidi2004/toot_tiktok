# ⚡ Quick Start - 5 phút để chạy bot

## 🚀 Cài đặt nhanh (Windows)

```bash
# 1. Clone project
git clone <repo-url>
cd tiktok-automation-bot

# 2. Tạo virtual environment
python -m venv .venv
.venv\Scripts\activate

# 3. Cài packages
pip install -r requirements.txt
playwright install chromium

# 4. Cài FFmpeg
winget install ffmpeg

# 5. Cấu hình
copy .env.example .env
notepad .env
```

## 📝 Điền vào .env

```env
OPENAI_API_KEY=sk-proj-xxxxx
TELEGRAM_BOT_TOKEN=123456:ABC-xxxxx
TELEGRAM_CHAT_ID=123456789
```

## ⚙️ Cấu hình TikTok Accounts

Mở `src/config.py`:

```python
TIKTOK_ACCOUNTS = [
    {"name": "Kênh 1", "profile_id": "adspower_id_1", "proxy": ""},
]
```

## 🎬 Chạy bot

### Cách 1: Từ file URLs

```bash
# Tạo file urls.txt
echo https://v.douyin.com/iF8Y9988S/ > urls.txt

# Chạy
python src/main.py
```

### Cách 2: Crawl từ profile

```python
from src.crawler.crawler import DouyinCrawler

crawler = DouyinCrawler()
urls = crawler.get_user_video_urls(
    "https://www.douyin.com/user/MS4wLjABAAAA...", 
    max_videos=10
)

with open("urls.txt", "w") as f:
    f.write("\n".join(urls))
```

### Cách 3: Tìm kiếm keyword

```python
from src.crawler.crawler import DouyinCrawler

crawler = DouyinCrawler()
urls = crawler.search_videos("affiliate marketing", max_videos=10)

with open("urls.txt", "w") as f:
    f.write("\n".join(urls))
```

## 🧪 Test trước khi chạy

```bash
python setup.py
```

Nếu tất cả ✓ → Sẵn sàng! 🎉

## 📊 Workflow tự động

```
1. Crawl video từ Douyin (không watermark)
   ↓
2. AI dịch caption sang tiếng Việt
   ↓
3. TTS tạo giọng đọc AI
   ↓
4. FFmpeg chỉnh sửa video (border, filter, headline, voiceover)
   ↓
5. Upload lên TikTok qua Playwright
   ↓
6. Telegram thông báo kết quả
   ↓
7. Auto reply comments bằng AI
```

## 🎯 Tips

- **Warm-up account**: Bot tự động lướt TikTok trước khi đăng
- **Multi-account**: Hỗ trợ nhiều tài khoản song song
- **Anti-ban**: Thêm delay, proxy, random filters
- **Database**: Tự động tracking video đã đăng

## ⚠️ Lưu ý

1. **AdsPower phải đang chạy** (port 50325)
2. **OpenAI cần có credit** (check: platform.openai.com/usage)
3. **Telegram bot phải được start** (nhắn /start cho bot)
4. **Profile ID phải đúng** (copy từ AdsPower)

## 🆘 Gặp lỗi?

```bash
# Kiểm tra FFmpeg
ffmpeg -version

# Kiểm tra Playwright
playwright install chromium

# Kiểm tra AdsPower
curl http://local.adspower.net:50325/status

# Test từng module
python src/services/ai_service.py
python src/services/tts_service.py
```

## 📚 Đọc thêm

- `README.md` - Tài liệu đầy đủ
- `INSTALL.md` - Hướng dẫn cài đặt chi tiết
- `src/config.py` - Tất cả cấu hình

---

**Chúc bạn kiếm tiền thành công! 💰**
