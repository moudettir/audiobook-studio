"""Compare VoxCPM2 with Chatterbox on identical public-safe samples."""
import argparse, json, os, subprocess, time
from pathlib import Path
from studio.pilot import SAMPLES, inspect_wav

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--lang",choices=SAMPLES,required=True)
    p.add_argument("--out",type=Path,default=Path("out"))
    a=p.parse_args()
    import torch
    import numpy as np
    import soundfile as sf
    from voxcpm import VoxCPM
    torch.set_num_threads(min(4,os.cpu_count() or 1))
    a.out.mkdir(parents=True,exist_ok=True)
    t=time.monotonic()
    model=VoxCPM.from_pretrained("openbmb/VoxCPM2",device="cpu",optimize=False,load_denoiser=False)
    report={"model":"VoxCPM2","device":"cpu","language":a.lang,"load_seconds":round(time.monotonic()-t,2),"clips":[]}
    control="Adult male literary narrator, warm, calm, natural, thoughtful, restrained emotion, clear "+("French pronunciation" if a.lang=="fr" else "Modern Standard Arabic pronunciation")
    for i,text in enumerate(SAMPLES[a.lang],1):
        t=time.monotonic()
        wav=model.generate(text=f"({control}){text}",cfg_value=2.0,inference_timesteps=10,seed=42,normalize=False,denoise=False,max_len=512)
        elapsed=time.monotonic()-t
        if not np.isfinite(wav).all() or np.max(np.abs(wav))<1e-5:
            raise RuntimeError("Invalid or silent output")
        path=a.out/f"{a.lang}_{i:02d}.wav"
        sf.write(path,wav,model.tts_model.sample_rate,subtype="PCM_16")
        meta=inspect_wav(path)
        meta.update(file=path.name,text=text,generation_seconds=round(elapsed,2),rtf=round(elapsed/meta["seconds"],2),control=control)
        report["clips"].append(meta)
        (a.out/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
        print(json.dumps(meta,ensure_ascii=False),flush=True)
        subprocess.run(["ffmpeg","-nostdin","-hide_banner","-loglevel","error","-y","-i",str(path),"-codec:a","libmp3lame","-b:a","128k",str(path.with_suffix(".mp3"))],check=True)

if __name__=="__main__":
    main()
