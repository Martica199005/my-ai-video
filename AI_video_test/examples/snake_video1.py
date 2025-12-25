# Minimal dependencies version - NO MOVIEPY!
# Install: pip install opencv-python librosa numpy pillow

import cv2
import numpy as np
from PIL import Image
import librosa
import subprocess
import os
import sys

def check_ffmpeg():
    """Check if ffmpeg is installed"""
    try:
        result = subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True, text=True)
        print(f"✅ FFmpeg found: {result.stdout.split()[2]}")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        print(f"❌ FFmpeg not found: {e}")
        return False

def create_talking_snake(image_path, audio_path, output_path):
    """
    Creates talking snake animation without moviepy
    """
    print("🐍 Starting snake animation...")
    
    # Check ffmpeg first
    if not check_ffmpeg():
        print("❌ FFmpeg is not installed!")
        print("\n📥 Install FFmpeg:")
        print("  Mac: brew install ffmpeg")
        print("  Windows: Download from https://ffmpeg.org")
        print("  Linux: sudo apt install ffmpeg")
        return
    
    # Load image
    print("📸 Loading image...")
    img = cv2.imread(image_path, cv2.IMREAD_UNCHANGED)
    if img is None:
        print(f"❌ Could not load image: {image_path}")
        return
    
    height, width = img.shape[:2]
    print(f"   Image size: {width}x{height}")
    
    # Load audio
    print("🎵 Analyzing audio...")
    try:
        y, sr = librosa.load(audio_path)
        duration = librosa.get_duration(y=y, sr=sr)
        print(f"   Duration: {duration:.2f} seconds")
    except Exception as e:
        print(f"❌ Could not load audio: {e}")
        return
    
    # Calculate volume envelope
    hop_length = 512
    rms = librosa.feature.rms(y=y, hop_length=hop_length)[0]
    
    print(f"   RMS values - min: {rms.min():.4f}, max: {rms.max():.4f}, mean: {rms.mean():.4f}")
    
    # Video parameters
    fps = 25
    num_frames = int(duration * fps)
    
    # Resample RMS to match frames
    frame_indices = np.linspace(0, len(rms) - 1, num_frames)
    rms_resampled = np.interp(frame_indices, np.arange(len(rms)), rms)
    rms_resampled = (rms_resampled - rms_resampled.min()) / (rms_resampled.max() - rms_resampled.min() + 1e-8)
    
    # Count how many frames will have movement
    movement_frames = np.sum(rms_resampled > 0.1)
    print(f"   Frames with movement: {movement_frames}/{num_frames} ({movement_frames/num_frames*100:.1f}%)")
    
    # Mouth region coordinates (adjust for your snake!)
    mouth_center_y = int(height * 0.34)
    mouth_center_x = int(width * 0.50)
    mouth_height = int(height * 0.08)
    mouth_width = int(width * 0.20)
    
    # Create temporary video file
    temp_video = 'temp_snake_video.avi'
    
    # Video writer
    fourcc = cv2.VideoWriter_fourcc(*'XVID')
    out = cv2.VideoWriter(temp_video, fourcc, fps, (width, height))
    
    print(f"🎬 Generating {num_frames} frames...")
    
    frames_with_movement = 0
    for i in range(num_frames):
        # Copy frame
        frame = img.copy()
        
        # Calculate mouth movement
        mouth_open = int(rms_resampled[i] * 10)
        
        if mouth_open > 1:
            frames_with_movement += 1
            y1 = mouth_center_y
            y2 = mouth_center_y + mouth_height
            x1 = mouth_center_x - mouth_width // 2
            x2 = mouth_center_x + mouth_width // 2
            
            # Ensure boundaries
            y1, y2 = max(0, y1), min(height, y2)
            x1, x2 = max(0, x1), min(width, x2)
            
            # Extract and stretch mouth
            mouth_region = frame[y1:y2, x1:x2].copy()
            new_height = mouth_height + mouth_open
            
            if new_height > 0 and mouth_width > 0:
                stretched = cv2.resize(mouth_region, (mouth_width, new_height))
                y_end = min(y1 + new_height, height)
                frame[y1:y_end, x1:x2] = stretched[:y_end - y1, :]
        
        # Convert to BGR if needed
        if len(frame.shape) == 3 and frame.shape[2] == 4:
            frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
        
        out.write(frame)
        
        if (i + 1) % 25 == 0:
            print(f"   Progress: {i + 1}/{num_frames} frames ({(i+1)/num_frames*100:.1f}%)")
    
    out.release()
    print(f"✅ Frames complete! {frames_with_movement} frames had mouth movement")
    
    # Combine with audio using ffmpeg
    print("🎵 Adding audio with FFmpeg...")
    print(f"   Command: ffmpeg -i {temp_video} -i {audio_path} -> {output_path}")
    
    # First, let's check if both files exist
    if not os.path.exists(temp_video):
        print(f"❌ Temp video not found: {temp_video}")
        return
    if not os.path.exists(audio_path):
        print(f"❌ Audio file not found: {audio_path}")
        return
    
    # Try different FFmpeg approaches
    attempts = [
        # Attempt 1: Maximum compatibility (H.264 baseline, AAC)
        {
            'name': 'Maximum compatibility (recommended)',
            'cmd': ['ffmpeg', '-y', '-i', temp_video, '-i', audio_path,
                   '-c:v', 'libx264', '-profile:v', 'baseline', '-level', '3.0',
                   '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '23',
                   '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2',
                   '-shortest', '-movflags', '+faststart', output_path]
        },
        # Attempt 2: Copy video, encode audio
        {
            'name': 'Copy video + encode audio',
            'cmd': ['ffmpeg', '-y', '-i', temp_video, '-i', audio_path, 
                   '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', output_path]
        },
        # Attempt 3: Encode everything
        {
            'name': 'Encode video + audio',
            'cmd': ['ffmpeg', '-y', '-i', temp_video, '-i', audio_path,
                   '-c:v', 'libx264', '-preset', 'medium', '-crf', '23',
                   '-c:a', 'aac', '-b:a', '192k', '-shortest', '-pix_fmt', 'yuv420p', output_path]
        }
    ]
    
    success = False
    for attempt in attempts:
        print(f"\n   Trying: {attempt['name']}...")
        try:
            result = subprocess.run(attempt['cmd'], capture_output=True, text=True, timeout=60)
            
            if result.returncode == 0 and os.path.exists(output_path):
                # Verify the output has audio
                check_cmd = ['ffprobe', '-v', 'error', '-show_entries', 
                           'stream=codec_type', '-of', 'default=noprint_wrappers=1', output_path]
                probe = subprocess.run(check_cmd, capture_output=True, text=True)
                
                has_video = 'codec_type=video' in probe.stdout
                has_audio = 'codec_type=audio' in probe.stdout
                
                print(f"   Result: Video={has_video}, Audio={has_audio}")
                
                if has_video and has_audio:
                    size_mb = os.path.getsize(output_path) / (1024 * 1024)
                    print(f"\n🎉 SUCCESS! Video with audio saved to: {output_path}")
                    print(f"   File size: {size_mb:.2f} MB")
                    success = True
                    break
                else:
                    print(f"   ⚠️  Output missing audio stream")
            else:
                print(f"   Failed: {result.stderr[:200]}")
        except subprocess.TimeoutExpired:
            print(f"   Timeout - trying next method...")
        except Exception as e:
            print(f"   Error: {e}")
    
    if not success:
        print(f"\n❌ All FFmpeg attempts failed")
        print(f"   Temp video saved as: {temp_video}")
        print(f"   You can manually combine with: ffmpeg -i {temp_video} -i {audio_path} -c:v libx264 -c:a aac output.mp4")
        return
    
    # Cleanup temp file
    if os.path.exists(temp_video):
        os.remove(temp_video)
        print("🧹 Cleaned up temporary files")

if __name__ == "__main__":
    # File paths
    image_path = "/Users/martadellagatta/Desktop/AI_video_test/img/your_snake.png"
    audio_path = "snake_voice.mp3"
    output_path = "snake_talking_finalwtf.mp4"
    
    # Check files exist
    if not os.path.exists(image_path):
        print(f"❌ Image not found: {image_path}")
        sys.exit(1)
    
    if not os.path.exists(audio_path):
        print(f"❌ Audio not found: {audio_path}")
        sys.exit(1)
    
    # Run
    create_talking_snake(image_path, audio_path, output_path)