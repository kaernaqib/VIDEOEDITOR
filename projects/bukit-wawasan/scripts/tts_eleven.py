"""ElevenLabs TTS dengan masa setiap perkataan (endpoint with-timestamps), cache ikut hash teks.

Kunci API TIDAK disimpan di sini: dalam sesi cloud proxy suntik header xi-api-key untuk api.elevenlabs.io;
di PC set env ELEVENLABS_API_KEY.

    from tts_eleven import tts
    mp3, dur, words = tts("Tengah-tengah Puchong...", cache_dir)   # words = [{w, s, e}]
"""
import base64, hashlib, json, os, subprocess, sys
from pathlib import Path

VOICE = "A25nd4FfvMM8RUpuDPmV"          # DakStone - Warm Malaysian Storyteller (dia pilih 30 Dis; dulu Daud M Narrator VbhRlZCHaUh9hxeUyRBD)
MODEL = "eleven_multilingual_v2"
SETTINGS = {"stability": 0.35, "similarity_boost": 0.8, "style": 0.6, "use_speaker_boost": True}   # 24 Dis: lebih ekspresif, santai


def _words(al):
    ch, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    out, cur, s, e = [], "", None, None
    for c, a, b in zip(ch, st, en):
        if c.isspace():
            if cur:
                out.append({"w": cur, "s": s, "e": e}); cur = ""
            continue
        if not cur:
            s = a
        cur += c; e = b
    if cur:
        out.append({"w": cur, "s": s, "e": e})
    return out


def tts(text, cache_dir, voice=VOICE, model=MODEL, speed=1.0):
    cache = Path(cache_dir); cache.mkdir(parents=True, exist_ok=True)
    h = hashlib.sha1(f"{voice}|{model}|{speed}|{json.dumps(SETTINGS, sort_keys=True)}|{text}".encode()).hexdigest()[:16]
    mp3, js = cache / f"{h}.mp3", cache / f"{h}.json"
    if not (mp3.exists() and js.exists()):
        body = {"text": text, "model_id": model, "voice_settings": {**SETTINGS, "speed": speed}}
        bf = cache / f"{h}.req.json"; bf.write_text(json.dumps(body, ensure_ascii=False), encoding="utf-8")
        key = os.environ.get("ELEVENLABS_API_KEY", "proxy-injected")
        r = subprocess.run(["curl", "-s", "-X", "POST",
                            f"https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128",
                            "-H", f"xi-api-key: {key}", "-H", "Content-Type: application/json",
                            "--data-binary", f"@{bf}"], capture_output=True)
        bf.unlink(missing_ok=True)
        try:
            d = json.loads(r.stdout)
            mp3.write_bytes(base64.b64decode(d["audio_base64"]))
        except Exception:
            sys.exit(f"ElevenLabs gagal untuk: {text[:60]}...\n{r.stdout[:500]!r} {r.stderr[:300]!r}")
        words = _words(d["alignment"])
        js.write_text(json.dumps({"text": text, "words": words}, ensure_ascii=False), encoding="utf-8")
    words = json.loads(js.read_text(encoding="utf-8"))["words"]
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp3)],
                               capture_output=True, text=True).stdout)
    return str(mp3), dur, words


if __name__ == "__main__":
    p, d, w = tts(" ".join(sys.argv[2:]), sys.argv[1])
    print(p, f"{d:.2f}s", " ".join(f"{x['w']}@{x['s']:.2f}" for x in w))
