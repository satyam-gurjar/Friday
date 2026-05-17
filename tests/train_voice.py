import sounddevice as sd
import numpy as np
import soundfile as sf
import json
from resemblyzer import VoiceEncoder, preprocess_wav

encoder = VoiceEncoder()

ADMIN_NAME = "Satya"
FILE_NAME = "voice_profiles.json"


def record_audio(duration=4, fs=16000):
    print("🎤 Speak now...")
    audio = sd.rec(int(duration * fs), samplerate=fs, channels=1)
    sd.wait()
    return audio.flatten(), fs


def get_embedding(audio, fs):
    sf.write("temp.wav", audio, fs)
    wav = preprocess_wav("temp.wav")
    embedding = encoder.embed_utterance(wav)
    return embedding.tolist()


def save_embeddings(name, embeddings):
    data = {name: {"embeddings": embeddings}}
    with open(FILE_NAME, "w") as f:
        json.dump(data, f, indent=4)


def main():
    embeddings = []

    for i in range(5):
        input(f"\nPress Enter to record sample {i+1}...")
        audio, fs = record_audio()
        emb = get_embedding(audio, fs)
        embeddings.append(emb)
        print(f"✅ Sample {i+1} saved")

    save_embeddings(ADMIN_NAME, embeddings)
    print("\n🎉 Training complete!")


if __name__ == "__main__":
    main()