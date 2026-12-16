"""Neural CPU feasibility pilot. Public-safe synthetic test text only."""
import argparse, hashlib, json, os, subprocess, time, wave
from pathlib import Path

SAMPLES = {
    "fr": ["Il y a des questions auxquelles on répond trop vite. Le silence, parfois, nous apprend à mieux écouter.", "Un homme ouvre une porte. Il ignore encore si quelqu'un l'attend de l'autre côté."],
    "ar": ["ثَمَّةَ أَسْئِلَةٌ نُجِيبُ عَنْهَا بِسُرْعَةٍ زَائِدَةٍ. وَالصَّمْتُ، أَحْيَانًا، يُعَلِّمُنَا حُسْنَ الْإِصْغَاءِ.", "يَفْتَحُ رَجُلٌ بَابًا، وَلَا يَدْرِي بَعْدُ إِنْ كَانَ أَحَدٌ يَنْتَظِرُهُ عَلَى الْجَانِبِ الْآخَرِ."]
}
def inspect_wav(path):
    with wave.open(str(path), "rb") as w:
        n, sr, channels = w.getnframes(), w.getframerate(), w.getnchannels()
        data = w.readframes(n)
    if not n or sr <= 0 or not any(data):
        raise ValueError("Empty or silent WAV")
    return {"seconds": round(n/sr, 3), "sample_rate": sr, "channels": channels,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--lang", choices=SAMPLES, required=True)
    p.add_argument("--out", type=Path, default=Path("out"))
    a = p.parse_args()
    import torch
    import torchaudio
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    torch.set_num_threads(min(4, os.cpu_count() or 1))
    torch.manual_seed(2026)
    a.out.mkdir(parents=True, exist_ok=True)
    t = time.monotonic()
    model = ChatterboxMultilingualTTS.from_pretrained(device="cpu", t3_model="v3")
    report = {"model":"Chatterbox Multilingual V3","language":a.lang,"device":"cpu","torch":torch.__version__,"voice":"built-in, not final casting","load_seconds":round(time.monotonic()-t,2),"clips":[]}
    for i,text in enumerate(SAMPLES[a.lang],1):
        t = time.monotonic()
        with torch.inference_mode():
            wav = model.generate(text, language_id=a.lang, exaggeration=0.5, cfg_weight=0.35, temperature=0.7)
        if not torch.isfinite(wav).all() or wav.abs().max().item() < 1e-5:
            raise RuntimeError("Invalid or silent output")
        path = a.out / f"{a.lang}_{i:02d}.wav"
        torchaudio.save(str(path),wav.detach().cpu(),model.sr,encoding="PCM_S",bits_per_sample=16)
        elapsed = time.monotonic()-t
        meta = inspect_wav(path)
        meta.update(file=path.name,text=text,generation_seconds=round(elapsed,2),rtf=round(elapsed/meta["seconds"],2))
        subprocess.run(["ffmpeg","-nostdin","-hide_banner","-loglevel","error","-y","-i",str(path),"-codec:a","libmp3lame","-b:a","128k",str(path.with_suffix(".mp3"))],check=True)
        report["clips"].append(meta)
        (a.out/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
        print(json.dumps(meta,ensure_ascii=False),flush=True)

if __name__ == "__main__":
    main()
