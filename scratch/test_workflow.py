import os
import sys
import time
import requests
from unittest.mock import MagicMock

# Ensure src is importable
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.main import TikTokManager

def test_full_workflow():
    print("=== [TEST] STARTING FULL WORKFLOW TEST ===")
    
    # 1. Initialize manager
    manager = TikTokManager()
    
    # 2. Mock BrowserBot
    manager.bot.start_profile = MagicMock(return_value="ws://mock_endpoint")
    manager.bot.warm_up = MagicMock()
    manager.bot.upload_to_tiktok = MagicMock(return_value=True)
    manager.bot.stop_profile = MagicMock()
    manager.bot.reply_comments = MagicMock()
    
    # 3. Mock Editor to avoid FFmpeg dependency error
    manager.editor.process_video = MagicMock(side_effect=lambda in_file, **kwargs: in_file.replace("raw", "processed"))
    
    # 4. Mock Crawler
    video_id = "test_video_123"
    manager.crawler.get_video_id = MagicMock(return_value=video_id)
    
    # Sample direct mp4 for testing (a small open source video)
    sample_mp4 = "https://raw.githubusercontent.com/intel-iot-devkit/sample-videos/master/person-bicycle-car-detection.mp4"
    manager.crawler.get_no_watermark_url = MagicMock(return_value=(sample_mp4, "This is a test #douyin #affiliate"))
    
    test_url = "https://v.douyin.com/mock/"
    test_account = {"name": "Test Channel", "profile_id": "test_id"}
    
    try:
        print(f"[*] Testing with mocked crawler and real sample video...")
        manager.process_one_video(test_url, test_account)
        
        print("\n=== [RESULTS] ===")
        processed_files = os.listdir("data/processed")
        if processed_files:
            print(f"[OK] Success! Created edited video: {processed_files[-1]}")
            # Check if it has voiceover? (Can't check easily but file exists)
        else:
            print("[FAIL] No output video found.")
            
        db = manager.load_db()
        if any(v["url"] == test_url for v in db["videos"]):
            print("[OK] Success! Saved to database.json")
        else:
            print("[FAIL] Not saved to database.")
            
    except Exception as e:
        print(f"[ERROR] Serious error during test: {e}")

if __name__ == "__main__":
    for d in ["data/raw", "data/processed", "data/temp", "data/music"]:
        if not os.path.exists(d): os.makedirs(d)
    
    # Ensure there's a music file
    if not os.listdir("data/music"):
        with open("data/music/test.mp3", "wb") as f: f.write(b"")

    test_full_workflow()
