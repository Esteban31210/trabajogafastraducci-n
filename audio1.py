import serial
import speech_recognition as sr
import time
from googletrans import Translator

# Configura la conexión serial con el ESP32-S3
try:
    ser = serial.Serial('COM3', 115200)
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
        # Si agregar la palabra a la línea actual no excede el límite
        if len(current_line) + len(word) + 1 <= max_length:
            if current_line:
                current_line += ' '
            current_line += word
        else:
            # Añadir la línea completa y empezar una nueva línea
            lines.append(current_line)
            current_line = word

    # Añadir la última línea si no está vacía
    if current_line:
        lines.append(current_line)

    return lines

with sr.Microphone() as source:
    print("Ajustando el ruido ambiental, por favor espere...")
    recognizer.adjust_for_ambient_noise(source)
    print("Listo para escuchar...")

    while True:
        try:
            audio = recognizer.listen(source)
            # Reconocer el audio en español
            text = recognizer.recognize_google(audio, language='es-ES')
            print(f"Texto reconocido: {text}")

            # Traducir el texto al inglés
            translated_text = translate_text(text, target_lang='en')
            print(f"Texto traducido: {translated_text}")

            # Dividir el texto traducido en líneas sin cortar palabras
            lines = wrap_text(translated_text, max_length=32)  # Ajusta max_length según el tamaño de la pantalla

            # Enviar el texto al ESP32-S3
            for line in lines:
                # Asegúrate de que no se envíe una línea vacía
                if line.strip():
                    ser.write(line.encode() + b'\n')  # Envía cada línea al ESP32-S3
                    ser.flush()  # Asegúrate de que los datos se envíen
                    time.sleep(0.5)  # Espera medio segundo entre líneas
        except sr.UnknownValueError:
            print("No se pudo entender el audio")
        except sr.RequestError as e:
            print(f"Error al solicitar resultados: {e}")
        except serial.SerialException as e:
            print(f"Error en la conexión serial: {e}")
            ser.close()
            break
        time.sleep(1)
