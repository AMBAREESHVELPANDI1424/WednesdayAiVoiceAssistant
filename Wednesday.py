import streamlit as st
import speech_recognition as sr
import datetime
import webbrowser
import wikipedia
import requests
import pyjokes
import subprocess
import pyautogui
import time
import pytz
import google.generativeai as genai
import screen_brightness_control as sbc
import os
import pygame
from gtts import gTTS
import playsound
from langdetect import detect
import nltk
from nltk.tokenize import word_tokenize
import psutil
import re
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from indicnlp.tokenize import indic_tokenize
import operator


# Ensure NLTK punkt is downloaded or use local data
nltk_data_dir = os.path.join(os.getcwd(), "nltk_data")
if not os.path.exists(nltk_data_dir):
    try:
        nltk.download('punkt', download_dir=nltk_data_dir, quiet=True)
        print(f"Punkt downloaded to {nltk_data_dir}")
    except Exception as e:
        print(f"Error downloading NLTK punkt: {e}")
        if not any('punkt' in path for path in nltk.data.path):
            print("NLTK punkt resource not found. Falling back to simple split for English.")
else:
    nltk.data.path.append(nltk_data_dir)
    print(f"Using local NLTK data from {nltk_data_dir}")

# API key for Generative AI
GENERATIVE_AI_API_KEY = "AIzaSyBCJw-OzXuPrPaB4znlu8SF5AXhfKhHgKAo"
genai.configure(api_key=GENERATIVE_AI_API_KEY)
MODEL_NAME = "gemini-1.5-pro"
model = genai.GenerativeModel(MODEL_NAME)

# Music Player Configuration
music_folder = r"C:\\Users\\ambar\\Music"
pygame.mixer.init()
playlist = []
current_song_index = 0
is_music_paused = False
current_song_position = 0

# Supported languages
LANGUAGES = {
    "en": {"code": "en-IN", "name": "English"},
    "hi": {"code": "hi-IN", "name": "Hindi"},
    "es": {"code": "es-ES", "name": "Spanish"},
    "ta": {"code": "ta-IN", "name": "Tamil"}
}

# CSS for WhatsApp-like chat styling
st.markdown("""
    <style>
    .chat-container { display: flex; flex-direction: column; width: 100%; }
    .user-message { background-color: #DCF8C6; color: black; padding: 10px; border-radius: 10px; margin: 5px 0; max-width: 70%; align-self: flex-end; margin-left: auto; margin-right: 10px; }
    .assistant-message { background-color: #FFFFFF; color: black; padding: 10px; border-radius: 10px; margin: 5px 0; max-width: 70%; align-self: flex-start; margin-right: auto; margin-left: 10px; }
    </style>
""", unsafe_allow_html=True)

def speak(text, lang="en"):
    try:
        tts = gTTS(text=text, lang=lang, slow=False)
        filename = "response.mp3"
        tts.save(filename)
        playsound.playsound(filename)
        os.remove(filename)
        return text
    except Exception as e:
        print(f"Error in speech synthesis: {e}")
        return text

def listen(lang_code="en-IN"):
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=1.5)
        st.markdown('<div class="assistant-message">Listening...</div>', unsafe_allow_html=True)
        try:
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=8)
            query = recognizer.recognize_google(audio, language=lang_code)
            detected_lang = detect(query) if lang_code == "en-IN" else lang_code.split("-")[0]
            st.markdown(f'<div class="user-message">You said: {query} (Detected: {detected_lang})</div>', unsafe_allow_html=True)
            return query.lower(), detected_lang
        except sr.UnknownValueError:
            response = "I couldn't understand. Could you repeat?"
            st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
            speak(response, lang_code.split("-")[0])
            return None, lang_code.split("-")[0]
        except sr.RequestError as e:
            response = f"Network issue detected: {e}. Please check your internet."
            st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
            speak(response, lang_code.split("-")[0])
            return None, lang_code.split("-")[0]
        except sr.WaitTimeoutError:
            response = "I didn't hear anything. Please try again."
            st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
            speak(response, lang_code.split("-")[0])
            return None, lang_code.split("-")[0]
        except Exception as e:
            response = f"An error occurred: {e}. Please try again."
            st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
            speak(response, lang_code.split("-")[0])
            return None, lang_code.split("-")[0]

def ask_language():
    prompt = "Please say your preferred language: English, Hindi, Spanish, or Tamil."
    st.markdown(f'<div class="assistant-message">{prompt}</div>', unsafe_allow_html=True)
    speak(prompt, "en")
    query, _ = listen("en-IN")
    if query:
        for lang, details in LANGUAGES.items():
            if details["name"].lower() in query or lang in query:
                return lang
    st.markdown('<div class="assistant-message">Detecting language from your next command...</div>', unsafe_allow_html=True)
    speak("Detecting language from your next command...", "en")
    return None

def get_time_greeting(lang="en"):
    ist = pytz.timezone("Asia/Kolkata")
    current_time = datetime.datetime.now(ist)
    hour = current_time.hour
    time_greetings = {
        "en": {"morning": "Good morning!", "afternoon": "Good afternoon!", "evening": "Good evening!"},
        "hi": {"morning": "सुप्रभात!", "afternoon": "शुभ दोपहर!", "evening": "शुभ संध्या!"},
        "es": {"morning": "¡Buenos días!", "afternoon": "¡Buenas tardes!", "evening": "¡Buenas noches!"},
        "ta": {"morning": "காலை வணக்கம்!", "afternoon": "மதிய வணக்கம்!", "evening": "மாலை வணக்கம்!"}
    }
    if 5 <= hour < 12:
        return time_greetings[lang]["morning"]
    elif 12 <= hour < 18:
        return time_greetings[lang]["afternoon"]
    else:
        return time_greetings[lang]["evening"]

def greet(lang="en"):
    greetings = {
        "en": "Hi, my name is Wednesday, your personal voice assistant.",
        "hi": "हाय, मेरा नाम वेडनस्डे है, आपका व्यक्तिगत आवाज सहायक।",
        "es": "Hola, mi nombre es Wednesday, tu asistente de voz personal.",
        "ta": "வணக்கம், என் பெயர் வெட்னஸ்டே, உங்கள் தனிப்பட்ட குரல் உதவியாளர்."
    }
    greeting = greetings.get(lang, greetings["en"])
    time_greeting = get_time_greeting(lang)
    full_greeting = f"{greeting} {time_greeting}"
    st.markdown(f'<div class="assistant-message">{full_greeting}</div>', unsafe_allow_html=True)
    speak(full_greeting, lang)

def tell_time(lang="en"):
    ist = pytz.timezone("Asia/Kolkata")
    current_time = datetime.datetime.now(ist)
    time_str = current_time.strftime("%I:%M %p")
    time_greeting = get_time_greeting(lang)
    responses = {
        "en": f"{time_greeting} The time is {time_str}.",
        "hi": f"{time_greeting} समय {time_str} है।",
        "es": f"{time_greeting} La hora es {time_str}.",
        "ta": f"{time_greeting} நேரம் {time_str} ஆகும்."
    }
    response = responses.get(lang, responses["en"])
    st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
    speak(response, lang)

def tell_date(lang="en"):
    ist = pytz.timezone("Asia/Kolkata")
    date_str = datetime.datetime.now(ist).strftime("%A, %d %B %Y")
    responses = {
        "en": f"Today's date is {date_str}.",
        "hi": f"आज की तारीख {date_str} है।",
        "es": f"La fecha de hoy es {date_str}.",
        "ta": f"இன்றைய தேதி {date_str} ஆகும்."
    }
    response = responses.get(lang, responses["en"])
    st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
    speak(response, lang)

def tell_joke(lang="en"):
    joke = pyjokes.get_joke(language="en" if lang == "en" else "es")
    responses = {
        "en": joke,
        "hi": "मैं एक मजाक सुनाता हूँ: " + joke,  # Simplified Hindi translation
        "es": joke,
        "ta": "ஒரு நகைச்சுவை: " + joke  # Simplified Tamil translation
    }
    response = responses.get(lang, responses["en"])
    st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
    speak(response, lang)

def tell_battery_percentage(lang="en"):
    battery = psutil.sensors_battery()
    percent = battery.percent
    responses = {
        "en": f"The current battery percentage is {percent}%.",
        "hi": f"वर्तमान बैटरी प्रतिशत {percent}% है।",
        "es": f"El porcentaje actual de batería es {percent}%.",
        "ta": f"தற்போதைய பேட்டரி சதவீதம் {percent}% ஆகும்."
    }
    response = responses.get(lang, responses["en"])
    st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
    speak(response, lang)

def open_website(query, lang="en"):
    websites = {
        "youtube": "https://www.youtube.com",
        "google": "https://www.google.com",
        "facebook": "https://www.facebook.com",
        "twitter": "https://www.twitter.com",
        "instagram": "https://www.instagram.com",
        "github": "https://www.github.com",
        "linkedin": "https://www.linkedin.com"
    }
    topic = " ".join(query.split()[1:]).strip()
    if topic.lower() in websites:
        responses = {
            "en": f"Opening {topic}...",
            "hi": f"{topic} खोल रहा हूँ...",
            "es": f"Abriendo {topic}...",
            "ta": f"{topic} திறக்கிறேன்..."
        }
        response = responses.get(lang, responses["en"])
        st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
        speak(response, lang)
        webbrowser.open(websites[topic.lower()])
        result = {
            "en": f"{topic} has been opened.",
            "hi": f"{topic} खोल दिया गया है।",
            "es": f"{topic} ha sido abierto.",
            "ta": f"{topic} திறக்கப்பட்டது."
        }
        st.markdown(f'<div class="assistant-message">{result[lang]}</div>', unsafe_allow_html=True)
        speak(result[lang], lang)
    else:
        responses = {
            "en": f"Opening {topic}.com",
            "hi": f"{topic}.com खोल रहा हूँ",
            "es": f"Abriendo {topic}.com",
            "ta": f"{topic}.com திறக்கிறேன்"
        }
        response = responses.get(lang, responses["en"])
        st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
        speak(response, lang)
        webbrowser.open(f"https://www.{topic}.com")

def open_notepad(lang="en"):
    responses = {
        "en": "Opening Notepad.",
        "hi": "नोटपैड खोल रहा हूँ।",
        "es": "Abriendo Notepad.",
        "ta": "நோட்பேட் திறக்கிறேன்."
    }
    response = responses.get(lang, responses["en"])
    st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
    speak(response, lang)
    subprocess.Popen("notepad.exe")
    time.sleep(2)

def type_in_notepad(lang="en"):
    prompts = {
        "en": "Start speaking. Say 'stop typing' to end.",
        "hi": "बोलना शुरू करें। 'स्टॉप टाइपिंग' कहें तो समाप्त होगा।",
        "es": "Comience a hablar. Diga 'stop typing' para terminar.",
        "ta": "பேச ஆரம்பிக்கவும். 'நிறுத்து டைப்பிங்' என்று சொன்னால் நிறுத்தப்படும்."
    }
    response = prompts.get(lang, prompts["en"])
    st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
    speak(response, lang)
    while True:
        content, _ = listen(LANGUAGES[lang]["code"])
        if content and "stop typing" in content:
            responses = {
                "en": "Stopped typing in Notepad.",
                "hi": "नोटपैड में टाइपिंग बंद कर दी।",
                "es": "Se detuvo la escritura en Notepad.",
                "ta": "நோட்பேடில் டைப்பிங் நிறுத்தப்பட்டது."
            }
            response = responses.get(lang, responses["en"])
            st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
            speak(response, lang)
            break
        if content:
            pyautogui.write(content + " ", interval=0.25)
            pyautogui.press("enter")

def write_code(code_type, query, lang="en"):
    prompts = {
        "en": f"What {code_type} code would you like me to write?",
        "hi": f"मुझे कौन सा {code_type} कोड लिखना चाहिए?",
        "es": f"¿Qué código {code_type} te gustaría que escriba?",
        "ta": f"என்ன {code_type} குறியீடு எழுத வேண்டும்?"
    }
    st.markdown(f'<div class="assistant-message">{prompts[lang]}</div>', unsafe_allow_html=True)
    speak(prompts[lang], lang)
    problem_statement, _ = listen(LANGUAGES[lang]["code"])
    if problem_statement:
        response = model.generate_content(f"Write a {code_type} program for {problem_statement}. Only return the code.")
        generated_code = response.text.strip()
        subprocess.Popen("notepad.exe")
        time.sleep(3)
        pyautogui.write(generated_code, interval=0.10)
        done_responses = {
            "en": f"{code_type} code written in Notepad.",
            "hi": f"{code_type} कोड नोटपैड में लिख दिया गया।",
            "es": f"Código {code_type} escrito en Notepad.",
            "ta": f"{code_type} குறியீடு நோட்பேடில் எழுதப்பட்டது."
        }
        st.markdown(f'<div class="assistant-message">{done_responses[lang]}</div>', unsafe_allow_html=True)
        speak(done_responses[lang], lang)

def play_music(song_name=None, lang="en"):
    global current_song_index, is_music_paused, current_song_position
    is_music_paused = False
    if not load_music():
        return
    if song_name:
        for index, file in enumerate(playlist):
            if song_name.lower() in os.path.basename(file).lower():
                current_song_index = index
                break
        else:
            not_found = {
                "en": "Song not found.",
                "hi": "गीत नहीं मिला।",
                "es": "Canción no encontrada.",
                "ta": "பாடல் கிடைக்கவில்லை."
            }
            st.markdown(f'<div class="assistant-message">{not_found[lang]}</div>', unsafe_allow_html=True)
            speak(not_found[lang], lang)
            return
    pygame.mixer.music.load(playlist[current_song_index])
    pygame.mixer.music.play(0, current_song_position)
    playing = {
        "en": f"Playing {os.path.basename(playlist[current_song_index])}",
        "hi": f"{os.path.basename(playlist[current_song_index])} बजा रहा हूँ",
        "es": f"Tocando {os.path.basename(playlist[current_song_index])}",
        "ta": f"{os.path.basename(playlist[current_song_index])} இசைக்கிறேன்"
    }
    st.markdown(f'<div class="assistant-message">{playing[lang]}</div>', unsafe_allow_html=True)
    speak(playing[lang], lang)

def pause_music(lang="en"):
    global is_music_paused, current_song_position
    if pygame.mixer.music.get_busy():
        current_song_position = pygame.mixer.music.get_pos() / 1000
        pygame.mixer.music.pause()
        is_music_paused = True
        responses = {
            "en": "Music paused.",
            "hi": "संगीत रोक दिया गया।",
            "es": "Música pausada.",
            "ta": "இசை நிறுத்தப்பட்டது."
        }
        response = responses.get(lang, responses["en"])
        st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
        speak(response, lang)
    else:
        responses = {
            "en": "No music is playing.",
            "hi": "कोई संगीत नहीं चल रहा है।",
            "es": "No hay música reproduciéndose.",
            "ta": "எந்த இசையும் இல்லை."
        }
        response = responses.get(lang, responses["en"])
        st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
        speak(response, lang)

def resume_music(lang="en"):
    global is_music_paused
    if is_music_paused:
        pygame.mixer.music.unpause()
        is_music_paused = False
        responses = {
            "en": "Resuming music.",
            "hi": "संगीत फिर से शुरू हो रहा है।",
            "es": "Reanudando música.",
            "ta": "இசை மீண்டும் தொடங்குகிறது."
        }
        response = responses.get(lang, responses["en"])
        st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
        speak(response, lang)
    else:
        responses = {
            "en": "No music was paused.",
            "hi": "कोई संगीत रुका नहीं था।",
            "es": "No había música pausada.",
            "ta": "எந்த இசையும் நிறுத்தப்படவில்லை."
        }
        response = responses.get(lang, responses["en"])
        st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
        speak(response, lang)

def stop_music(lang="en"):
    if pygame.mixer.music.get_busy():
        pygame.mixer.music.stop()
        responses = {
            "en": "Music stopped.",
            "hi": "संगीत बंद कर दिया गया।",
            "es": "Música detenida.",
            "ta": "இசை நிறுத்தப்பட்டது."
        }
        response = responses.get(lang, responses["en"])
        st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
        speak(response, lang)
    else:
        responses = {
            "en": "No music is currently playing.",
            "hi": "वर्तमान में कोई संगीत नहीं चल रहा है।",
            "es": "No hay música reproduciéndose actualmente.",
            "ta": "தற்போது எந்த இசையும் இல்லை."
        }
        response = responses.get(lang, responses["en"])
        st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
        speak(response, lang)

def play_next(lang="en"):
    global current_song_index, current_song_position
    if not playlist:
        responses = {
            "en": "No songs in your playlist.",
            "hi": "आपके प्लेलिस्ट में कोई गाना नहीं है।",
            "es": "No hay canciones en tu lista de reproducción.",
            "ta": "உங்கள் பாடல் பட்டியலில் பாடல்கள் இல்லை."
        }
        response = responses.get(lang, responses["en"])
        st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
        speak(response, lang)
        return
    current_song_index = (current_song_index + 1) % len(playlist)
    current_song_position = 0
    play_music(None, lang)

def play_previous(lang="en"):
    global current_song_index, current_song_position
    if not playlist:
        responses = {
            "en": "No songs in your playlist.",
            "hi": "आपके प्लेलिस्ट में कोई गाना नहीं है।",
            "es": "No hay canciones en tu lista de reproducción.",
            "ta": "உங்கள் பாடல் பட்டியலில் பாடல்கள் இல்லை."
        }
        response = responses.get(lang, responses["en"])
        st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
        speak(response, lang)
        return
    current_song_index = (current_song_index - 1) % len(playlist)
    current_song_position = 0
    play_music(None, lang)

def set_brightness(target_value, lang="en"):
    try:
        target_value = max(0, min(100, target_value))
        current_brightness = sbc.get_brightness()[0]
        step = 1 if target_value > current_brightness else -1
        for brightness in range(current_brightness, target_value + step, step):
            sbc.set_brightness(brightness)
            time.sleep(0.05)
        responses = {
            "en": f"Brightness set to {target_value} percent",
            "hi": f"चमक {target_value} प्रतिशत पर सेट की गई",
            "es": f"Brillo establecido en {target_value} por ciento",
            "ta": f"பிரைட்னஸ் {target_value} சதவீதமாக அமைக்கப்பட்டது"
        }
        response = responses.get(lang, responses["en"])
        st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
        speak(response, lang)
    except Exception as e:
        responses = {
            "en": f"Error setting brightness: {str(e)}",
            "hi": f"चमक सेट करने में त्रुटि: {str(e)}",
            "es": f"Error al establecer el brillo: {str(e)}",
            "ta": f"பிரைட்னஸ் அமைப்பில் பிழை: {str(e)}"
        }
        response = responses.get(lang, responses["en"])
        st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
        speak(response, lang)

def set_volume(target_value, lang="en"):
    try:
        target_value = max(0, min(100, target_value))
        devices = AudioUtilities.GetSpeakers()
        interface = devices.Activate(IAudioEndpointVolume.iid, CLSCTX_ALL, None)
        volume = cast(interface, POINTER(IAudioEndpointVolume))
        current_volume = volume.GetMasterVolumeLevelScalar() * 100
        step = 1 if target_value > current_volume else -1
        for vol in range(int(current_volume), target_value + step, step):
            volume.SetMasterVolumeLevelScalar(vol / 100, None)
            time.sleep(0.05)
        responses = {
            "en": f"Volume set to {target_value} percent",
            "hi": f"आवाज {target_value} प्रतिशत पर सेट की गई",
            "es": f"Volumen establecido en {target_value} por ciento",
            "ta": f"ஒலியளவு {target_value} சதவீதமாக அமைக்கப்பட்டது"
        }
        response = responses.get(lang, responses["en"])
        st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
        speak(response, lang)
    except Exception as e:
        responses = {
            "en": f"Error setting volume: {str(e)}",
            "hi": f"आवाज सेट करने में त्रुटि: {str(e)}",
            "es": f"Error al establecer el volumen: {str(e)}",
            "ta": f"ஒலியளவு அமைப்பில் பிழை: {str(e)}"
        }
        response = responses.get(lang, responses["en"])
        st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
        speak(response, lang)

def calculate(expression, lang="en"):
    try:
        ops = {
            '+': operator.add,
            '-': operator.sub,
            '*': operator.mul,
            'x': operator.mul,
            '/': operator.truediv
        }
        tokens = expression.split()
        if len(tokens) != 3 or tokens[1] not in ops:
            responses = {
                "en": "Invalid mathematical expression.",
                "hi": "अमान्य गणितीय अभिव्यक्ति।",
                "es": "Expresión matemática inválida.",
                "ta": "தவறான கணித வெளிப்பாடு."
            }
            response = responses.get(lang, responses["en"])
            st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
            speak(response, lang)
            return
        num1, op, num2 = tokens
        result = ops[op](float(num1), float(num2))
        responses = {
            "en": f"The result is {result}",
            "hi": f"परिणाम {result} है",
            "es": f"El resultado es {result}",
            "ta": f"முடிவு {result} ஆகும்"
        }
        response = responses.get(lang, responses["en"])
        st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
        speak(response, lang)
    except Exception as e:
        responses = {
            "en": "Error in calculation.",
            "hi": "गणना में त्रुटि।",
            "es": "Error en el cálculo.",
            "ta": "கணக்கீட்டில் பிழை."
        }
        response = responses.get(lang, responses["en"])
        st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
        speak(response, lang)

def google_search(topic, lang="en"):
    search_responses = {
        "en": f"Searching Google for {topic}...",
        "hi": f"{topic} के लिए Google खोज रहा हूँ...",
        "es": f"Buscando en Google por {topic}...",
        "ta": f"{topic} க்காக Google இல் தேடுகிறேன்..."
    }
    response = search_responses.get(lang, search_responses["en"])
    st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
    speak(response, lang)
    webbrowser.open(f"https://www.google.com/search?q={topic.replace(' ', '+')}")
    result = {
        "en": f"Opened a Google search for {topic}.",
        "hi": f"{topic} के लिए Google खोज खोल दी।",
        "es": f"Abrí una búsqueda en Google para {topic}.",
        "ta": f"{topic} க்காக Google தேடலை திறந்துவிட்டேன்."
    }
    st.markdown(f'<div class="assistant-message">{result[lang]}</div>', unsafe_allow_html=True)
    speak(result[lang], lang)

def open_google(lang="en"):
    open_responses = {
        "en": "Opening Google...",
        "hi": "Google खोल रहा हूँ...",
        "es": "Abriendo Google...",
        "ta": "Google திறக்கிறேன்..."
    }
    response = open_responses.get(lang, open_responses["en"])
    st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
    speak(response, lang)
    webbrowser.open("https://www.google.com")
    result = {
        "en": "Google has been opened.",
        "hi": "Google खोल दिया गया है।",
        "es": "Google ha sido abierto.",
        "ta": "Google திறக்கப்பட்டது."
    }
    st.markdown(f'<div class="assistant-message">{result[lang]}</div>', unsafe_allow_html=True)
    speak(result[lang], lang)

def search_wikipedia(topic, lang="en"):
    try:
        responses = {
            "en": f"Searching Wikipedia for {topic}...",
            "hi": f"{topic} के लिए विकिपीडिया खोज रहा हूँ...",
            "es": f"Buscando en Wikipedia por {topic}...",
            "ta": f"{topic} க்காக விக்கிப்பீடியாவில் தேடுகிறேன்..."
        }
        response = responses.get(lang, responses["en"])
        st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
        speak(response, lang)
        result = wikipedia.summary(topic, sentences=1)
        responses = {
            "en": result,
            "hi": result,  # Simplified, can be translated if needed
            "es": result,
            "ta": result
        }
        response = responses.get(lang, responses["en"])
        st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
        speak(response, lang)
    except wikipedia.exceptions.DisambiguationError:
        responses = {
            "en": "There are multiple results. Please specify further.",
            "hi": "एक से अधिक परिणाम हैं। कृपया और विस्तार से बताएं।",
            "es": "Hay múltiples resultados. Por favor, especifique más.",
            "ta": "பல முடிவுகள் உள்ளன. தயவு செய்து மேலும் குறிப்பிடவும்."
        }
        response = responses.get(lang, responses["en"])
        st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
        speak(response, lang)
    except wikipedia.exceptions.PageError:
        responses = {
            "en": "Sorry, I couldn't find relevant information.",
            "hi": "क्षमा करें, मुझे प्रासंगिक जानकारी नहीं मिली।",
            "es": "Lo siento, no pude encontrar información relevante.",
            "ta": "மன்னிக்கவும், தகவல் கிடைக்கவில்லை."
        }
        response = responses.get(lang, responses["en"])
        st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
        speak(response, lang)

def introduce_wednesday(lang="en"):
    intro_text = {
        "en": "Hello! I am Wednesday, your intelligent and intuitive voice assistant. I can instantly check the time, date, and battery percentage. Looking for information? I fetch answers from Google and Wikipedia in seconds. Need coding assistance? I generate Python, C, Java, and HTML code on demand. Want to take notes? Just say it, and I'll store your thoughts in Notepad. Entertainment is just a command away—I can play music, tell jokes, and keep you engaged. I can also adjust brightness, control volume, and perform quick calculations effortlessly. Whatever you need, just say the word—I'm always here to assist you!",
        "hi": "नमस्ते! मैं वेडनस्डे हूँ, आपका बुद्धिमान और सहज आवाज सहायक। मैं तुरंत समय, तारीख और बैटरी प्रतिशत की जाँच कर सकता हूँ। जानकारी चाहिए? मैं Google और विकिपीडिया से तुरंत जवाब ला सकता हूँ। कोडिंग सहायता चाहिए? मैं डिमांड पर पायथन, सी, जावा और HTML कोड जनरेट करता हूँ। नोट्स लेना चाहते हैं? बस कहें, और मैं आपके विचारों को नोटपैड में स्टोर कर दूँगा। मनोरंजन एक कमांड दूर है—मैं संगीत चला सकता हूँ, मजाक सुना सकता हूँ, और आपको व्यस्त रख सकता हूँ। मैं चमक समायोजित कर सकता हूँ, वॉल्यूम नियंत्रित कर सकता हूँ, और तेजी से गणना कर सकता हूँ। आपको जो भी चाहिए, बस कहें—मैं हमेशा आपकी मदद के लिए यहाँ हूँ!",
        "es": "¡Hola! Soy Wednesday, tu asistente de voz inteligente e intuitivo. Puedo verificar instantáneamente la hora, la fecha y el porcentaje de batería. ¿Buscas información? Obtengo respuestas de Google y Wikipedia en segundos. ¿Necesitas ayuda con código? Genero código en Python, C, Java y HTML bajo demanda. ¿Quieres tomar notas? Solo dilo, y guardaré tus pensamientos en Notepad. El entretenimiento está a un comando de distancia: puedo reproducir música, contar chistes y mantenerte entretenido. También puedo ajustar el brillo, controlar el volumen y realizar cálculos rápidos sin esfuerzo. ¡Lo que necesites, solo dilo, siempre estoy aquí para ayudarte!",
        "ta": "வணக்கம்! நான் வெட்னஸ்டே, உங்கள் புத்திசாலி மற்றும் சுலபமான குரல் உதவியாளர். நான் உடனடியாக நேரம், தேதி மற்றும் பேட்டரி சதவீதத்தை சரிபார்க்க முடியும். தகவல் தேவையா? நான் கூகுள் மற்றும் விக்கிப்பீடியாவில் இருந்து வினாடிகளில் பதில்களை பெறுகிறேன். குறியீடு உதவி தேவையா? நான் பைத்தான், சி, ஜாவா மற்றும் HTML குறியீடுகளை தேவைக்கு ஏற்ப உருவாக்குகிறேன். குறிப்புகள் எடுக்க விரும்புகிறீர்களா? சொல்லுங்கள், நான் உங்கள் எண்ணங்களை நோட்பேட்டில் சேமிக்கிறேன். பொழுதுபோக்கு ஒரு கட்டளையில் உள்ளது—நான் இசையை இயக்க முடியும், சிரிப்பு கூற முடியும் மற்றும் உங்களை ஈர்க்க முடியும். நான் பிரைட்னஸை சரிசெய்ய முடியும், ஒலியளவை கட்டுப்படுத்த முடியும் மற்றும் விரைவாக கணக்கீடுகளை செய்ய முடியும். உங்களுக்கு எதுவாகவும் தேவைப்பட்டால், சொல்லுங்கள்—நான் எப்போதும் உங்களுக்கு உதவ இங்கே இருக்கிறேன்!"
    }
    response = intro_text.get(lang, intro_text["en"])
    st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
    speak(response, lang)

def load_music():
    global playlist
    playlist = [os.path.join(music_folder, file) for file in os.listdir(music_folder) if file.endswith((".mp3", ".wav", ".ogg"))]
    if not playlist:
        response = "No music files found."
        st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
        speak(response)
        return False
    return True

def get_intent(query, lang="en"):
    if lang == "ta":  # Use indicnlp for Tamil tokenization
        tokens = indic_tokenize.trivial_tokenize(query.lower(), lang="ta")
    else:  # Use NLTK for other languages with fallback
        try:
            tokens = word_tokenize(query.lower())
        except LookupError:
            print("NLTK punkt not available. Falling back to simple split for English.")
            tokens = query.lower().split()
    intents = {
        "time": {"en": ["time"], "hi": ["समय"], "es": ["hora"], "ta": ["நேரம்"]},
        "date": {"en": ["date"], "hi": ["तारीख"], "es": ["fecha"], "ta": ["தேதி"]},
        "joke": {"en": ["joke"], "hi": ["मजाक"], "es": ["chiste"], "ta": ["நகைச்சுவை"]},
        "battery": {"en": ["battery percentage"], "hi": ["बैटरी प्रतिशत"], "es": ["porcentaje de batería"], "ta": ["பேட்டரி சதவீதம்"]},
        "website": {"en": ["youtube", "google", "facebook", "twitter", "instagram", "github", "linkedin"], "hi": ["यूट्यूब", "गूगल", "फेसबुक", "ट्विटर", "इंस्टाग्राम", "गिटहब", "लिंक्डइन"], "es": ["youtube", "google", "facebook", "twitter", "instagram", "github", "linkedin"], "ta": ["யூடியூப்", "கூகுள்", "ஃபேஸ்புக்", "ட்விட்டர்", "இன்ஸ்டாகிராம்", "கிட்ஹப்", "லிங்க்ட்இன்"]},
        "notepad": {"en": ["notepad"], "hi": ["नोटपैड"], "es": ["notepad"], "ta": ["நோட்பேட்"]},
        "play": {"en": ["play"], "hi": ["बजाओ"], "es": ["toca"], "ta": ["விளையாடு"]},
        "pause": {"en": ["pause"], "hi": ["रोकें"], "es": ["pausa"], "ta": ["நிறுத்து"]},
        "resume": {"en": ["resume", "continue playing"], "hi": ["फिर शुरू करें", "जारी रखें"], "es": ["reanudar", "continuar reproduciendo"], "ta": ["மீண்டும் தொடங்கு", "தொடர்ந்து இசை"]},
        "stop": {"en": ["stop music", "exit"], "hi": ["संगीत बंद करें", "बंद"], "es": ["detener música", "salir"], "ta": ["இசையை நிறுத்து", "வெளியேறு"]},
        "next": {"en": ["next song"], "hi": ["अगला गाना"], "es": ["siguiente canción"], "ta": ["அடுத்த பாடல்"]},
        "previous": {"en": ["previous song"], "hi": ["पिछला गाना"], "es": ["canción anterior"], "ta": ["முந்தைய பாடல்"]},
        "brightness": {"en": ["set brightness to"], "hi": ["चमक सेट करें"], "es": ["ajustar brillo a"], "ta": ["பிரைட்னஸை அமை"]},
        "volume": {"en": ["set volume to"], "hi": ["आवाज सेट करें"], "es": ["ajustar volumen a"], "ta": ["ஒலியளவை அமை"]},
        "calculate": {"en": ["calculate"], "hi": ["गणना करें"], "es": ["calcular"], "ta": ["கணக்கிடு"]},
        "search": {"en": ["search for"], "hi": ["के लिए खोजें"], "es": ["buscar"], "ta": ["தேடு"]},
        "wikipedia": {"en": ["wikipedia"], "hi": ["विकिपीडिया"], "es": ["wikipedia"], "ta": ["விக்கிப்பீடியா"]},
        "introduce": {"en": ["who are you", "introduce", "about yourself"], "hi": ["आप कौन हैं", "परिचय", "अपने बारे में"], "es": ["quién eres", "preséntate", "sobre ti"], "ta": ["நீ யார்", "அறிமுகம்", "நீயை பற்றி"]},
        "code": {"en": ["write", "code"], "hi": ["लिखो", "कोड"], "es": ["escribe", "código"], "ta": ["எழுது", "குறியீடு"]}
    }
    for intent, keywords in intents.items():
        if any(token in keywords.get(lang, keywords["en"]) for token in tokens):
            return intent, query
    return "unknown", query

def handle_intent(intent, query, lang="en"):
    if intent == "time":
        tell_time(lang)
    elif intent == "date":
        tell_date(lang)
    elif intent == "joke":
        tell_joke(lang)
    elif intent == "battery":
        tell_battery_percentage(lang)
    elif intent == "website":
        open_website(query, lang)
    elif intent == "notepad":
        open_notepad(lang)
        type_in_notepad(lang)
    elif intent == "play":
        song_name = " ".join(query.split()[1:]).strip() if len(query.split()) > 1 else ""
        play_music(song_name, lang)
    elif intent == "pause":
        pause_music(lang)
    elif intent == "resume":
        resume_music(lang)
    elif intent == "stop":
        response = {
            "en": "Goodbye!",
            "hi": "अलविदा!",
            "es": "¡Adiós!",
            "ta": "நன்றி, பிறகு சந்திப்போம்!"
        }
        st.markdown(f'<div class="assistant-message">{response[lang]}</div>', unsafe_allow_html=True)
        speak(response[lang], lang)
        return False
    elif intent == "next":
        play_next(lang)
    elif intent == "previous":
        play_previous(lang)
    elif intent == "brightness":
        try:
            target_value = int(re.search(r'\d+', query).group())
            set_brightness(target_value, lang)
        except (ValueError, AttributeError):
            responses = {
                "en": "Please specify a valid brightness level.",
                "hi": "कृपया एक वैध चमक स्तर निर्दिष्ट करें।",
                "es": "Por favor, especifique un nivel de brillo válido.",
                "ta": "தயவு செய்து ஒரு செல்லுபடியாகும் பிரைட்னஸ் அளவைக் குறிப்பிடவும்."
            }
            response = responses.get(lang, responses["en"])
            st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
            speak(response, lang)
    elif intent == "volume":
        try:
            target_value = int(re.search(r'\d+', query).group())
            set_volume(target_value, lang)
        except (ValueError, AttributeError):
            responses = {
                "en": "Please specify a valid volume level.",
                "hi": "कृपया एक वैध आवाज स्तर निर्दिष्ट करें।",
                "es": "Por favor, especifique un nivel de volumen válido.",
                "ta": "தயவு செய்து ஒரு செல்லுபடியாகும் ஒலியளவு அளவைக் குறிப்பிடவும்."
            }
            response = responses.get(lang, responses["en"])
            st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
            speak(response, lang)
    elif intent == "calculate":
        expression = " ".join(query.split()[1:]).strip()
        calculate(expression, lang)
    elif intent == "search":
        topic = " ".join(query.split()[1:]).strip()
        google_search(topic, lang)
    elif intent == "wikipedia":
        topic = " ".join(query.split()[1:]).strip()
        search_wikipedia(topic, lang)
    elif intent == "introduce":
        introduce_wednesday(lang)
    elif intent == "code":
        code_types = {"python": "Python", "c": "C", "java": "Java", "html": "HTML"}
        if any(code_type in query for code_type in code_types):
            for code_type in code_types:
                if code_type in query:
                    write_code(code_type, query, lang)
                    break
        else:
            responses = {
                "en": "Please specify a code type (python, c, java, html).",
                "hi": "कृपया कोड प्रकार निर्दिष्ट करें (पायथन, सी, जावा, एचटीएमएल)।",
                "es": "Por favor, especifique un tipo de código (python, c, java, html).",
                "ta": "தயவு செய்து ஒரு குறியீடு வகையைக் குறிப்பிடவும் (பைத்தான், சி, ஜாவா, HTML)."
            }
            response = responses.get(lang, responses["en"])
            st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
            speak(response, lang)
    else:
        unknown_responses = {
            "en": "I didn’t understand that. Can you repeat?",
            "hi": "मुझे समझ नहीं आया। क्या आप दोहरा सकते हैं?",
            "es": "No entendí eso. ¿Puedes repetir?",
            "ta": "எனக்கு புரியவில்லை. மீண்டும் சொல்ல முடியுமா?"
        }
        response = unknown_responses.get(lang, unknown_responses["en"])
        st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
        speak(response, lang)
    return True

def load_music():
    global playlist
    playlist = [os.path.join(music_folder, file) for file in os.listdir(music_folder) if file.endswith((".mp3", ".wav", ".ogg"))]
    if not playlist:
        response = "No music files found."
        st.markdown(f'<div class="assistant-message">{response}</div>', unsafe_allow_html=True)
        speak(response)
        return False
    return True

def run_wednesday():
    st.title("Wednesday - Your Multi-Language Voice Assistant")
    st.markdown('<div class="chat-container">', unsafe_allow_html=True)
    
    # Ask for language preference
    preferred_lang = ask_language()
    if not preferred_lang:
        query, detected_lang = listen("en-IN")
        preferred_lang = detected_lang if detected_lang in LANGUAGES else "en"
    
    greet(preferred_lang)
    if 'running' not in st.session_state:
        st.session_state.running = True

    while st.session_state.running:
        query, _ = listen(LANGUAGES[preferred_lang]["code"])
        if query:
            intent, query = get_intent(query, preferred_lang)
            st.session_state.running = handle_intent(intent, query, preferred_lang)
        time.sleep(1)
    st.markdown('</div>', unsafe_allow_html=True)

if __name__ == "__main__":
    run_wednesday()