# Installation Guide: High-Quality Video Generator

## Prerequisites

- Python 3.8 or higher
- CUDA-capable GPU (recommended, 8GB+ VRAM) or CPU (slower)
- 20GB+ free disk space (for models)
- 16GB+ RAM recommended

## Step-by-Step Installation

### 1. Activate Virtual Environment

```bash
cd /Users/martadellagatta/Desktop/ai_video_generator
source myenv/bin/activate
```

### 2. Install/Update Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Install Additional Dependencies (Optional but Recommended)

For faster inference on GPU:
```bash
# For CUDA (NVIDIA GPUs)
pip install xformers

# For Apple Silicon (M1/M2/M3)
# xformers may not be available, but PyTorch MPS backend works
```

### 4. Install FFmpeg (Required for Final Encoding)

**macOS:**
```bash
brew install ffmpeg
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

**Windows:**
- Download from https://ffmpeg.org/download.html
- Add to PATH

### 5. Verify Installation

Test that all packages are installed:
```bash
python -c "import torch, diffusers, cv2, openai; print('✅ All packages installed!')"
```

Test FFmpeg:
```bash
ffmpeg -version
```

## Model Downloads

Models will be downloaded automatically on first run:
- **Stable Diffusion XL** (~7GB): For initial frame generation
- **Stable Video Diffusion** (~5GB): For video generation
- **Fallback: Text-to-Video MS 1.7B** (~7GB): If SVD fails

**Total disk space needed:** ~20GB for all models

## GPU Setup (Optional but Highly Recommended)

### NVIDIA CUDA

1. Install CUDA Toolkit: https://developer.nvidia.com/cuda-downloads
2. Install cuDNN: https://developer.nvidia.com/cudnn
3. Verify:
```bash
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"
```

### Apple Silicon (M1/M2/M3)

PyTorch with MPS backend is automatically used. No additional setup needed.

## Troubleshooting

### "CUDA out of memory"
- Reduce `num_frames` or `num_inference_steps`
- Use CPU mode (slower)
- Enable CPU offloading: Already handled in code

### "Model download failed"
- Check internet connection
- Increase timeout: `export HF_HUB_DOWNLOAD_TIMEOUT=600`
- Manual download: Visit Hugging Face model pages

### "FFmpeg not found"
- Install FFmpeg (see Step 4)
- Or the code will use OpenCV fallback (lower quality)

### Slow generation on CPU
- This is expected. GPU is 10-100x faster
- Consider using Google Colab (free GPU access)

## Google Colab Setup

If you want to use Google Colab (free GPU):

1. Upload `main_high_quality.py` to Colab
2. Install dependencies:
```python
!pip install diffusers transformers accelerate torch opencv-python openai
!apt-get install ffmpeg
```
3. Run the code in Colab notebook

## Next Steps

Once installed, run:
```bash
python main_high_quality.py
```

See `HOW_TO_RUN_HQ.md` for detailed usage instructions.


