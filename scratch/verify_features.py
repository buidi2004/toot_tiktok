import asyncio
import os
import sys

# Fix import path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.services.ai_service import AIService
from src.services.tts_service import TTSService
from src.services.notifier import Notifier
from src.editor.editor import VideoEditor

async def test_all():
    print("--- 1. Testing AI Service ---")
    ai = AIService()
    translated = ai.translate_and_optimize("Test video caption")
    print("AI Service test completed.")

    print("\n--- 2. Testing TTS Service ---")
    tts = TTSService()
    tts_path = "data/temp/test_voice.mp3"
    if not os.path.exists("data/temp"): os.makedirs("data/temp")
    await tts.text_to_speech("Chào bạn, đây là video kiểm tra.", tts_path)
    print("TTS Service test completed.")

    print("\n--- 3. Testing Video Editor ---")
    editor = VideoEditor()
    # Check if there is any raw video to test
    raw_files = [f for f in os.listdir("data/raw") if f.endswith(".mp4")]
    if raw_files:
        input_v = os.path.join("data/raw", raw_files[0])
        output_v = editor.process_video(input_v, voiceover_file=tts_path, headline="TIÊU ĐỀ KIỂM TRA")
        if output_v and os.path.exists(output_v):
            print(f"Editor Success: {output_v}")
        else:
            print("Editor Failed!")
    else:
        print("Skipping Editor test (no raw video).")

    print("\n--- 4. Testing Notifier ---")
    notifier = Notifier()
    res = notifier.send_message("<b>[TikToBot]</b> Verification test message.")
    print(f"Notifier Result: {res}")

if __name__ == "__main__":
    asyncio.run(test_all())
