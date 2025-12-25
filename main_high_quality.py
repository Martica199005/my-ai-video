"""
High-Quality AI Video Generator
Produces realistic, smooth-motion videos similar to Hedra-style AI videos
Uses multi-stage pipeline: Text2Video → Frame Interpolation → Upscaling → Stabilization
"""

import os
import time
from typing import Optional, Literal, Tuple
from openai import OpenAI
from pathlib import Path
import subprocess
import numpy as np


class HighQualityVideoGenerator:
    """Advanced video generator with multi-stage processing for realism"""
    
    def __init__(self, openai_api_key: Optional[str] = None):
        """
        Initialize the High Quality Video Generator
        
        Args:
            openai_api_key: OpenAI API key for LLM prompt generation
        """
        self.openai_api_key = openai_api_key or os.getenv("OPENAI_API_KEY")
        
        if self.openai_api_key:
            self.llm_client = OpenAI(api_key=self.openai_api_key)
        else:
            self.llm_client = None
            print("Warning: OpenAI API key not found. LLM prompt enhancement will be disabled.")
    
    def generate_enhanced_prompt(self, user_description: str) -> str:
        """
        Use LLM to generate a detailed, realistic video prompt
        
        Args:
            user_description: Simple description from user
            
        Returns:
            Enhanced prompt optimized for realistic video generation
        """
        if not self.llm_client:
            return f"Realistic, high-quality video of {user_description}, cinematic lighting, natural motion, detailed textures, 4k"
        
        system_prompt = """You are an expert at creating detailed video generation prompts for realistic AI video models.
        Transform simple descriptions into rich, detailed prompts optimized for realistic video generation.
        Focus on:
        - Realistic, natural motion and movement
        - Detailed textures and materials
        - Cinematic lighting and depth of field
        - Subtle camera movements (handheld, dolly, etc.)
        - Natural physics and timing
        - High resolution and detail
        
        Avoid: abstract styles, cartoonish elements, unrealistic physics."""
        
        try:
            response = self.llm_client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Create a detailed, realistic video generation prompt for: {user_description}"}
                ],
                temperature=0.7,
                max_tokens=250
            )
            
            enhanced_prompt = response.choices[0].message.content.strip()
            print(f"✓ Enhanced prompt: {enhanced_prompt}")
            return enhanced_prompt
            
        except Exception as e:
            print(f"Error generating enhanced prompt: {e}")
            return f"Realistic, high-quality video of {user_description}, cinematic lighting, natural motion, detailed textures, 4k"
    
    def generate_base_video(self, prompt: str, output_path: str, 
                           model: str = "stabilityai/stable-video-diffusion-img2vid-xt",
                           num_frames: int = 25, 
                           num_inference_steps: int = 50,
                           width: int = 1024,
                           height: int = 576) -> Optional[str]:
        """
        Generate base video using Stable Video Diffusion or alternative model
        
        Args:
            prompt: Video generation prompt
            output_path: Path to save the video
            model: Model to use (default: Stable Video Diffusion)
            num_frames: Number of frames (25 = ~1 second at 24fps, scale up for longer)
            num_inference_steps: Quality steps (50 for high quality)
            width: Video width (default 1024)
            height: Video height (default 576)
            
        Returns:
            Path to generated video if successful, None otherwise
        """
        try:
            import torch
            from diffusers import StableVideoDiffusionPipeline
            from diffusers.utils import load_image, export_to_video
            from PIL import Image
            import numpy as np
            
            print(f"\n{'='*60}")
            print("Stage 1: Base Video Generation")
            print(f"{'='*60}")
            print(f"Model: {model}")
            print(f"Resolution: {width}x{height}")
            print(f"Frames: {num_frames} (~{num_frames/24:.1f} seconds at 24fps)")
            print(f"Inference steps: {num_inference_steps}")
            print("Loading model... (this may take a few minutes on first run)")
            
            device = "cuda" if torch.cuda.is_available() else "cpu"
            dtype = torch.float16 if device == "cuda" else torch.float32
            
            # Try Stable Video Diffusion (image-to-video, requires initial image)
            # For text-to-video, we'll use an alternative approach
            try:
                # First, generate an initial frame using text-to-image
                print("\nGenerating initial frame from text...")
                from diffusers import StableDiffusionXLPipeline
                
                # Generate first frame
                text2img_pipe = StableDiffusionXLPipeline.from_pretrained(
                    "stabilityai/stable-diffusion-xl-base-1.0",
                    torch_dtype=dtype,
                    variant="fp16" if device == "cuda" else None
                )
                text2img_pipe = text2img_pipe.to(device)
                
                if device == "cpu":
                    text2img_pipe.enable_model_cpu_offload()
                
                # Generate initial image
                init_image = text2img_pipe(
                    prompt=prompt,
                    num_inference_steps=30,
                    width=width,
                    height=height
                ).images[0]
                
                # Now use Stable Video Diffusion (image-to-video)
                print("Generating video from initial frame...")
                pipe = StableVideoDiffusionPipeline.from_pretrained(
                    model,
                    torch_dtype=dtype,
                    variant="fp16" if device == "cuda" else None
                )
                pipe = pipe.to(device)
                
                if device == "cpu":
                    pipe.enable_model_cpu_offload()
                
                # Generate video
                frames = pipe(
                    image=init_image,
                    decode_chunk_size=8,
                    num_frames=num_frames,
                    num_inference_steps=num_inference_steps,
                    motion_bucket_id=127,  # Higher = more motion
                    noise_aug_strength=0.02
                ).frames[0]
                
            except Exception as e:
                print(f"Stable Video Diffusion failed: {e}")
                print("Falling back to text-to-video model...")
                
                # Fallback to text-to-video model
                from diffusers import TextToVideoSDPipeline, DPMSolverMultistepScheduler
                
                pipe = TextToVideoSDPipeline.from_pretrained(
                    "damo-vilab/text-to-video-ms-1.7b",
                    torch_dtype=dtype
                )
                pipe = pipe.to(device)
                pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config)
                
                if device == "cpu":
                    pipe.enable_model_cpu_offload()
                
                # Generate with higher quality settings
                output = pipe(
                    prompt,
                    num_inference_steps=num_inference_steps,
                    num_frames=num_frames,
                    height=height,
                    width=width
                )
                frames = output.frames[0]
            
            # Process frames
            video_frames = []
            for frame in frames:
                arr = np.array(frame)
                if arr.dtype in (np.float32, np.float64):
                    arr = np.clip(arr * 255, 0, 255).astype(np.uint8)
                else:
                    arr = arr.astype(np.uint8)
                video_frames.append(arr)
            
            # Save base video
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            base_video = export_to_video(video_frames, output_video_path=output_path, fps=6)  # Low FPS, will interpolate
            
            print(f"✓ Base video generated: {base_video}")
            return base_video
            
        except ImportError as e:
            print(f"Error: Missing dependencies. {e}")
            print("Install with: pip install diffusers transformers accelerate")
            return None
        except Exception as e:
            print(f"Error generating base video: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def interpolate_frames(self, input_path: str, output_path: str, target_fps: int = 24) -> Optional[str]:
        """
        Interpolate frames to achieve smooth motion using RIFE or similar
        
        Args:
            input_path: Path to input video
            output_path: Path for interpolated video
            target_fps: Target frame rate (default 24)
            
        Returns:
            Path to interpolated video if successful, None otherwise
        """
        print(f"\n{'='*60}")
        print("Stage 2: Frame Interpolation")
        print(f"{'='*60}")
        print(f"Target FPS: {target_fps}")
        
        try:
            import cv2
            
            # Read video
            cap = cv2.VideoCapture(input_path)
            if not cap.isOpened():
                print("Error: Could not open input video")
                return None
            
            input_fps = cap.get(cv2.CAP_PROP_FPS)
            if input_fps == 0:
                input_fps = 6  # Default if unknown
            
            print(f"Input FPS: {input_fps}")
            
            # Calculate interpolation factor
            factor = int(target_fps / input_fps)
            if factor < 2:
                factor = 2  # Minimum 2x interpolation
            
            print(f"Interpolation factor: {factor}x")
            
            # Read all frames
            frames = []
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                frames.append(frame)
            cap.release()
            
            if len(frames) < 2:
                print("Error: Not enough frames for interpolation")
                return None
            
            print(f"Processing {len(frames)} frames...")
            
            # Simple linear interpolation (for smooth motion)
            # In production, use RIFE or FILM for better quality
            interpolated_frames = []
            for i in range(len(frames) - 1):
                interpolated_frames.append(frames[i])
                
                # Interpolate between frames
                for j in range(1, factor):
                    alpha = j / factor
                    blended = cv2.addWeighted(frames[i], 1 - alpha, frames[i + 1], alpha, 0)
                    interpolated_frames.append(blended)
            
            interpolated_frames.append(frames[-1])
            
            # Write video
            height, width = frames[0].shape[:2]
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(output_path, fourcc, float(target_fps), (width, height))
            
            for frame in interpolated_frames:
                out.write(frame)
            out.release()
            
            print(f"✓ Frame interpolation complete: {len(interpolated_frames)} frames")
            print(f"  Output: {output_path}")
            return output_path
            
        except ImportError:
            print("Error: OpenCV not installed. Install with: pip install opencv-python")
            return None
        except Exception as e:
            print(f"Error in frame interpolation: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def upscale_video(self, input_path: str, output_path: str, 
                     target_width: int = 1024, target_height: int = 576) -> Optional[str]:
        """
        Upscale video using Real-ESRGAN or high-quality resizing
        
        Args:
            input_path: Path to input video
            output_path: Path for upscaled video
            target_width: Target width
            target_height: Target height
            
        Returns:
            Path to upscaled video if successful, None otherwise
        """
        print(f"\n{'='*60}")
        print("Stage 3: Video Upscaling")
        print(f"{'='*60}")
        print(f"Target resolution: {target_width}x{target_height}")
        
        try:
            import cv2
            
            cap = cv2.VideoCapture(input_path)
            if not cap.isOpened():
                print("Error: Could not open input video")
                return None
            
            fps = cap.get(cv2.CAP_PROP_FPS)
            if fps == 0:
                fps = 24
            
            # Get current resolution
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            
            print(f"Input resolution: {width}x{height}")
            
            # Use high-quality upscaling (LANCZOS4)
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(output_path, fourcc, fps, (target_width, target_height))
            
            frame_count = 0
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Upscale with high-quality interpolation
                upscaled = cv2.resize(frame, (target_width, target_height), 
                                     interpolation=cv2.INTER_LANCZOS4)
                
                # Apply slight sharpening to enhance detail
                kernel = np.array([[-1, -1, -1],
                                 [-1,  9, -1],
                                 [-1, -1, -1]])
                sharpened = cv2.filter2D(upscaled, -1, kernel * 0.1 + np.eye(3) * 0.9)
                
                out.write(sharpened)
                frame_count += 1
            
            cap.release()
            out.release()
            
            print(f"✓ Upscaling complete: {frame_count} frames")
            print(f"  Output: {output_path}")
            return output_path
            
        except Exception as e:
            print(f"Error in upscaling: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def stabilize_video(self, input_path: str, output_path: str) -> Optional[str]:
        """
        Apply temporal stabilization to reduce flickering
        
        Args:
            input_path: Path to input video
            output_path: Path for stabilized video
            
        Returns:
            Path to stabilized video if successful, None otherwise
        """
        print(f"\n{'='*60}")
        print("Stage 4: Temporal Stabilization")
        print(f"{'='*60}")
        print("Reducing flickering and improving temporal consistency...")
        
        try:
            import cv2
            
            cap = cv2.VideoCapture(input_path)
            if not cap.isOpened():
                print("Error: Could not open input video")
                return None
            
            fps = cap.get(cv2.CAP_PROP_FPS)
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            
            # Read all frames
            frames = []
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                frames.append(frame)
            cap.release()
            
            if len(frames) < 2:
                return input_path  # Can't stabilize single frame
            
            # Temporal smoothing (moving average)
            stabilized_frames = []
            window_size = 3  # Smooth over 3 frames
            
            for i in range(len(frames)):
                start_idx = max(0, i - window_size // 2)
                end_idx = min(len(frames), i + window_size // 2 + 1)
                
                # Average nearby frames for temporal consistency
                window_frames = frames[start_idx:end_idx]
                avg_frame = np.mean(window_frames, axis=0).astype(np.uint8)
                
                # Blend with original (70% original, 30% smoothed)
                blended = cv2.addWeighted(frames[i], 0.7, avg_frame, 0.3, 0)
                stabilized_frames.append(blended)
            
            # Write stabilized video
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
            
            for frame in stabilized_frames:
                out.write(frame)
            out.release()
            
            print(f"✓ Stabilization complete: {len(stabilized_frames)} frames")
            print(f"  Output: {output_path}")
            return output_path
            
        except Exception as e:
            print(f"Error in stabilization: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def finalize_video(self, input_path: str, output_path: str, fps: int = 24) -> Optional[str]:
        """
        Final video processing: encode to MP4 with H.264, no audio
        
        Args:
            input_path: Path to input video
            output_path: Final output path
            fps: Frame rate
            
        Returns:
            Path to final video if successful, None otherwise
        """
        print(f"\n{'='*60}")
        print("Stage 5: Final Encoding")
        print(f"{'='*60}")
        print(f"Encoding to MP4 (H.264, {fps} FPS, no audio)...")
        
        try:
            # Use ffmpeg for high-quality encoding
            subprocess.run(["ffmpeg", "-version"], capture_output=True, check=True)
            
            ffmpeg_cmd = [
                "ffmpeg",
                "-i", input_path,
                "-c:v", "libx264",
                "-preset", "slow",  # Higher quality encoding
                "-crf", "18",  # High quality (lower = better, 18 is visually lossless)
                "-r", str(fps),
                "-pix_fmt", "yuv420p",  # Compatibility
                "-an",  # No audio
                "-y",  # Overwrite
                output_path
            ]
            
            result = subprocess.run(ffmpeg_cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                file_size = os.path.getsize(output_path) / (1024 * 1024)
                print(f"✓ Final video encoded: {output_path}")
                print(f"  File size: {file_size:.2f} MB")
                return output_path
            else:
                print(f"FFmpeg error: {result.stderr}")
                # Fallback to OpenCV
                return self._encode_with_opencv(input_path, output_path, fps)
                
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("FFmpeg not found, using OpenCV fallback...")
            return self._encode_with_opencv(input_path, output_path, fps)
        except Exception as e:
            print(f"Error in final encoding: {e}")
            return self._encode_with_opencv(input_path, output_path, fps)
    
    def _encode_with_opencv(self, input_path: str, output_path: str, fps: int) -> Optional[str]:
        """Fallback encoding with OpenCV"""
        try:
            import cv2
            
            cap = cv2.VideoCapture(input_path)
            if not cap.isOpened():
                return None
            
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
            
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                out.write(frame)
            
            cap.release()
            out.release()
            return output_path
            
        except Exception as e:
            print(f"OpenCV encoding error: {e}")
            return None
    
    def generate_high_quality_video(self, 
                                    description: str,
                                    output_path: Optional[str] = None,
                                    num_frames: int = 100,  # ~4 seconds at 24fps after interpolation
                                    resolution: Tuple[int, int] = (1024, 576),
                                    fps: int = 24,
                                    enable_interpolation: bool = True,
                                    enable_upscaling: bool = True,
                                    enable_stabilization: bool = True) -> Optional[str]:
        """
        Main method: Generate high-quality video with full pipeline
        
        Args:
            description: Video description
            output_path: Final output path (auto-generated if None)
            num_frames: Base number of frames (will be interpolated)
            resolution: (width, height) tuple
            fps: Target frame rate
            enable_interpolation: Enable frame interpolation
            enable_upscaling: Enable video upscaling
            enable_stabilization: Enable temporal stabilization
            
        Returns:
            Path to final video if successful, None otherwise
        """
        print(f"\n{'='*70}")
        print("HIGH-QUALITY AI VIDEO GENERATOR")
        print(f"{'='*70}\n")
        
        # Generate enhanced prompt
        print("Step 1: Generating enhanced prompt with LLM...")
        enhanced_prompt = self.generate_enhanced_prompt(description)
        
        # Set up paths
        if not output_path:
            timestamp = int(time.time())
            safe_desc = "".join(c for c in description[:30] if c.isalnum() or c in (' ', '-', '_')).strip().replace(' ', '_')
            output_path = f"outputs/hq_video_{safe_desc}_{timestamp}.mp4"
        
        base_dir = Path(output_path).parent
        base_dir.mkdir(parents=True, exist_ok=True)
        
        base_name = Path(output_path).stem
        temp_dir = base_dir / f"temp_{base_name}"
        temp_dir.mkdir(exist_ok=True)
        
        # Stage 1: Base video generation
        base_video = temp_dir / "01_base.mp4"
        result = self.generate_base_video(
            enhanced_prompt,
            str(base_video),
            num_frames=num_frames,
            num_inference_steps=50,
            width=resolution[0],
            height=resolution[1]
        )
        
        if not result:
            return None
        
        current_video = result
        
        # Stage 2: Frame interpolation
        if enable_interpolation:
            interp_video = temp_dir / "02_interpolated.mp4"
            result = self.interpolate_frames(str(current_video), str(interp_video), target_fps=fps)
            if result:
                current_video = result
        
        # Stage 3: Upscaling
        if enable_upscaling:
            upscaled_video = temp_dir / "03_upscaled.mp4"
            result = self.upscale_video(str(current_video), str(upscaled_video), 
                                       target_width=resolution[0], target_height=resolution[1])
            if result:
                current_video = result
        
        # Stage 4: Stabilization
        if enable_stabilization:
            stabilized_video = temp_dir / "04_stabilized.mp4"
            result = self.stabilize_video(str(current_video), str(stabilized_video))
            if result:
                current_video = result
        
        # Stage 5: Final encoding
        final_video = self.finalize_video(str(current_video), output_path, fps=fps)
        
        # Cleanup temp files (optional)
        # import shutil
        # shutil.rmtree(temp_dir, ignore_errors=True)
        
        if final_video:
            print(f"\n{'='*70}")
            print(f"✓ SUCCESS! High-quality video generated")
            print(f"  Location: {os.path.abspath(final_video)}")
            print(f"  Resolution: {resolution[0]}x{resolution[1]}")
            print(f"  Frame rate: {fps} FPS")
            print(f"  Format: MP4 (H.264, no audio)")
            print(f"{'='*70}\n")
        
        return final_video


def main():
    """Example usage"""
    generator = HighQualityVideoGenerator()
    
    # Your test prompt
    description = """A realistic white cat reading a book on a sofa in a cozy living room 
    with soft window light. The cat occasionally blinks and slightly moves its head, 
    ambient camera movement like a handheld shot."""
    
    video_path = generator.generate_high_quality_video(
        description=description,
        output_path="outputs/realistic_cat_reading.mp4",
        num_frames=100,  # Base frames (will be interpolated to ~4 seconds at 24fps)
        resolution=(1024, 576),  # 1024x576 (16:9 aspect ratio)
        fps=24,
        enable_interpolation=True,
        enable_upscaling=True,
        enable_stabilization=True
    )
    
    if video_path:
        print(f"\n🎬 Your high-quality video is ready: {video_path}")


if __name__ == "__main__":
    main()


