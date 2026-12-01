"""Multimodal catalog and explicit local inference adapters for image, audio and video."""
from pathlib import Path
from .learning_common import data_root, read_json, write_json

class AuraMultimodal:
    def __init__(self):
        self.path=data_root()/"multimodal_assets.json"
    def capabilities(self):
        import importlib.util
        return {
          "image":{"Pillow":importlib.util.find_spec("PIL") is not None,"transformers":importlib.util.find_spec("transformers") is not None,"torch":importlib.util.find_spec("torch") is not None,"diffusers":importlib.util.find_spec("diffusers") is not None},
          "audio":{"soundfile":importlib.util.find_spec("soundfile") is not None,"librosa":importlib.util.find_spec("librosa") is not None,"transformers":importlib.util.find_spec("transformers") is not None,"pyttsx3":importlib.util.find_spec("pyttsx3") is not None},
          "video":{"cv2":importlib.util.find_spec("cv2") is not None,"imageio":importlib.util.find_spec("imageio") is not None,"imageio_ffmpeg":importlib.util.find_spec("imageio_ffmpeg") is not None,"torch":importlib.util.find_spec("torch") is not None}
        }
    def register(self,path,modality,description="",license="unknown"):
        p=Path(path).expanduser().resolve()
        if not p.is_file(): raise FileNotFoundError(str(p))
        if modality not in ("image","audio","video"): raise ValueError("modality must be image, audio or video")
        items=read_json(self.path,[])
        item={"path":str(p),"modality":modality,"description":str(description)[:2000],"license":str(license)}
        items.append(item); write_json(self.path,items); return item
    def list(self): return read_json(self.path,[])
    def image_caption(self,image_path,model,local_files_only=True):
        try: from transformers import pipeline
        except ImportError as exc: raise RuntimeError("Install the image/training extras first.") from exc
        p=Path(image_path).expanduser().resolve()
        if not p.is_file(): raise FileNotFoundError(str(p))
        runner=pipeline("image-to-text",model=model,model_kwargs={"local_files_only":bool(local_files_only)})
        return runner(str(p))
    def transcribe_audio(self,audio_path,model,local_files_only=True):
        try: from transformers import pipeline
        except ImportError as exc: raise RuntimeError("Install the audio/training extras first.") from exc
        p=Path(audio_path).expanduser().resolve()
        if not p.is_file(): raise FileNotFoundError(str(p))
        runner=pipeline("automatic-speech-recognition",model=model,model_kwargs={"local_files_only":bool(local_files_only)})
        return runner(str(p))
    def text_to_speech(self,text,output_path,voice=None,rate=None):
        try: import pyttsx3
        except ImportError as exc: raise RuntimeError("Install the optional pyttsx3 audio dependency.") from exc
        output=Path(output_path).expanduser().resolve()
        output.parent.mkdir(parents=True,exist_ok=True)
        engine=pyttsx3.init()
        if voice: engine.setProperty("voice",voice)
        if rate: engine.setProperty("rate",max(80,min(int(rate),300)))
        engine.save_to_file(str(text),str(output)); engine.runAndWait()
        return {"audio_file":str(output),"bytes":output.stat().st_size if output.exists() else 0}
    def text_to_audio(self,text,model,output_path,local_files_only=True):
        try:
            from transformers import pipeline
            import soundfile as sf
        except ImportError as exc: raise RuntimeError("Install transformers and soundfile for neural audio generation.") from exc
        runner=pipeline("text-to-audio",model=model,model_kwargs={"local_files_only":bool(local_files_only)})
        result=runner(str(text))
        output=Path(output_path).expanduser().resolve(); output.parent.mkdir(parents=True,exist_ok=True)
        sf.write(str(output),result["audio"],result["sampling_rate"])
        return {"audio_file":str(output),"sampling_rate":result["sampling_rate"]}
    def extract_video_frames(self,video_path,output_dir,every_seconds=1.0,max_frames=300):
        try: import cv2
        except ImportError as exc: raise RuntimeError("Install the video extras (OpenCV) first.") from exc
        source=Path(video_path).expanduser().resolve()
        if not source.is_file(): raise FileNotFoundError(str(source))
        target=Path(output_dir).expanduser().resolve(); target.mkdir(parents=True,exist_ok=True)
        cap=cv2.VideoCapture(str(source))
        if not cap.isOpened(): raise ValueError("Could not open video.")
        fps=cap.get(cv2.CAP_PROP_FPS) or 1.0; interval=max(1,int(fps*max(0.1,float(every_seconds))))
        frames=[]; index=0
        try:
            while len(frames)<max(1,min(int(max_frames),3000)):
                ok,frame=cap.read()
                if not ok: break
                if index%interval==0:
                    path=target/("frame_%06d.jpg"%index)
                    if not cv2.imwrite(str(path),frame): raise IOError("Could not save video frame.")
                    frames.append(str(path))
                index+=1
        finally: cap.release()
        return {"frames":frames,"count":len(frames),"fps":fps}
    def save_generated_video(self,frames,output_path,fps=8):
        try: import imageio.v2 as imageio
        except ImportError as exc: raise RuntimeError("Install imageio and imageio-ffmpeg for video output.") from exc
        if not frames: raise ValueError("The video pipeline returned no frames.")
        output=Path(output_path).expanduser().resolve(); output.parent.mkdir(parents=True,exist_ok=True)
        imageio.mimsave(str(output),frames,fps=max(1,min(int(fps),60)))
        return {"video_file":str(output),"frames":len(frames)}
    def generate_image(self,model,prompt,output_path,local_files_only=True):
        try:
            import torch
            from diffusers import AutoPipelineForText2Image
        except ImportError as exc:
            raise RuntimeError("Install the video/image extras (diffusers and torch).") from exc
        pipe=AutoPipelineForText2Image.from_pretrained(str(model),local_files_only=bool(local_files_only))
        pipe=pipe.to("cuda" if torch.cuda.is_available() else "cpu")
        result=pipe(str(prompt))
        if not result.images: raise RuntimeError("Image model returned no images.")
        output=Path(output_path).expanduser().resolve(); output.parent.mkdir(parents=True,exist_ok=True)
        result.images[0].save(output)
        return {"image_file":str(output),"bytes":output.stat().st_size}
    def generate_video(self,model,prompt,output_path,fps=8,local_files_only=True):
        try:
            import torch
            from diffusers import DiffusionPipeline
        except ImportError as exc:
            raise RuntimeError("Install the video extras (diffusers and torch).") from exc
        pipe=DiffusionPipeline.from_pretrained(str(model),local_files_only=bool(local_files_only),trust_remote_code=False)
        pipe=pipe.to("cuda" if torch.cuda.is_available() else "cpu")
        result=pipe(prompt=str(prompt))
        frames=getattr(result,"frames",None)
        if frames and isinstance(frames[0],list): frames=frames[0]
        if not frames: raise RuntimeError("The selected diffusion pipeline did not return video frames.")
        return self.save_generated_video(frames,output_path,fps)


    def analyze_video(self,video_path,model,output_dir,every_seconds=2.0,max_frames=24):
        try: from transformers import pipeline
        except ImportError as exc: raise RuntimeError("Install the image/training extras first.") from exc
        extracted=self.extract_video_frames(video_path,output_dir,every_seconds,max_frames)
        runner=pipeline("image-to-text",model=model,model_kwargs={"local_files_only":True})
        captions=[]
        for frame in extracted["frames"]:
            captions.append({"frame":frame,"caption":runner(frame)})
        return {"video":str(Path(video_path).expanduser().resolve()),"frames_analyzed":len(captions),"captions":captions}

MULTIMODAL=AuraMultimodal()
