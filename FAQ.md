# ❓ Câu hỏi thường gặp (FAQ)

## 🔧 Cài đặt

### Q: Cài FFmpeg như thế nào?
**A:** 
- Windows: `winget install ffmpeg`
- Mac: `brew install ffmpeg`
- Linux: `sudo apt install ffmpeg`

### Q: Playwright báo lỗi browser not found?
**A:** Chạy: `playwright install chromium`

### Q: Import error "No module named 'src'"?
**A:** Đảm bảo chạy từ thư mục gốc của project và đã activate virtual environment.

---

## ⚙️ Cấu hình

### Q: Lấy OpenAI API key ở đâu?
**A:** https://platform.openai.com/api-keys - Cần nạp tiền vào account.

### Q: Tạo Telegram bot như thế nào?
**A:** 
1. Nhắn @BotFather trên Telegram
2. Gửi `/newbot`
3. Copy token
4. Lấy Chat ID từ @userinfobot

### Q: AdsPower profile ID là gì?
**A:** Mở AdsPower → Click profile → Copy "User ID"

### Q: Có thể dùng GoLogin thay AdsPower không?
**A:** Có, nhưng cần chỉnh code trong `browser_bot.py`

---

## 🎬 Sử dụng

### Q: Làm sao crawl video từ profile user?
**A:**
```python
from src.crawler.crawler import DouyinCrawler
crawler = DouyinCrawler()
urls = crawler.get_user_video_urls("profile_url", max_videos=50)
```

### Q: Tìm video theo keyword?
**A:**
```python
urls = crawler.search_videos("affiliate marketing", max_videos=20)
```

### Q: Thay đổi giọng TTS?
**A:** Trong `src/services/tts_service.py`:
```python
TTSService(voice="vi-VN-NamMinhNeural")  # Giọng nam
```

### Q: Tùy chỉnh video editing?
**A:** Chỉnh trong `src/editor/editor.py` - có thể thay đổi filters, border, headline style.

---

## 🐛 Lỗi thường gặp

### Q: "FFmpeg not found"?
**A:** FFmpeg chưa được thêm vào PATH. Cài lại và restart terminal.

### Q: "AdsPower connection failed"?
**A:** 
- Đảm bảo AdsPower đang chạy
- Kiểm tra port: http://local.adspower.net:50325
- Restart AdsPower

### Q: "OpenAI API error 401"?
**A:** 
- Kiểm tra API key trong .env
- Đảm bảo đã nạp tiền: https://platform.openai.com/billing

### Q: Upload TikTok thất bại?
**A:**
- Kiểm tra profile đã login TikTok chưa
- Thử upload thủ công 1 lần để verify account
- Kiểm tra selector trong `browser_bot.py` (TikTok có thể thay đổi UI)

### Q: Video bị lỗi sau khi edit?
**A:**
- Kiểm tra FFmpeg version: `ffmpeg -version`
- Thử giảm CRF trong config (tăng chất lượng)
- Kiểm tra file nhạc nền có hợp lệ không

---

## 🔒 Bảo mật

### Q: Có an toàn không?
**A:** 
- Dùng proxy cho mỗi account
- Thêm delay giữa các lần upload
- Warm-up account trước khi đăng
- Không spam quá nhiều video/ngày

### Q: Có bị ban không?
**A:** Nếu tuân thủ:
- Không upload quá 5-10 video/ngày/account
- Dùng proxy riêng
- Warm-up đầy đủ
- Nội dung không vi phạm

### Q: API keys có bị lộ không?
**A:** 
- File .env đã được thêm vào .gitignore
- KHÔNG commit .env lên Git
- Dùng environment variables trên server

---

## 💰 Chi phí

### Q: Tốn bao nhiêu tiền?
**A:**
- OpenAI: ~$0.01-0.05/video (GPT-4)
- Edge-TTS: Miễn phí
- AdsPower: $9-50/tháng (tùy số profile)
- Proxy: $5-20/tháng/proxy

### Q: Có thể chạy miễn phí không?
**A:** Có thể bỏ AI features:
- Dùng caption gốc (không dịch)
- Không dùng TTS
- Chỉ dùng video editing

---

## 📊 Performance

### Q: Xử lý được bao nhiêu video/giờ?
**A:** ~5-10 video/giờ (tùy độ dài video và số account)

### Q: Có thể chạy nhiều account cùng lúc?
**A:** Có, chỉnh `MAX_THREADS` trong `config.py`

### Q: Cần cấu hình máy gì?
**A:**
- CPU: 4 cores+
- RAM: 8GB+
- Disk: 50GB+ (cho video)
- Internet: Stable connection

---

## 🆘 Hỗ trợ

### Q: Gặp lỗi không có trong FAQ?
**A:** Mở issue trên GitHub với:
- Log lỗi đầy đủ
- Các bước tái hiện
- Môi trường (OS, Python version)

### Q: Muốn thêm tính năng mới?
**A:** Mở feature request trên GitHub hoặc tự code và tạo Pull Request!

---

**Không tìm thấy câu trả lời? Mở issue trên GitHub!** 🙏
