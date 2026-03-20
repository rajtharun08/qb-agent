from fastapi import UploadFile
import whisper
import tempfile
import os

# Load Whisper model once at module level to avoid reloading on every request.
# Model size tradeoffs — larger = more accurate but slower:
#   tiny, base (fast, less accurate) → small, medium, large, turbo (slow, more accurate)
model = whisper.load_model("base")


class AudioService:
    async def transcribe_audio(self, file: UploadFile) -> dict:
        """
        Transcribe an uploaded audio file using OpenAI Whisper.

        Saves the incoming UploadFile to a temporary file on disk (required by
        Whisper's file-path API), runs transcription, then deletes the temp file.

        Returns a dict with:
            - transcript (str) : The recognised text.
            - language   (str) : The detected language code (e.g. "en").
            - duration   (float): Audio duration in seconds (used for WPM calculation).
        """
        print("AUDIO_SERVICE: Executing Whisper transcription")
        print(f"AUDIO_SERVICE: File received — {file.filename}")

        # Preserve original file extension so Whisper can infer the audio format
        suffix = os.path.splitext(file.filename or "audio.mp3")[-1] or ".mp3"

        # Write uploaded bytes to a named temp file
        # delete=False keeps it alive after the `with` block so Whisper can open it by path
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp:
            contents = await file.read()
            temp.write(contents)
            temp_path = temp.name

        try:
            print(f"AUDIO_SERVICE: Temp file created at {temp_path} (size: {len(contents)} bytes)")
            result = model.transcribe(temp_path)

            # Extract duration from last segment end time
            segments = result.get("segments", [])
            duration = segments[-1].get("end", 0.0) if segments else 0.0

            return {
                "transcript": result["text"],
                "language": result.get("language", "unknown"),
                "duration": duration,
            }
        finally:
            os.unlink(temp_path)