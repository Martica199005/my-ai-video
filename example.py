"""
Example script demonstrating how to use the AI Video Generator
"""

from main import AIVideoGenerator
import os


def example_white_cat():
    """Example: Generate video of a white cat reading a book"""
    print("\n" + "="*60)
    print("Example 1: White Cat Reading a Book")
    print("="*60)
    
    # Initialize generator
    generator = AIVideoGenerator()
    
    # Generate video
    video_path = generator.generate_video(
        description="a white cat that reads a book in a living room on a sofa",
        method="local",
        output_path="outputs/white_cat_reading.mp4"
    )
    
    return video_path


def example_custom_description():
    """Example: Generate video from custom description"""
    print("\n" + "="*60)
    print("Example 2: Custom Description")
    print("="*60)
    
    generator = AIVideoGenerator()
    
    # You can change this to any description you want
    custom_description = input("Enter your video description (or press Enter for default): ").strip()
    if not custom_description:
        custom_description = "a robot dancing in a futuristic city at sunset"
    
    video_path = generator.generate_video(
        description=custom_description,
        method="local"
    )
    
    return video_path


if __name__ == "__main__":
    print("\n🤖 AI Video Generator - Examples")
    print("\nChoose an example:")
    print("1. White cat reading a book (default example)")
    print("2. Custom description")
    
    choice = input("\nEnter choice (1 or 2, default=1): ").strip() or "1"
    
    if choice == "1":
        example_white_cat()
    elif choice == "2":
        example_custom_description()
    else:
        print("Invalid choice. Running default example...")
        example_white_cat()



