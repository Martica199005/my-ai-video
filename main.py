"""
AI Video Generator using LLM
Generates videos from text descriptions using LLM-enhanced prompts and video generation APIs
"""

import os
import time
from typing import Optional, Literal
from openai import OpenAI
import requests
from pathlib import Path
import subprocess


class AIVideoGenerator:
    """Main class for generating AI videos using LLM prompts"""
    
    def __init__(self, openai_api_key: Optional[str] = None, runway_api_key: Optional[str] = None):
        """
        Initialize the AI Video Generator
        
        Args:
            openai_api_key: OpenAI API key for LLM prompt generation
            runway_api_key: Runway API key for video generation (optional)
        """
        self.openai_api_key = openai_api_key or os.getenv("OPENAI_API_KEY")
        self.runway_api_key = runway_api_key or os.getenv("RUNWAY_API_KEY")
        
        if self.openai_api_key:
            self.llm_client = OpenAI(api_key=self.openai_api_key)
        else:
            self.llm_client = None
            print("Warning: OpenAI API key not found. LLM prompt enhancement will be disabled.")
    
    def generate_enhanced_prompt(self, user_description: str) -> str:
        """
        Use LLM to generate an enhanced, detailed video prompt from user description
        
        Args:
            user_description: Simple description from user (e.g., "white cat reading a book")
            
        Returns:
            Enhanced prompt optimized for video generation
        """
        if not self.llm_client:
            # Fallback to basic prompt if LLM is not available
            return f"A high-quality video of {user_description}, cinematic lighting, detailed, 4k"
        
        system_prompt = """You are an expert at creating detailed video generation prompts. 
        Transform simple descriptions into rich, detailed prompts that will produce high-quality videos.
        Include details about:
        - Visual style (cinematic, realistic, etc.)
        - Lighting and atmosphere
        - Camera movement and framing
        - Quality indicators (4k, high quality, detailed)
        - Scene composition
        
        Keep the prompt concise but descriptive, optimized for AI video generation models."""
        
        try:
            response = self.llm_client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Create a detailed video generation prompt for: {user_description}"}
                ],
                temperature=0.7,
                max_tokens=200
            )
            
            enhanced_prompt = response.choices[0].message.content.strip()
            print(f"✓ Enhanced prompt generated: {enhanced_prompt}")
            return enhanced_prompt
            
        except Exception as e:
            print(f"Error generating enhanced prompt: {e}")
            return f"A high-quality video of {user_description}, cinematic lighting, detailed, 4k"
    
    def generate_video_runway(self, prompt: str, output_path: str = "outputs/generated_video.mp4") -> Optional[str]:
        """
        Generate video using Runway API
        
        Args:
            prompt: Video generation prompt
            output_path: Path to save the generated video
            
        Returns:
            Path to generated video if successful, None otherwise
        """
        if not self.runway_api_key:
            print("Runway API key not found. Skipping Runway generation.")
            return None
        
        print("Generating video using Runway API...")
        
        # Runway API endpoint
        url = "https://api.runwayml.com/v1/image-to-video"
        
        headers = {
            "Authorization": f"Bearer {self.runway_api_key}",
            "Content-Type": "application/json"
        }
        
        # Note: Runway API may require an image input for image-to-video
        # For text-to-video, you might need to use a different endpoint
        # This is a placeholder structure - adjust based on actual Runway API docs
        
        try:
            # This is a simplified example - actual implementation depends on Runway API
            print("Note: Runway API integration requires specific setup. Please check Runway API documentation.")
            return None
        except Exception as e:
            print(f"Error generating video with Runway: {e}")
            return None
    
    def generate_video_local(self, prompt: str, output_path: str = "outputs/generated_video.mp4", 
                            model: str = "zeroscope_xl", num_frames: int = 24, num_inference_steps: int = 50) -> Optional[str]:
        """
        Generate video using local models (diffusers library)
        
        Args:
            prompt: Video generation prompt
            output_path: Path to save the generated video
            model: Model to use - "zeroscope_xl" (best quality) or "zeroscope_576w" (faster)
            num_frames: Number of frames to generate (24 for XL, 16 for 576w)
            num_inference_steps: Number of inference steps (50 for XL, 40 for 576w)
            
        Returns:
            Path to generated video if successful, None otherwise
        """
        try:
            import torch
            from diffusers import DiffusionPipeline, DPMSolverMultistepScheduler
            from diffusers.utils import export_to_video
            import numpy as np
            
            print("Loading high-quality video generation model...")
            print("This may take a few minutes on first run (model download ~4-8GB)...")
            
            # Use Zeroscope v2 576w for text-to-video (XL is video-to-video only)
            # For best quality, we use 576w with higher settings
            # Check device to adjust defaults for memory constraints
            device_check = "mps" if torch.backends.mps.is_available() else ("cuda" if torch.cuda.is_available() else "cpu")
            
            if model == "zeroscope_xl":
                # Use 576w with high quality settings instead (XL is video-to-video)
                model_id = "cerspense/zeroscope_v2_576w"
                # Reduce frames on MPS to avoid memory issues (12 frames for MPS, 24 for CUDA/CPU)
                default_frames = 12 if device_check == "mps" else 24
                default_steps = 50
                print("Note: Using Zeroscope v2 576w with high quality settings (XL is video-to-video only)")
            else:  # zeroscope_576w - faster but lower quality
                model_id = "cerspense/zeroscope_v2_576w"
                default_frames = 12 if device_check == "mps" else 24
                default_steps = 40
            
            # Override with defaults if not provided
            num_frames = num_frames if num_frames else default_frames
            num_inference_steps = num_inference_steps if num_inference_steps else default_steps
            
            # Load the text-to-video model - use TextToVideoSDPipeline for Zeroscope
            print(f"Loading model: {model_id}")
            from diffusers import TextToVideoSDPipeline
            pipe = TextToVideoSDPipeline.from_pretrained(
                model_id,
                torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32
            )
            
            # Configure scheduler for better quality
            pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config)
            
            # Enable aggressive memory-efficient optimizations
            # Sequential CPU offload is more memory-efficient than regular CPU offload
            try:
                pipe.enable_sequential_cpu_offload()
                print("✓ Sequential CPU offload enabled (aggressive memory optimization)")
            except:
                # Fallback to regular CPU offload
                pipe.enable_model_cpu_offload()
                print("✓ CPU offload enabled")
            
            # Enable xformers memory-efficient attention (requires xformers library)
            try:
                pipe.enable_xformers_memory_efficient_attention()
                print("✓ XFormers memory-efficient attention enabled")
            except Exception as e:
                print(f"Note: XFormers not available ({e}). Install with: pip install xformers")
            
            # Adjust resolution for memory constraints (lower resolution = less memory)
            # On Apple Silicon/MPS, use smaller resolution
            device = "mps" if torch.backends.mps.is_available() else ("cuda" if torch.cuda.is_available() else "cpu")
            if device == "mps":
                height, width = 256, 448  # Even smaller resolution for MPS memory constraints
                print("Using reduced resolution (448x256) for MPS memory optimization")
            else:
                height, width = 576, 1024  # Standard resolution
            
            print(f"\nGenerating video with prompt: {prompt}")
            print(f"Frames: {num_frames}, Steps: {num_inference_steps}, Resolution: {width}x{height}")
            print("This may take several minutes...")
            
            # Generate video with higher quality settings
            output = pipe(
                prompt,
                num_inference_steps=num_inference_steps,
                num_frames=num_frames,
                height=height,
                width=width,
                guidance_scale=17.5  # Higher guidance for better prompt adherence
            )
            
            # Process frames
            video_frames = []
            for frame in output.frames[0]:
                arr = np.array(frame)
                
                # Ensure proper format
                if arr.dtype == np.float32 or arr.dtype == np.float64:
                    arr = (arr * 255).astype(np.uint8)
                else:
                    arr = arr.astype(np.uint8)
                
                video_frames.append(arr)
            
            # Create output directory if it doesn't exist
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            
            # Export video
            video_path = export_to_video(video_frames, output_video_path=output_path, fps=8)
            print(f"✓ Video generated successfully: {video_path}")
            
            # Optimize for TikTok if requested
            return video_path
            
        except ImportError:
            print("Error: diffusers library not installed. Install it with: pip install diffusers transformers accelerate")
            return None
        except Exception as e:
            print(f"Error generating video locally: {e}")
            return None
    
    def optimize_for_tiktok(self, input_path: str, output_path: Optional[str] = None, 
                           aspect_ratio: Literal["vertical", "horizontal"] = "vertical") -> Optional[str]:
        """
        Optimize video for TikTok upload
        
        TikTok Requirements:
        - Format: MP4 (H.264 codec)
        - Vertical: 1080x1920 (9:16) - preferred
        - Horizontal: 1920x1080 (16:9)
        - Frame rate: 30 FPS
        - Max file size: 287 MB (iOS) / 72 MB (Android)
        
        Args:
            input_path: Path to the input video
            output_path: Path for optimized video (default: adds _tiktok suffix)
            aspect_ratio: "vertical" (9:16) or "horizontal" (16:9)
            
        Returns:
            Path to optimized video if successful, None otherwise
        """
        if not os.path.exists(input_path):
            print(f"Error: Input video not found: {input_path}")
            return None
        
        if not output_path:
            base_path = Path(input_path)
            output_path = str(base_path.parent / f"{base_path.stem}_tiktok{base_path.suffix}")
        
        # Determine resolution based on aspect ratio
        if aspect_ratio == "vertical":
            resolution = "1080x1920"  # 9:16 for TikTok vertical
        else:
            resolution = "1920x1080"  # 16:9 for horizontal
        
        print(f"\nOptimizing video for TikTok ({resolution}, 30fps, H.264)...")
        
        try:
            # Use ffmpeg to optimize video
            # Check if ffmpeg is available
            try:
                subprocess.run(["ffmpeg", "-version"], capture_output=True, check=True)
            except (subprocess.CalledProcessError, FileNotFoundError):
                print("Warning: ffmpeg not found. Using OpenCV fallback (may have limited codec support).")
                return self._optimize_with_opencv(input_path, output_path, resolution)
            
            # FFmpeg command for TikTok optimization
            ffmpeg_cmd = [
                "ffmpeg",
                "-i", input_path,
                "-vf", f"scale={resolution.split('x')[0]}:{resolution.split('x')[1]}:force_original_aspect_ratio=decrease,pad={resolution.split('x')[0]}:{resolution.split('x')[1]}:(ow-iw)/2:(oh-ih)/2",
                "-c:v", "libx264",
                "-preset", "medium",
                "-crf", "23",  # Good quality/size balance
                "-r", "30",  # 30 FPS
                "-c:a", "aac",
                "-b:a", "128k",
                "-movflags", "+faststart",  # Optimize for web streaming
                "-y",  # Overwrite output file
                output_path
            ]
            
            result = subprocess.run(ffmpeg_cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                file_size = os.path.getsize(output_path) / (1024 * 1024)  # Size in MB
                print(f"✓ Video optimized for TikTok: {output_path}")
                print(f"  File size: {file_size:.2f} MB")
                if file_size > 287:
                    print(f"  ⚠ Warning: File size exceeds TikTok's 287 MB limit for iOS")
                elif file_size > 72:
                    print(f"  ⚠ Note: File size exceeds 72 MB Android limit (iOS upload OK)")
                return output_path
            else:
                print(f"FFmpeg error: {result.stderr}")
                return self._optimize_with_opencv(input_path, output_path, resolution)
                
        except Exception as e:
            print(f"Error optimizing video: {e}")
            print("Falling back to OpenCV optimization...")
            return self._optimize_with_opencv(input_path, output_path, resolution)
    
    def _optimize_with_opencv(self, input_path: str, output_path: str, resolution: str) -> Optional[str]:
        """Fallback optimization using OpenCV"""
        try:
            import cv2
            
            width, height = map(int, resolution.split('x'))
            
            cap = cv2.VideoCapture(input_path)
            if not cap.isOpened():
                print("Error: Could not open input video")
                return None
            
            # Get video properties
            fps = cap.get(cv2.CAP_PROP_FPS)
            if fps < 30:
                fps = 30  # Set to 30 FPS for TikTok
            
            # Create video writer
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
            
            print("Processing frames...")
            frame_count = 0
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Resize and pad frame to target resolution
                h, w = frame.shape[:2]
                scale = min(width / w, height / h)
                new_w, new_h = int(w * scale), int(h * scale)
                resized = cv2.resize(frame, (new_w, new_h))
                
                # Create padded frame
                padded = cv2.copyMakeBorder(
                    resized,
                    (height - new_h) // 2, (height - new_h) - (height - new_h) // 2,
                    (width - new_w) // 2, (width - new_w) - (width - new_w) // 2,
                    cv2.BORDER_CONSTANT, value=[0, 0, 0]
                )
                
                out.write(padded)
                frame_count += 1
            
            cap.release()
            out.release()
            
            file_size = os.path.getsize(output_path) / (1024 * 1024)
            print(f"✓ Video optimized (OpenCV): {output_path}")
            print(f"  File size: {file_size:.2f} MB")
            return output_path
            
        except ImportError:
            print("Error: OpenCV not installed. Install with: pip install opencv-python")
            return None
        except Exception as e:
            print(f"Error with OpenCV optimization: {e}")
            return None
    
    def generate_video(self, description: str, method: str = "local", output_path: Optional[str] = None, 
                      optimize_for_tiktok: bool = True, tiktok_aspect: Literal["vertical", "horizontal"] = "vertical",
                      quality: Literal["high", "medium"] = "high") -> Optional[str]:
        """
        Main method to generate video from description
        
        Args:
            description: User's video description (e.g., "white cat reading a book in a living room on a sofa")
            method: Generation method - "local" or "runway"
            output_path: Optional custom output path
            optimize_for_tiktok: If True, creates a TikTok-optimized version
            tiktok_aspect: TikTok aspect ratio - "vertical" (9:16) or "horizontal" (16:9)
            quality: Video quality - "high" (Zeroscope XL, 50 steps, 24 frames) or "medium" (Zeroscope 576w, 40 steps, 24 frames)
            
        Returns:
            Path to generated video if successful, None otherwise
        """
        print(f"\n{'='*60}")
        print("AI Video Generator - High Quality Mode")
        print(f"{'='*60}\n")
        
        # Generate enhanced prompt using LLM
        print("Step 1: Generating enhanced prompt with LLM...")
        enhanced_prompt = self.generate_enhanced_prompt(description)
        
        # Set output path
        if not output_path:
            timestamp = int(time.time())
            safe_description = "".join(c for c in description[:30] if c.isalnum() or c in (' ', '-', '_')).strip().replace(' ', '_')
            output_path = f"outputs/video_{safe_description}_{timestamp}.mp4"
        
        # Generate video
        print(f"\nStep 2: Generating video using {method} method ({quality} quality)...")
        if method == "runway":
            video_path = self.generate_video_runway(enhanced_prompt, output_path)
        else:
            # Check device to adjust frames for memory constraints
            try:
                import torch
                device_check = "mps" if torch.backends.mps.is_available() else ("cuda" if torch.cuda.is_available() else "cpu")
                # Reduce frames on MPS to avoid memory issues
                frames_for_device = 12 if device_check == "mps" else 24
            except:
                frames_for_device = 16  # Safe default
            
            # Use high quality settings
            if quality == "high":
                video_path = self.generate_video_local(
                    enhanced_prompt, 
                    output_path,
                    model="zeroscope_xl",
                    num_frames=frames_for_device,
                    num_inference_steps=50
                )
            else:  # medium
                video_path = self.generate_video_local(
                    enhanced_prompt,
                    output_path,
                    model="zeroscope_576w",
                    num_frames=frames_for_device,
                    num_inference_steps=40
                )
        
        if video_path:
            print(f"\n{'='*60}")
            print(f"✓ Success! Video saved to: {video_path}")
            print(f"  Location: {os.path.abspath(video_path)}")
            print(f"  Format: MP4")
            
            # Optimize for TikTok if requested
            if optimize_for_tiktok:
                print(f"\nStep 3: Optimizing for TikTok upload...")
                tiktok_path = self.optimize_for_tiktok(video_path, aspect_ratio=tiktok_aspect)
                if tiktok_path:
                    print(f"\n{'='*60}")
                    print(f"✓ TikTok-optimized video: {tiktok_path}")
                    print(f"  Location: {os.path.abspath(tiktok_path)}")
                    print(f"  Format: MP4 (H.264, 30fps)")
                    print(f"{'='*60}\n")
                    return tiktok_path
            
            print(f"{'='*60}\n")
        else:
            print("\n✗ Video generation failed. Please check the error messages above.")
        
        return video_path


def main():
    """Example usage"""
    # Initialize generator
    generator = AIVideoGenerator()
    
    # Ultra-realistic video prompt
    description = "Ultra-realistic video of a fluffy white cat sitting on a cozy beige sofa, reading a colorful picture book, in a bright modern living room with sunlight streaming through the window, cinematic camera angle, soft shadows, 4K resolution, natural movement, gentle head and paw motions."
    
    # Generate video (using high-quality Zeroscope XL model)
    video_path = generator.generate_video(
        description=description,
        method="local",  # Use "runway" if you have Runway API key
        output_path="outputs/white_cat_reading.mp4",
        optimize_for_tiktok=True,  # Optimize for TikTok upload
        tiktok_aspect="vertical",  # Use "horizontal" for 16:9 videos
        quality="high"  # Use "high" for best quality (Zeroscope XL), "medium" for faster generation
    )
    
    if video_path:
        print(f"\nYour video is ready at: {video_path}")


if __name__ == "__main__":
    main()

