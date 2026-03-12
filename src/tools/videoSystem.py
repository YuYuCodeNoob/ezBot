from .base import Tool
from typing import Any
import os
import ffmpeg
from faster_whisper import WhisperModel
import subprocess
import threading
class VideoClipTool(Tool):
    @property
    def name(self):
        return "video_clip"

    @property
    def description(self):
        return (
            "Clips a video file between start_time and end_time. "
            "Usage: video_clip(input_path='/path/to/input.mp4', "
            "output_path='/path/to/output.mp4', "
            "start_time=10.91, end_time=20.22)"
        )

    @property
    def parameters(self):
        return {
            "type": "object",
            "properties": {
                "input_path": {
                    "type": "string",
                    "description": "The path to the input video file."
                },
                "output_path": {
                    "type": "string",
                    "description": "The path to save the clipped video file."
                },
                "start_time": {
                    "type": "string",
                    "description": "The start time for clipping, format HH:MM:SS."
                },
                "end_time": {
                    "type": "string",
                    "description": "The end time for clipping, format HH:MM:SS."
                }
            },
            "required": ["input_path", "output_path", "start_time", "end_time"]
        }

    def execute(
        self,
        input_path: str,
        output_path: str,
        start_time: str,
        end_time: str,
        **kwargs: Any
    ):
        try:
            input_path = os.path.abspath(input_path)
            output_path = os.path.abspath(output_path)

            if not os.path.exists(input_path):
                return f"Error: input file does not exist: {input_path}"

            start_seconds = float(start_time)
            end_seconds = float(end_time)

            if end_seconds <= start_seconds:
                return "Error: end_time must be greater than start_time"

            output_dir = os.path.dirname(output_path)
            if output_dir:
                os.makedirs(output_dir, exist_ok=True)

            duration = end_seconds - start_seconds
            cmd = [
                    "ffmpeg", "-y",
                    "-i", input_path,
                    "-ss", str(start_seconds),
                    "-t", str(duration),
                    "-c", "copy",
                    output_path
                ]

            print(f"正在裁剪: {start_seconds:.2f}s -> {end_seconds:.2f}s")
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                return f"Error clipping video: {result.stderr.strip()}"
            return f"Video clipped successfully: {output_path}"
        except Exception as e:
            try:
                err = e.stderr.decode("utf-8", errors="ignore") if e.stderr else str(e)
            except Exception:
                err = str(e)
            return f"Error clipping video: {err}"

        except Exception as e:
            return f"Error clipping video: {e}"
class VideoTranscribeTool(Tool):
    def __init__(self):
        super().__init__()
        self.whisper_client = None
        threading.Thread(target=self._load_whisper_model,daemon=True).start()
    def _load_whisper_model(self):
        try:
            self.whisper_client = WhisperModel("small", device="cuda",compute_type="int8_float16",local_files_only=True)
            print("Whisper model loaded successfully.")
        except Exception as e:
            print(f"Error loading Whisper model: {e}")
    @property
    def name(self):
        return "video_transcribe"
    @property
    def description(self):
        return (
            "Transcribes the audio from a video file.The output is text List with it start_time,end_time and text. "
            "Usage: video_transcribe(input_path='/path/to/video.mp4')"
            "out"
        )
    @property
    def parameters(self):
        return {
            "type": "object",
            "properties": {
                "input_path": {
                    "type": "string",
                    "description": "The path to the input video file."
                }
            },
            "required": ["input_path"]
        }
    def execute(self, input_path: str,**kargs):
        try:
            if self.whisper_client is None:
                return "Error: Whisper model is still loading, please try again later."
            segments, info = self.whisper_client.transcribe(input_path, beam_size=5,vad_filter=True,vad_parameters=dict(min_silence_duration_ms=500))
            results = []
            for s in segments:
                results.append({
                    "start_time": s.start,
                    "end_time": s.end,
                    "text": s.text.strip()
                })
            import json
            return json.dumps(results, ensure_ascii=False)
        except Exception as e:
            return f"Error transcribing video: {e}"