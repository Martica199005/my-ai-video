from moviepy.video.io.ImageSequenceClip import ImageSequenceClip
from moviepy.audio.io.AudioFileClip import AudioFileClip

# --- Step 1: Load audio ---
audio = AudioFileClip("snake_voice.mp3")

# --- Step 2: Prepare repeated frames ---
snake_image = "/Users/martadellagatta/Desktop/AI_video_test/img/snake.png"
fps = 2  # frames per second
num_frames = int(audio.duration * fps)
all_images = [snake_image] * num_frames

# --- Step 3: Create video clip ---
clip = ImageSequenceClip(all_images, fps=fps)

# --- Step 4: Resize vertical (TikTok style) using 'resized()' ---
clip = clip.resized(height=1920)

# --- Step 5: Attach audio using 'with_audio()' ---
clip = clip.with_audio(audio)

# --- Step 6: Export video ---
clip.write_videofile("snake_video.mp4", fps=24)
