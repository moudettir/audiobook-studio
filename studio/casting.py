"""AU-G5: create fictional speaker references and render bilingual auditions."""
import argparse, json, os, subprocess, time
from pathlib import Path
from studio.pilot import inspect_wav

ROLES = {
    "narrator": {"description": "Adult male literary narrator, warm resonant mid-low voice, calm thoughtful expressive natural speech, never theatrical", "seed": 41, "speed": 0.90, "fr": "Il y a des questions auxquelles on répond trop vite. Le silence, parfois, nous apprend à mieux écouter.", "ar": "ثَمَّةَ أَسْئِلَةٌ نُجِيبُ عَنْهَا بِسُرْعَةٍ زَائِدَةٍ. وَالصَّمْتُ، أَحْيَانًا، يُعَلِّمُنَا حُسْنَ الْإِصْغَاءِ."},
    "curious": {"description": "Young adult male, light bright clear voice, curious and spontaneous, thoughtful questions, natural conversational rhythm", "seed": 52, "speed": 0.98, "fr": "Mais comment le sait-on ? Et si la personne que nous jugeons avait une autre histoire à raconter ?", "ar": "وَلَكِنْ كَيْفَ نَعْرِفُ ذَلِكَ؟ مَاذَا لَوْ كَانَ لِمَنْ نَحْكُمُ عَلَيْهِ حِكَايَةٌ أُخْرَى؟"},
    "assured": {"description": "Mature male, firm clear midrange voice, composed and confident, slightly dry irony, measured articulation, natural", "seed": 63, "speed": 0.95, "fr": "Il me semble pourtant que la réponse est simple. Encore faudrait-il que nous posions la bonne question.", "ar": "يَبْدُو لِي مَعَ ذَلِكَ أَنَّ الْجَوَابَ بَسِيطٌ. لَكِنْ عَلَيْنَا أَوَّلًا أَنْ نَطْرَحَ السُّؤَالَ الصَّحِيحَ."},
    "passerby": {"description": "Adult female, warm distinct clear voice, perceptive and understated, quiet confidence, subtle expression, natural speech", "seed": 74, "speed": 0.95, "fr": "Peut-être. Mais il arrive que celui qui passe sans rien dire ait remarqué ce que les autres ne voient plus.", "ar": "رُبَّمَا. لَكِنَّ مَنْ يَمُرُّ صَامِتًا قَدْ يَلْحَظُ مَا لَمْ يَعُدِ الْآخَرُونَ يَرَوْنَهُ."}
}
REF_TEXT = "Il arrive que les mots nous échappent. Alors nous regardons autrement ce qui nous entoure. Une porte ouverte, une lumière au loin, et le temps reprend doucement son cours."

def main():
    p=argparse.ArgumentParser()
    p.add_argument("stage",choices=["reference","audition"])
    p.add_argument("--role",choices=ROLES,required=True)
    p.add_argument("--out",type=Path,default=Path("out"))
    a=p.parse_args()
    import torch
    import numpy as np
    torch.set_num_threads(min(4,os.cpu_count() or 1))
    r=ROLES[a.role]
    a.out.mkdir(parents=True,exist_ok=True)
    ref=a.out/"reference.wav"
    if a.stage=="reference":
        import soundfile as sf
        from voxcpm import VoxCPM
        model=VoxCPM.from_pretrained("openbmb/VoxCPM2",device="cpu",optimize=False,load_denoiser=False)
        wav=model.generate(text=f"({r['description']}, native French pronunciation){REF_TEXT}",cfg_value=2.0,inference_timesteps=10,seed=r["seed"],normalize=False,denoise=False,max_len=768)
        if not np.isfinite(wav).all() or np.max(np.abs(wav))<1e-5:
            raise RuntimeError("Invalid reference")
        sf.write(ref,wav,model.tts_model.sample_rate,subtype="PCM_16")
        info=inspect_wav(ref)
        info.update(source="VoxCPM2 fictional voice design; no human reference recording",description=r["description"],text=REF_TEXT,seed=r["seed"])
        (a.out/"reference.json").write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding="utf-8")
        print(info,flush=True)
        return
    import torchaudio
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    if not ref.exists():
        raise FileNotFoundError(ref)
    model=ChatterboxMultilingualTTS.from_pretrained(device="cpu",t3_model="v3")
    report={"role":a.role,"engine":"Chatterbox Multilingual V3","reference_sha256":inspect_wav(ref)["sha256"],"reference_language":"fr","cross_language_ar":"experimental, verify accent and identity","clips":[]}
    for lang in ("fr","ar"):
        torch.manual_seed(r["seed"])
        t=time.monotonic()
        with torch.inference_mode():
            wav=model.generate(r[lang],language_id=lang,audio_prompt_path=str(ref),exaggeration=0.45,cfg_weight=0.35,temperature=0.7)
        if not torch.isfinite(wav).all() or wav.abs().max().item()<1e-5:
            raise RuntimeError("Invalid audition")
        raw=a.out/f"{a.role}_{lang}_raw.wav"
        torchaudio.save(str(raw),wav.detach().cpu(),model.sr,encoding="PCM_S",bits_per_sample=16)
        mp3=a.out/f"{a.role}_{lang}.mp3"
        subprocess.run(["ffmpeg","-nostdin","-hide_banner","-loglevel","error","-y","-i",str(raw),"-af",f"atempo={r['speed']}","-codec:a","libmp3lame","-b:a","128k",str(mp3)],check=True)
        meta=inspect_wav(raw)
        meta.update(language=lang,text=r[lang],raw=raw.name,mp3=mp3.name,speed=r["speed"],generation_seconds=round(time.monotonic()-t,2))
        report["clips"].append(meta)
        (a.out/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
        print(meta,flush=True)

if __name__=="__main__":
    main()
