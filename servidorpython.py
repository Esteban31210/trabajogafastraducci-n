import socket
import wave
import struct
from googletrans import Translator
import speech_recognition as sr
from scipy.io import wavfile
from scipy.signal import butter, lfilter
import numpy as np

# Configuración del servidor
server_ip = '0.0.0.0'
server_port_audio = 5000
server_port_text = 5001

# Configuración del archivo de audio
output_file = 'audio_output.wav'
filtered_file = 'filtered_audio_output.wav'
sample_rate = 44100
sample_width = 4  # 32 bits = 4 bytes
num_channels = 1
volume_increase_factor = 2.0  # Factor de aumento del volumen

def butter_lowpass(cutoff, fs, order=5):
    nyquist = 0.5 * fs
    normal_cutoff = cutoff / nyquist
    b, a = butter(order, normal_cutoff, btype='low', analog=False)
    return b, a

def butter_lowpass_filter(data, cutoff, fs, order=5):
    b, a = butter_lowpass(cutoff, fs, order=order)
    y = lfilter(b, a, data)
    return y

def increase_volume(data, factor):
    # Aumentar el volumen multiplicando por un factor
    return np.clip(data * factor, -32768, 32767).astype(np.int16)

def transcribe_audio(file_path):
    recognizer = sr.Recognizer()
    with sr.AudioFile(file_path) as source:
        audio_data = recognizer.record(source)
        try:
            text = recognizer.recognize_google(audio_data)
            return text
        except sr.UnknownValueError:
            return "No se pudo entender el audio"
        except sr.RequestError as e:
            return f"Error en la solicitud de Google Speech-to-Text: {e}"
        except Exception as e:
            return f"Error inesperado en la transcripción: {e}"

def translate_text(text, target_language='en'):
    translator = Translator()
    try:
        translated = translator.translate(text, dest=target_language)
        return translated.text
    except Exception as e:
        return f"Error en la traducción: {e}"

def save_audio_file(data, file_path):
    with wave.open(file_path, 'wb') as wf:
        wf.setnchannels(num_channels)
        wf.setsampwidth(sample_width // 2)  # Convertir a 16 bits = 2 bytes
        wf.setframerate(sample_rate)

        samples = struct.unpack('<' + 'i' * (len(data) // sample_width), data)
        samples_16bit = [int(s // 65536) for s in samples]
        data_16bit = struct.pack('<' + 'h' * len(samples_16bit), *samples_16bit)
        wf.writeframes(data_16bit)

def apply_low_pass_filter(input_file, output_file, cutoff=3000):
    sample_rate, data = wavfile.read(input_file)
    filtered_data = butter_lowpass_filter(data, cutoff, sample_rate)
    wavfile.write(output_file, sample_rate, filtered_data.astype(np.int16))

def start_server():
    # Crear sockets para audio y texto
    audio_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    audio_socket.bind((server_ip, server_port_audio))
    audio_socket.listen(1)
    print(f"Esperando conexión para audio en {server_ip}:{server_port_audio}")

    text_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    text_socket.bind((server_ip, server_port_text))
    text_socket.listen(1)
    print(f"Esperando conexión para texto en {server_ip}:{server_port_text}")

    # Aceptar conexión para audio
    audio_client, addr = audio_socket.accept()
    print(f"Conexión establecida para audio desde {addr}")

    # Recibir y guardar el archivo de audio
    audio_data = b''
    while True:
        data = audio_client.recv(4096)
        if not data:
            break
        if b"END" in data:
            audio_data += data.split(b"END")[0]
            break
        audio_data += data

    # Verificar si se recibió algún dato
    if audio_data:
        save_audio_file(audio_data, output_file)
        print("Archivo de audio guardado")

        # Aumentar el volumen
        sample_rate, data = wavfile.read(output_file)
        data = increase_volume(data, volume_increase_factor)
        wavfile.write(output_file, sample_rate, data)
        print("Volumen aumentado")

        # Aplicar filtro de baja frecuencia
        apply_low_pass_filter(output_file, filtered_file)
        print("Archivo de audio filtrado guardado")

        # Transcribir y traducir
        text = transcribe_audio(filtered_file)
        print(f"Texto transcrito: {text}")

        translated_text = translate_text(text)
        print(f"Texto traducido: {translated_text}")

        # Enviar el texto traducido al ESP32
        text_client, _ = text_socket.accept()
        print("Conexión establecida para texto")
        text_client.send((translated_text + "\n").encode())
        text_client.close()
    else:
        print("No se recibió ningún dato de audio.")

    audio_client.close()
    audio_socket.close()
    text_socket.close()

if __name__ == "__main__":
    start_server()
