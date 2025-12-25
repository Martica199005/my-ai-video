from Config import Config
import audio_prompt


def main(text,lang, filename):

    output_folder = Config.OUTPUT_PATH
    input_folder = Config.INPUT_PATH

    audio_prompt.text_to_speech(text,lang, output_folder+"/"+filename)



if __name__ == "__main__":

    main("Hello","World", "en","test.mp3" )