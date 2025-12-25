"""
Handles configuration and environment variables.
Loads values from .env file (if present) or system environment.
"""

import os
from dotenv import load_dotenv

# Load .env once
load_dotenv()

class Config:
    EXAMPLE_API_KEY = os.getenv("GRAPHOPPER_API_KEY")
    EXAMPLE_ENDPOINT= os.getenv("GRAPHOPPER_ENDPOINT")
    OUTPUT_PATH = os.getenv("OUTPUT_PATH", "/Users/martadellagatta/Desktop/AI_video_test/outputs/")
    INPUT_PATH = os.getenv("INPUT_PATH", "/Users/martadellagatta/Desktop/AI_video_test/img/")
    DEBUG = os.getenv("DEBUG", "false").lower() == "true"
