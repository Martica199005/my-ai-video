# TikTok Upload Guide

## Quick Answer

**Where are videos saved?**
- Location: `outputs/` directory (in the same folder as the script)
- Full path example: `/Users/martadellagatta/Desktop/ai_video_generator/outputs/`

**What format?**
- Format: **MP4** (H.264 codec)
- TikTok-ready videos have `_tiktok` suffix

## Video Specifications

Your generated videos are automatically optimized for TikTok:

✅ **Format**: MP4 (H.264)  
✅ **Vertical Videos**: 1080x1920 pixels (9:16)  
✅ **Horizontal Videos**: 1920x1080 pixels (16:9)  
✅ **Frame Rate**: 30 FPS  
✅ **File Size**: Optimized to stay within limits

## Usage Example

```python
from main import AIVideoGenerator

generator = AIVideoGenerator()

# Generate video optimized for TikTok
video_path = generator.generate_video(
    description="a white cat that reads a book in a living room on a sofa",
    optimize_for_tiktok=True,  # Creates TikTok-ready version
    tiktok_aspect="vertical"    # Use "vertical" for 9:16 or "horizontal" for 16:9
)

print(f"TikTok-ready video: {video_path}")
```

## Output Files

After generation, you'll find:

1. **Original video**: `outputs/video_white_cat_1234567890.mp4`
2. **TikTok-optimized**: `outputs/video_white_cat_1234567890_tiktok.mp4` ← **Upload this one!**

## Uploading to TikTok

1. Open TikTok app or website
2. Click the "+" button to create a new video
3. Select "Upload" 
4. Choose the `*_tiktok.mp4` file from the `outputs/` folder
5. Add your caption, hashtags, and post!

## File Size Limits

- **iOS**: Maximum 287.6 MB
- **Android**: Maximum 72 MB

The script will warn you if the file exceeds these limits, but it's optimized to stay within them.

## Troubleshooting

**Video too large?**
- The script automatically optimizes file size
- If still too large, you can manually compress using video editing software

**Wrong aspect ratio?**
- Use `tiktok_aspect="vertical"` for vertical videos (9:16) - recommended for TikTok
- Use `tiktok_aspect="horizontal"` for horizontal videos (16:9)

**Can't find the output folder?**
- The `outputs/` folder is created automatically in the same directory as `main.py`
- Check: `/Users/martadellagatta/Desktop/ai_video_generator/outputs/`



