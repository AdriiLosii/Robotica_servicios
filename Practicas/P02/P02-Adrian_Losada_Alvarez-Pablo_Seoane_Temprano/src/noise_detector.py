#!/usr/bin/env python
# encoding: utf-8

import pyaudio
import numpy as np
import time


# Inicializar PyAudio
audio = pyaudio.PyAudio()

# Parámetros de audio
FORMAT = pyaudio.paInt16  # Formato de audio
CHANNELS = 1               # Canal mono
RATE = 44100               # Frecuencia de muestreo
CHUNK = 1024               # Tamaño del buffer


# Convierte el volumen a decibelios
def calculate_decibel():
    # Leer datos de audio
    data = stream.read(CHUNK)
    audio_data = np.frombuffer(data, dtype=np.int16)
    volume = np.linalg.norm(audio_data)  # Calcular el volumen

    return 20 * np.log10(volume) if volume > 0 else -np.inf


# Main:
if __name__ == "__main__":
    # Intentar abrir el stream de audio
    try:
        stream = audio.open(format=FORMAT, channels=CHANNELS, rate=RATE, input=True, frames_per_buffer=CHUNK)
    except OSError as e:
        print(f"Error al abrir el stream de audio: {e}")
        audio.terminate()
        exit()

    # Bucle principal de procesamiento
    try:
        while True:
            # Calcular los decibelios
            decibels = calculate_decibel()
            
            # Determinar si el entorno es ruidoso o normal
            if decibels >= 75:
                print(f"Nivel de ruido: {decibels:.2f} dB - Entorno ruidoso")
            elif decibels >= 50:
                print(f"Nivel de ruido: {decibels:.2f} dB - Entorno normal")
            else:
                print(f"Nivel de ruido: {decibels:.2f} dB - Entorno silencioso")

            time.sleep(0.1)  # Esperar un tiempo antes de la siguiente lectura

    except KeyboardInterrupt:
        print("Detección de ruido interrumpida por el usuario.")

    # Liberar los recursos
    stream.stop_stream()
    stream.close()
    audio.terminate()