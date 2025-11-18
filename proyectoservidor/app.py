import socket

# Configuración del servidor
HOST = '0.0.0.0'  # Escucha en todas las interfaces de red
PORT = 8000      # Puerto que debe coincidir con el puerto en el ESP32

def save_audio_data(filename, data):
    """Guarda los datos de audio en un archivo."""
    with open(filename, 'wb') as f:
        f.write(data)

def main():
    # Crear un socket TCP
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, PORT))
        s.listen()
        
        print(f"Esperando conexión en {HOST}:{PORT}...")
        
        # Aceptar una conexión entrante
        conn, addr = s.accept()
        with conn:
            print(f"Conectado a {addr}")
            
            # Abrir un archivo para guardar los datos de audio
            with open('received_audio.raw', 'wb') as f:
                while True:
                    # Recibir datos en bloques
                    data = conn.recv(1024)
                    if not data:
                        break
                    f.write(data)

            print("Datos de audio recibidos y guardados en 'received_audio.raw'.")

if __name__ == "__main__":
    main()
