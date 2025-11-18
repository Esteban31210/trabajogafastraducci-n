import serial
import speech_recognition as sr
import time
from googletrans import Translator

# Configura la conexión serial con el ESP32-S3
try:
    ser = serial.Serial('COM3', 115200)  # Asegúrate de reemplazar 'COM3' con el puerto correcto
    print("Conexión serial establecida.")
except serial.SerialException as e:
    print(f"No se pudo abrir el puerto serial: {e}")
    exit()

# Inicializar el reconocimiento de voz
recognizer = sr.Recognizer()

# Inicializar el traductor de Google
translator = Translator()

# Función para traducir texto usando googletrans
def translate_text(text, target_lang='es'):
    try:
        result = translator.translate(text, dest=target_lang)
        return result.text
    except Exception as e:
        return f"Error en la traducción: {e}"

# Función para ajustar el texto en líneas sin cortar palabras
def wrap_text(text, max_length=22):
    words = text.split()
    lines = []
    current_line = ""

    for word in words:
        if len(current_line) + len(word) + 1 <= max_length:
            if current_line:
                current_line += ' '
            current_line += word
        else:
            lines.append(current_line)
            current_line = word

    if current_line:
        lines.append(current_line)

    return lines

def process_audio(data):
    # Guarda los datos de audio a un archivo temporal
    with open("temp.wav", "wb") as f:
        f.write(data)
    
    # Usa SpeechRecognition para convertir audio en texto
    recognizer = sr.Recognizer()
    with sr.AudioFile("temp.wav") as source:
        audio = recognizer.record(source)
        try:
            text = recognizer.recognize_google(audio, language='es-ES')
            return text
        except sr.UnknownValueError:
            return "No se pudo entender el audio"
        except sr.RequestError as e:
            return f"Error al solicitar resultados: {e}"

while True:
    try:
        if ser.in_waiting > 0:
            audio_data = ser.read(512)  # Lee datos del puerto serial
            text = process_audio(audio_data)

            # Traducir el texto al inglés
            translated_text = translate_text(text, target_lang='en')
            print(f"Texto traducido: {translated_text}")

            # Dividir el texto traducido en líneas sin cortar palabras
            lines = wrap_text(translated_text, max_length=32)

            # Enviar el texto al ESP32-S3
            for line in lines:
                if line.strip():
                    ser.write(line.encode() + b'\n')
                    ser.flush()
                    time.sleep(0.5)
    except serial.SerialException as e:
        print(f"Error en la conexión serial: {e}")
        ser.close()
        break
    time.sleep(1)
