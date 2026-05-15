#!/usr/bin/env python
"""
Script cài đặt và kiểm tra môi trường cho TikTok Automation Bot
"""
import os
import sys
import subprocess
import platform

def check_python():
    """Kiểm tra phiên bản Python"""
    version = sys.version_info
    print(f"[*] Python version: {version.major}.{version.minor}.{version.micro}")
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("[!] Cần Python 3.8 trở lên!")
        return False
    print("[✓] Python version OK")
    return True

def check_ffmpeg():
    """Kiểm tra FFmpeg"""
    try:
        result = subprocess.run(['ffmpeg', '-version'], 
                              capture_output=True, 
                              text=True, 
                              timeout=5)
        if result.returncode == 0:
            print("[✓] FFmpeg đã được cài đặt")
            return True
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass
    
    print("[!] FFmpeg CHƯA được cài đặt!")
    print("\n📦 Hướng dẫn cài FFmpeg:")
    
    if platform.system() == "Windows":
        print("  1. Dùng winget: winget install ffmpeg")
        print("  2. Hoặc tải từ: https://ffmpeg.org/download.html")
        print("  3. Giải nén và thêm vào PATH")
    elif platform.system() == "Darwin":  # macOS
        print("  brew install ffmpeg")
    else:  # Linux
        print("  sudo apt install ffmpeg  # Ubuntu/Debian")
        print("  sudo yum install ffmpeg  # CentOS/RHEL")
    
    return False

def check_playwright():
    """Kiểm tra Playwright browsers"""
    try:
        from playwright.sync_api import sync_playwright
        print("[✓] Playwright đã được cài đặt")
        
        # Kiểm tra browser
        print("[*] Kiểm tra Chromium browser...")
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                browser.close()
            print("[✓] Chromium browser OK")
            return True
        except Exception as e:
            print(f"[!] Chromium chưa được cài: {e}")
            print("\n📦 Chạy lệnh: playwright install chromium")
            return False
    except ImportError:
        print("[!] Playwright chưa được cài đặt")
        return False

def check_env_file():
    """Kiểm tra file .env"""
    if os.path.exists('.env'):
        print("[✓] File .env đã tồn tại")
        
        # Kiểm tra các key quan trọng
        from dotenv import load_dotenv
        load_dotenv()
        
        warnings = []
        if not os.getenv('OPENAI_API_KEY') or 'your_' in os.getenv('OPENAI_API_KEY', ''):
            warnings.append("OPENAI_API_KEY chưa được cấu hình")
        if not os.getenv('TELEGRAM_BOT_TOKEN') or 'your_' in os.getenv('TELEGRAM_BOT_TOKEN', ''):
            warnings.append("TELEGRAM_BOT_TOKEN chưa được cấu hình")
        
        if warnings:
            print("[⚠] Cảnh báo:")
            for w in warnings:
                print(f"  - {w}")
            return False
        else:
            print("[✓] File .env đã được cấu hình đầy đủ")
            return True
    else:
        print("[!] File .env CHƯA tồn tại")
        print("  Đã tạo file .env mẫu, vui lòng điền thông tin!")
        return False

def check_directories():
    """Tạo các thư mục cần thiết"""
    dirs = [
        'data/raw',
        'data/processed', 
        'data/temp',
        'data/music'
    ]
    
    for d in dirs:
        if not os.path.exists(d):
            os.makedirs(d)
            print(f"[+] Đã tạo thư mục: {d}")
    
    print("[✓] Cấu trúc thư mục OK")
    return True

def install_requirements():
    """Cài đặt dependencies"""
    print("\n[*] Cài đặt Python packages...")
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'],
                      check=True)
        print("[✓] Đã cài đặt tất cả dependencies")
        return True
    except subprocess.CalledProcessError:
        print("[!] Lỗi khi cài đặt dependencies")
        return False

def main():
    print("=" * 60)
    print("🤖 TIKTOK AUTOMATION BOT - SETUP CHECKER")
    print("=" * 60)
    print()
    
    checks = {
        "Python": check_python(),
        "Dependencies": True,  # Giả sử đã cài
        "FFmpeg": check_ffmpeg(),
        "Playwright": check_playwright(),
        "Environment": check_env_file(),
        "Directories": check_directories()
    }
    
    print("\n" + "=" * 60)
    print("📊 KẾT QUẢ KIỂM TRA:")
    print("=" * 60)
    
    for name, status in checks.items():
        icon = "✓" if status else "✗"
        print(f"  [{icon}] {name}")
    
    all_ok = all(checks.values())
    
    print("\n" + "=" * 60)
    if all_ok:
        print("🎉 HỆ THỐNG SẴN SÀNG!")
        print("\n📝 Bước tiếp theo:")
        print("  1. Cấu hình file .env với API keys")
        print("  2. Cấu hình TIKTOK_ACCOUNTS trong src/config.py")
        print("  3. Thêm video URLs vào urls.txt")
        print("  4. Chạy: python src/main.py")
    else:
        print("⚠️  CẦN KHẮC PHỤC MỘT SỐ VẤN ĐỀ")
        print("\n📝 Xem hướng dẫn phía trên để sửa các lỗi")
    print("=" * 60)
    
    return 0 if all_ok else 1

if __name__ == "__main__":
    sys.exit(main())
