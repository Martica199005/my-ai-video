from gtts import gTTS

# Your script
text = """
Hi! I’m a Python developer 🐍 .
When I started, I spent more time Googling “how do I create a folder again?” than actually coding 😅
I never saved the commands, so I forgot them every week.
Now, I made a guide for my past self… and maybe for you too 😉
It covers folders, files, virtual environments, running scripts with parameters, and launching Jupyter.
Check the full guide in the comments!
"""

# Convert text to speech

def text_to_speech(text, lang, filename):
    tts = gTTS(text, lang)
    tts.save(filename)
    print("Audio saved as snake_voice.mp3")


if __name__ == "__main__":

    text_to_speech(text,lang='en', filename="snake_voice.mp3")


