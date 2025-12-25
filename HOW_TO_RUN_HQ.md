# How to Run: High-Quality Video Generator

## Quick Start

### 1. Activate Virtual Environment

```bash
cd /Users/martadellagatta/Desktop/ai_video_generator
source myenv/bin/activate
```

### 2. Run the Script

```bash
python main_high_quality.py
```

This will generate a video using the default test prompt.

## Custom Usage

### Basic Example

```python
from main_high_quality import HighQualityVideoGenerator

generator = HighQualityVideoGenerator()

video_path = generator.generate_high_quality_video(
    description="A realistic white cat reading a book on a sofa in a cozy living room with soft window light. The cat occasionally blinks and slightly moves its head, ambient camera movement like a handheld shot.",
    output_path="outputs/my_video.mp4",
    num_frames=100,  # Base frames (~4 seconds after interpolation)
    resolution=(1024, 576),  # Width x Height
    fps=24
)
```

### Advanced Options

```python
generator = HighQualityVideoGenerator()

video_path = generator.generate_high_quality_video(
    description="Your video description here",
    output_path="outputs/custom_video.mp4",
    num_frames=150,  # More frames = longer video (150 = ~6 seconds)
    resolution=(1280, 720),  # Higher resolution (720p)
    fps=24,
    enable_interpolation=True,  # Smooth motion
    enable_upscaling=True,  # Enhance resolution
    enable_stabilization=True  # Reduce flickering
)
```

## Parameters Explained

### `description` (required)
- Your video description
- Be detailed for better results
- Example: "A realistic white cat reading a book on a sofa in a cozy living room with soft window light. The cat occasionally blinks and slightly moves its head, ambient camera movement like a handheld shot."

### `output_path` (optional)
- Where to save the video
- Default: `outputs/hq_video_[description]_[timestamp].mp4`

### `num_frames` (default: 100)
- Base number of frames to generate
- After interpolation: ~4 seconds at 24fps
- More frames = longer video but slower generation
- Recommended: 100-200 (4-8 seconds)

### `resolution` (default: (1024, 576))
- Video resolution as (width, height) tuple
- Minimum: (720, 480) - 480p
- Recommended: (1024, 576) - 576p
- Higher: (1280, 720) - 720p
- Note: Higher resolution = slower generation

### `fps` (default: 24)
- Target frame rate
- 24 FPS is cinematic standard
- 30 FPS for smoother motion
- Higher FPS = more interpolated frames

### `enable_interpolation` (default: True)
- Smooths motion between frames
- Creates natural, continuous movement
- **Recommended: Keep enabled**

### `enable_upscaling` (default: True)
- Enhances video resolution
- Applies sharpening
- **Recommended: Keep enabled**

### `enable_stabilization` (default: True)
- Reduces flickering
- Improves temporal consistency
- **Recommended: Keep enabled**

## Processing Pipeline

The code runs through 5 stages:

1. **Base Video Generation** (~5-15 minutes)
   - Generates initial video frames
   - Uses Stable Video Diffusion or fallback model

2. **Frame Interpolation** (~1-2 minutes)
   - Smooths motion between frames
   - Increases frame rate to target FPS

3. **Video Upscaling** (~1-2 minutes)
   - Enhances resolution
   - Applies sharpening

4. **Temporal Stabilization** (~1-2 minutes)
   - Reduces flickering
   - Improves consistency

5. **Final Encoding** (~30 seconds)
   - Encodes to MP4 (H.264)
   - No audio track

**Total time:** ~10-20 minutes on GPU, 30-60 minutes on CPU

## Output Location

Videos are saved in the `outputs/` directory:
```
outputs/
├── realistic_cat_reading.mp4  # Final video
└── temp_realistic_cat_reading/  # Temporary files (can be deleted)
    ├── 01_base.mp4
    ├── 02_interpolated.mp4
    ├── 03_upscaled.mp4
    └── 04_stabilized.mp4
```

## Performance Tips

### For Faster Generation:
- Use GPU (10-100x faster than CPU)
- Reduce `num_frames` (shorter videos)
- Lower resolution (e.g., 720x480)
- Disable optional stages (interpolation, upscaling, stabilization)

### For Better Quality:
- Increase `num_inference_steps` (in code, default 50)
- Use higher resolution (1024x576 or 1280x720)
- Keep all stages enabled
- Use detailed, descriptive prompts

## Troubleshooting

### "Out of memory" error
```python
# Reduce these values:
num_frames=50  # Instead of 100
resolution=(720, 480)  # Instead of (1024, 576)
```

### Video too short
```python
num_frames=200  # More frames = longer video
```

### Video quality not good enough
```python
# In the code, increase:
num_inference_steps=75  # Instead of 50 (in generate_base_video method)
```

### Want to skip stages
```python
video_path = generator.generate_high_quality_video(
    description="...",
    enable_interpolation=False,  # Skip interpolation
    enable_upscaling=False,  # Skip upscaling
    enable_stabilization=False  # Skip stabilization
)
```

## Example Scripts

### Generate Multiple Videos

```python
from main_high_quality import HighQualityVideoGenerator

generator = HighQualityVideoGenerator()

descriptions = [
    "A realistic white cat reading a book on a sofa",
    "A peaceful forest with birds flying overhead",
    "A chef cooking pasta in an Italian kitchen"
]

for i, desc in enumerate(descriptions):
    print(f"\nGenerating video {i+1}/{len(descriptions)}...")
    video = generator.generate_high_quality_video(
        description=desc,
        output_path=f"outputs/video_{i+1}.mp4"
    )
    print(f"✓ Done: {video}")
```

## Next Steps

- Experiment with different prompts
- Adjust resolution and frame count
- Try different models (modify code)
- Add custom post-processing

See `APPROACH_EXPLANATION.md` for technical details about the approach.


