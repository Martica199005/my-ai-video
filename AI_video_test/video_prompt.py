import torch
import numpy as np
from diffusers import TextToVideoSDPipeline, DPMSolverMultistepScheduler
from diffusers.utils import export_to_video

pipe = TextToVideoSDPipeline.from_pretrained("damo-vilab/text-to-video-ms-1.7b")
pipe = pipe.to("cpu")
pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config)
pipe.enable_model_cpu_offload()

prompt = "Snake that speaks near a table coding on the laptop in a modern office, 4k, high quality"
output = pipe(prompt, num_inference_steps=25)

# Convert frames to numpy arrays with proper format
video_frames = []
for frame in output.frames:
    # Convert to numpy array if needed
    if hasattr(frame, 'numpy'):
        arr = frame.numpy()
    else:
        arr = np.array(frame)
    
    # Ensure it's float in range [0, 1] then convert to uint8 in range [0, 255]
    if arr.dtype == np.float32 or arr.dtype == np.float64:
        arr = (arr * 255).astype(np.uint8)
    else:
        arr = arr.astype(np.uint8)
    
    video_frames.append(arr)

video_path = export_to_video(video_frames, output_video_path="outputs/output_video_AI.mp4")





