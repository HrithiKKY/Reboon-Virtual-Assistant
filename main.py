
import speech_recognition as sr
import webbrowser
import pyttsx3
import musicLibrary
import requests
from openai import OpenAI
from gtts import gTTS
import pygame
import os
import time

# ---------------- API KEYS ----------------

newsapi = os.getenv("NEWS_API_KEY")
openai_key = os.getenv("OPENAI_API_KEY")

client = OpenAI(api_key=openai_key) if openai_key else None


# ---------------- INITIALIZATION ----------------

recognizer = sr.Recognizer()
engine = pyttsx3.init()

pygame.mixer.init()

recognizer.energy_threshold = 300
recognizer.dynamic_energy_threshold = True
recognizer.pause_threshold = 0.8
recognizer.non_speaking_duration = 0.5


# ---------------- SPEAK FUNCTION ----------------

def speak_old(text):
    engine.say(text)
    engine.runAndWait()


def speak(text):
    try:
        filename = "temp.mp3"

        tts = gTTS(text)
        tts.save(filename)

        pygame.mixer.music.load(filename)
        pygame.mixer.music.play()

        while pygame.mixer.music.get_busy():
            time.sleep(0.1)

        pygame.mixer.music.unload()

        if os.path.exists(filename):
            os.remove(filename)

    except Exception as e:
        print("Voice Error:", e)

        try:
            pygame.mixer.music.stop()
            pygame.mixer.music.unload()
        except:
            pass

        speak_old(text)


# ---------------- AI FUNCTION ----------------

def aiProcess(command):

    if client is None:
        return "OpenAI API key is missing. Please set your API key."

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "You are Reboon, a helpful virtual assistant like Alexa. Give short and simple answers."
                },
                {
                    "role": "user",
                    "content": command
                }
            ]
        )

        return response.choices[0].message.content

    except Exception as e:
        print("AI Error:", e)
        return "Sorry, I could not connect to the AI service."


# ---------------- COMMAND PROCESSING ----------------

def processCommand(command):

    command = command.lower().strip()

    print("Processing:", command)

    # EXIT COMMANDS

    if command in [
        "stop reboon",
        "exit reboon",
        "close reboon",
        "quit reboon"
    ]:
        speak("Goodbye!")
        return False

    # OPEN WEBSITES

    if "open google" in command:
        speak("Opening Google")
        webbrowser.open_new_tab("https://www.google.com")

    elif "open youtube" in command or command == "play youtube":
        speak("Opening YouTube")
        webbrowser.open_new_tab("https://www.youtube.com")

    elif "open facebook" in command:
        speak("Opening Facebook")
        webbrowser.open_new_tab("https://www.facebook.com")

    elif "open linkedin" in command:
        speak("Opening LinkedIn")
        webbrowser.open_new_tab("https://www.linkedin.com")

    # PLAY MUSIC

    elif command.startswith("play "):

        song = command.replace("play ", "", 1).strip().lower()

        print("Available songs:", list(musicLibrary.music.keys()))

        if song in musicLibrary.music:
            speak("Playing " + song)
            webbrowser.open_new_tab(musicLibrary.music[song])

        else:
            speak("Sorry, song not found in your music library.")

    # NEWS

    elif "news" in command:

        if not newsapi:
            speak("News API key is missing.")
            return True

        try:
            url = (
                "https://newsapi.org/v2/top-headlines"
                "?country=in&apiKey=" + newsapi
            )

            response = requests.get(url, timeout=10)
            response.raise_for_status()

            data = response.json()
            articles = data.get("articles", [])

            if articles:
                speak("Here are today's top headlines.")

                for article in articles[:5]:
                    title = article.get("title")

                    if title:
                        print(title)
                        speak(title)

            else:
                speak("No news available right now.")

        except Exception as e:
            print("News Error:", e)
            speak("Unable to fetch news right now.")

    # WEATHER

    elif "weather" in command:

        answer = aiProcess(command)
        print("Reboon:", answer)
        speak(answer)

    # AI RESPONSE

    else:

        answer = aiProcess(command)

        print("Reboon:", answer)
        speak(answer)

    return True


# ---------------- LISTEN FOR WAKE WORD ----------------

def listen_for_wake_word():

    with sr.Microphone() as source:

        print("\nListening for Reboon...")

        audio = recognizer.listen(
            source,
            timeout=None,
            phrase_time_limit=5
        )

    return recognizer.recognize_google(audio).lower()


# ---------------- LISTEN FOR COMMAND ----------------

def listen_for_command():

    with sr.Microphone() as source:

        print("Reboon Active... Speak your command NOW")

        audio = recognizer.listen(
            source,
            timeout=10,
            phrase_time_limit=8
        )

    return recognizer.recognize_google(audio).lower()


# ---------------- MAIN PROGRAM ----------------

if __name__ == "__main__":

    speak("Initializing Reboon")

    # CALIBRATE MICROPHONE

    with sr.Microphone() as source:

        print("Calibrating microphone...")

        recognizer.adjust_for_ambient_noise(
            source,
            duration=1
        )

    print("Reboon is ready!")

    speak("Reboon is ready")

    # CONTINUOUS LOOP

    while True:

        try:

            # STEP 1: WAIT FOR WAKE WORD

            word = listen_for_wake_word()

            print("You said:", word)

            # STEP 2: CHECK WAKE WORD

            if any(wake in word for wake in [
                "reboon",
                "reborn",
                "reboot",
                "rebound"
            ]):

                speak("Yes, how can I help you?")

                # STEP 3: LISTEN FOR COMMAND

                command = listen_for_command()

                print("Command:", command)

                # STEP 4: PROCESS COMMAND

                if not processCommand(command):
                    break

        except sr.WaitTimeoutError:

            print("No speech detected. Listening again...")

        except sr.UnknownValueError:

            print("Could not understand audio. Listening again...")

        except sr.RequestError as e:

            print("Speech recognition error:", e)
            time.sleep(1)

        except KeyboardInterrupt:

            print("\nReboon stopped.")
            break

        except Exception as e:

            print("Unexpected Error:", repr(e))
            time.sleep(1)

    pygame.mixer.quit()
