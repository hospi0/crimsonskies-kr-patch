# -*- coding: utf-8 -*-
"""무전 음성 받아쓰기(영어, whisper large-v3) → work/asr.json {이름: {dur, a:[힌트 없음], b:[이름 힌트]}}
  C:\\claude\\utils\\whisper-venv\\Scripts\\python.exe tools/asr.py   (이어하기 됨)"""
import os, json, subprocess, io, wave, glob, numpy as np
from faster_whisper import WhisperModel
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FF = glob.glob(r'C:\claude\utils\ffmpeg*\bin\ffmpeg.exe')[0]; DST = os.path.join(ROOT, 'work', 'asr.json')
HOT = 'Nathan Zachary, Betty, Big John, Doc Fassenbiender, the Pandora, zeppelin, Cajuns, Von Essen, Die Spinne, Maria, Kahn, Navajo, Fortune Hunters, Blake Aviation, Sea Haven, Chicago, Hollywood Knights, Red Skull'
m = WhisperModel('large-v3', device='cuda', compute_type='float16')
R = json.load(open(DST, encoding='utf-8')) if os.path.exists(DST) else {}
V = sorted(glob.glob(os.path.join(ROOT, 'work', 'voice', '*.wav')))
for k, f in enumerate(V):
    n = os.path.basename(f)
    if n in R: continue
    r = subprocess.run([FF, '-v', 'error', '-i', f, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True)
    a = np.frombuffer(r.stdout, '<i2').astype('float32') / 32768
    if not len(a): print('풀기 실패', n, r.stderr[:100]); continue
    d = {'dur': round(len(a) / 16000, 2)}
    for key, hot in (('a', None), ('b', HOT)):
        s, _ = m.transcribe(a, language='en', beam_size=5, condition_on_previous_text=False, hotwords=hot, word_timestamps=(key == 'b'))
        d[key] = [[round(q.start, 2), round(q.end, 2), q.text.strip(), round(q.avg_logprob, 2), round(q.no_speech_prob, 2)] for q in s]
    R[n] = d
    if k % 50 == 0: json.dump(R, open(DST, 'w', encoding='utf-8'), ensure_ascii=False, indent=0); print(k, len(V), n, d['b'][:1], flush=True)
json.dump(R, open(DST, 'w', encoding='utf-8'), ensure_ascii=False, indent=0); print('끝', len(R))
