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
model = WhisperModel(a.modele, device='cpu', compute_type='int8')
segments, info = model.transcribe(a.audio, language=a.langue, word_timestamps=True)
words = [{'w': w.word.strip(), 't0': round(w.start, 3), 't1': round(w.end, 3)} for s in segments for w in (s.words or [])]
json.dump(words, open('mots.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f"mots.json : {len(words)} mots, {words[-1]['t1']:.1f} s" if words else 'Aucun mot détecté')
