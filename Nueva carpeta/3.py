import serial
import pyaudio
import numpy as np

# Configura la conexión serial con el ESP32-S3
ser = serial.Serial('COM3', 115200)  # Asegúrate de reemplazar 'COM3' con tu puerto serial

# Configura PyAudio
sample_rate = 44100
chunk_size = 1024  # Tamaño del bloque de audio a procesar
p = pyaudio.PyAudio()

# Abre el flujo de audio para reproducción
stream = p.open(format=pyaudio.paInt16,
                channels=1,
                rate=sample_rate,
                output=True)

print("Iniciando la captura y reproducción de audio...")

buffer = []

while True:
    try:
        if ser.in_waiting > 0:
            # Lee una línea del puerto serial
            line = ser.readline().strip()

            # Divide la línea en datos individuales
            samples = line.split()
            audio_data = []
            for sample in samples:
                try:
                    # Convierte el dato a un valor entero
                    value = int(sample)
                    # Asegúrate de que el valor esté en el rango válido para 16 bits
                    value = max(-32768, min(32767, value))
                    audio_data.append(value)
                except ValueError:
                    continue

            # Añadir datos al buffer
            if audio_data:
                buffer.extend(audio_data)

            # Procesar el buffer en bloques
            while len(buffer) >= chunk_size:
                block = buffer[:chunk_size]
                buffer = buffer[chunk_size:]

                # Convierte el bloque a un array numpy y lo envía al flujo de audio
                audio_array = np.array(block, dtype=np.int16)
                stream.write(audio_array.tobytes())

    except Exception as e:
        print(f"Error: {e}")
        break

# Cierra el flujo y PyAudio
stream.stop_stream()
stream.close()
p.terminate()
