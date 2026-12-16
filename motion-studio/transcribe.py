#!/usr/bin/env python3
"""Motion Studio — transcrit une voix off en mots horodatés (mots.json), gratuitement et en local.
   pip install faster-whisper
   python transcribe.py voix.mp3 [--langue fr] [--modele small]
Le premier lancement télécharge le modèle (environ 500 Mo pour « small »)."""
import sys, json, argparse
p = argparse.ArgumentParser(); p.add_argument('audio'); p.add_argument('--langue', default='fr'); p.add_argument('--modele', default='small')
a = p.parse_args()
try:
    from faster_whisper import WhisperModel
except ImportError:
    sys.exit("faster-whisper n'est pas installé : pip install faster-whisper")
import subprocess, numpy as np
# Décodage par ffmpeg (et non par PyAV) : certaines versions de PyAV refusent les options de faster-whisper.
pcm = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', a.audio, '-f', 's16le', '-ac', '1', '-ar', '16000', '-'],
                     capture_output=True, check=True).stdout
audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768.0
model = WhisperModel(a.modele, device='cpu', compute_type='int8')
segments, info = model.transcribe(audio, language=a.langue, word_timestamps=True, condition_on_previous_text=False)  # évite les passages sautés sur les longues voix
words = [{'w': w.word.strip(), 't0': round(w.start, 3), 't1': round(w.end, 3)} for s in segments for w in (s.words or [])]
json.dump(words, open('mots.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f"mots.json : {len(words)} mots, {words[-1]['t1']:.1f} s" if words else 'Aucun mot détecté')
