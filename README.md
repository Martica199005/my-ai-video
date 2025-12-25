# AI Video Generator with LLM

A Python tool that uses Large Language Models (LLMs) to generate enhanced prompts and creates AI-generated videos from text descriptions.

## Features

- 🤖 **LLM-Enhanced Prompts**: Uses OpenAI GPT to transform simple descriptions into detailed, optimized video generation prompts
- 🎬 **Video Generation**: Supports both local models and API-based generation
- 🎨 **High Quality**: Generates cinematic, detailed videos from text descriptions
- 📱 **TikTok Optimized**: Automatically optimizes videos for TikTok upload (format, resolution, frame rate)
- 🔧 **Flexible**: Easy to extend with different video generation backends

## Installation

1. **Clone or download this project**

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Set up API keys** (optional but recommended):
```bash
export OPENAI_API_KEY="your-openai-api-key-here"
export RUNWAY_API_KEY="your-runway-api-key-here"  # Optional
```

Or create a `.env` file:
```
OPENAI_API_KEY=your-openai-api-key-here
RUNWAY_API_KEY=your-runway-api-key-here
```

## Usage

### Basic Usage

```python
from main import AIVideoGenerator

# Initialize the generator
generator = AIVideoGenerator()

# Generate a video (optimized for TikTok by default)
video_path = generator.generate_video(
    description="a white cat that reads a book in a living room on a sofa",
    method="local",  # or "runway" if you have API key
    output_path="outputs/my_video.mp4",
    optimize_for_tiktok=True,  # Creates TikTok-ready version
    tiktok_aspect="vertical"  # "vertical" (9:16) or "horizontal" (16:9)
)
```

### Command Line

Run the example script:
```bash
python main.py
```

### Custom Descriptions

You can generate videos for any description:

```python
generator = AIVideoGenerator()

descriptions = [
    "a white cat that reads a book in a living room on a sofa",
    "a robot dancing in a futuristic city at sunset",
    "a peaceful forest with birds flying overhead",
    "a chef cooking pasta in an Italian kitchen"
]

for desc in descriptions:
    generator.generate_video(desc)
```

## How It Works

1. **Prompt Enhancement**: The LLM (GPT-4) takes your simple description and enhances it with:
   - Visual style details
   - Lighting and atmosphere
   - Camera movement suggestions
   - Quality indicators
   - Scene composition details

2. **Video Generation**: The enhanced prompt is used to generate the video using:
   - **Local Method**: Uses Hugging Face's `text-to-video-ms-1.7b` model (requires GPU for best performance)
   - **Runway Method**: Uses Runway API (requires API key)

3. **TikTok Optimization** (optional): If enabled, the video is automatically:
   - Resized to TikTok-compatible resolution (1080x1920 for vertical or 1920x1080 for horizontal)
   - Re-encoded with H.264 codec at 30 FPS
   - Optimized for file size while maintaining quality

## Requirements

### For Local Generation:
- **GPU recommended** (CUDA-compatible) for faster generation
- At least 8GB VRAM for smooth operation
- CPU will work but will be much slower

### For API Generation:
- Valid API keys for the respective services
- Internet connection

## Output

### Where Videos Are Saved

- **Location**: All videos are saved in the `outputs/` directory (relative to the script location)
- **Format**: MP4 format (compatible with TikTok and most platforms)
- **Naming**: Videos are named with timestamps and descriptions (e.g., `video_white_cat_reading_1234567890.mp4`)

### TikTok Optimization

When `optimize_for_tiktok=True` (default), the script automatically creates a TikTok-ready version:

- **Format**: MP4 with H.264 codec
- **Vertical Videos**: 1080x1920 (9:16 aspect ratio) - preferred for TikTok
- **Horizontal Videos**: 1920x1080 (16:9 aspect ratio)
- **Frame Rate**: 30 FPS
- **File Size**: Optimized to stay within TikTok limits (287 MB for iOS, 72 MB for Android)

The TikTok-optimized video will be saved with a `_tiktok` suffix (e.g., `white_cat_reading_tiktok.mp4`).

**Example output:**
```
outputs/
  ├── video_white_cat_1234567890.mp4          (original)
  └── video_white_cat_1234567890_tiktok.mp4   (TikTok-ready)
```

You can directly upload the `_tiktok.mp4` file to TikTok!

## Example Output

When you run:
```python
generator.generate_video("a white cat that reads a book in a living room on a sofa")
```

The LLM might generate an enhanced prompt like:
> "A cinematic video of a white cat reading a book in a cozy living room, sitting comfortably on a plush sofa. Warm, natural lighting from a nearby window, soft afternoon sunbeams. The cat is focused on the book, turning pages occasionally. The living room has tasteful decor, bookshelves in the background. Shot with shallow depth of field, smooth camera movement, 4k quality, highly detailed, realistic textures."

This enhanced prompt is then used to generate a high-quality video.

## Troubleshooting

### "OpenAI API key not found"
- Set your OpenAI API key as an environment variable or pass it to the constructor
- The script will still work but won't enhance prompts with LLM

### "CUDA out of memory"
- Reduce the number of frames or inference steps
- Use CPU mode (will be slower)
- Close other GPU-intensive applications

### "Model download is slow"
- The model is ~7GB and downloads on first use
- Ensure stable internet connection
- The model is cached after first download

### "ffmpeg not found" (TikTok optimization)
- Install ffmpeg: `brew install ffmpeg` (Mac) or `apt-get install ffmpeg` (Linux)
- Or use the OpenCV fallback (automatic, but may have limited codec support)
- The script will automatically use OpenCV if ffmpeg is not available

### Video quality issues
- Try enhancing the description with more details
- Adjust `num_inference_steps` (higher = better quality but slower)
- Ensure you have sufficient GPU memory

## Advanced Usage

### Custom LLM Prompts

You can modify the system prompt in `generate_enhanced_prompt()` to customize how prompts are enhanced.

### Different Models

You can use different video generation models by modifying the `from_pretrained()` call in `generate_video_local()`.

### Batch Generation

```python
generator = AIVideoGenerator()

descriptions = ["description 1", "description 2", "description 3"]
for desc in descriptions:
    generator.generate_video(desc)
```

## License

This project is provided as-is for educational and personal use.

## Notes

- Video generation can take several minutes, especially on CPU
- Generated videos are typically short (a few seconds)
- Quality depends on the model and your hardware
- For best results, use GPU acceleration

