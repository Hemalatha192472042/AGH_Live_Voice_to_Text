
import os
import json
import asyncio
import tempfile

from fastapi import (
    FastAPI,
    UploadFile,
    File,
    HTTPException,
    WebSocket,
    WebSocketDisconnect
)
from fastapi.middleware.cors import CORSMiddleware
from faster_whisper import WhisperModel


app = FastAPI(
    title="AGH Live Voice-to-Text",
    description="Live speech recognition using Faster-Whisper and WebSockets",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

model = None


# ------------------------------------------
# LOAD MODEL
# ------------------------------------------

@app.on_event("startup")
def load_model():
    global model

    print("Loading Faster-Whisper base model...")

    model = WhisperModel(
        "base",
        device="cpu",
        compute_type="int8",
        local_files_only=True
    )

    print("Faster-Whisper model loaded successfully!")


# ------------------------------------------
# TRANSCRIPTION
# ------------------------------------------

def recognize_audio(audio_path, sensitivity=0.5):

    threshold = max(0.2, min(0.8, sensitivity))

    segments, info = model.transcribe(
        audio_path,
        language="en",
        beam_size=5,
        vad_filter=True,
        vad_parameters={
            "threshold": threshold,
            "min_speech_duration_ms": 200,
            "min_silence_duration_ms": 500
        }
    )

    transcript = " ".join(
        segment.text.strip()
        for segment in segments
    ).strip()

    return {
        "transcription": transcript,
        "language": info.language,
        "language_probability": info.language_probability
    }


# ------------------------------------------
# TEMPORARY AUDIO PROCESSING
# ------------------------------------------

async def transcribe_audio_data(audio_data, sensitivity):

    audio_path = None

    try:
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".webm"
        ) as temp_file:

            temp_file.write(audio_data)
            audio_path = temp_file.name

        result = await asyncio.to_thread(
            recognize_audio,
            audio_path,
            sensitivity
        )

        return result

    finally:
        if audio_path and os.path.exists(audio_path):
            os.remove(audio_path)


# ------------------------------------------
# HOME
# ------------------------------------------

@app.get("/")
def home():
    return {
        "message": "AGH Live Voice-to-Text API is running"
    }


# ------------------------------------------
# HEALTH CHECK
# ------------------------------------------

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "model": "base",
        "model_loaded": model is not None
    }


# ------------------------------------------
# FILE TRANSCRIPTION
# ------------------------------------------

@app.post("/transcribe")
async def transcribe_file(file: UploadFile = File(...)):

    if model is None:
        raise HTTPException(
            status_code=503,
            detail="Model is not ready"
        )

    audio_path = None

    try:
        audio_data = await file.read()

        if not audio_data:
            raise HTTPException(
                status_code=400,
                detail="Audio file is empty"
            )

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=os.path.splitext(file.filename or "")[1] or ".wav"
        ) as temp_file:

            temp_file.write(audio_data)
            audio_path = temp_file.name

        result = await asyncio.to_thread(
            recognize_audio,
            audio_path,
            0.5
        )

        return {
            "success": True,
            **result
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Transcription failed: {str(error)}"
        )

    finally:
        if audio_path and os.path.exists(audio_path):
            os.remove(audio_path)


# ------------------------------------------
# WEBSOCKET LIVE TRANSCRIPTION
# ------------------------------------------

@app.websocket("/ws")
async def websocket_transcription(websocket: WebSocket):

    await websocket.accept()

    audio_chunks = []
    chunk_count = 0
    sensitivity = 0.5
    processing = False

    await websocket.send_json({
        "type": "connected",
        "message": "Live transcription connection established"
    })

    try:

        while True:

            message = await websocket.receive()

            if message["type"] == "websocket.disconnect":
                break

            # Receive audio from browser
            if message.get("bytes"):

                audio_chunks.append(message["bytes"])
                chunk_count += 1

                print(f"Audio chunks received: {chunk_count}")

                # Process accumulated recording periodically
                if chunk_count % 6 == 0 and not processing:

                    processing = True

                    try:
                        audio_data = b"".join(audio_chunks)

                        result = await transcribe_audio_data(
                            audio_data,
                            sensitivity
                        )

                        await websocket.send_json({
                            "type": "draft",
                            **result
                        })

                    except Exception as error:

                        print("Draft transcription issue:", error)

                        await websocket.send_json({
                            "type": "draft_error",
                            "message": str(error)
                        })

                    finally:
                        processing = False

            # Receive settings or stop command
            elif message.get("text"):

                text_message = message["text"]

                if text_message == "STOP":

                    if not audio_chunks:

                        await websocket.send_json({
                            "type": "error",
                            "message": "No audio was received."
                        })

                        continue

                    print("Processing final transcription...")

                    try:

                        audio_data = b"".join(audio_chunks)

                        result = await transcribe_audio_data(
                            audio_data,
                            sensitivity
                        )

                        await websocket.send_json({
                            "type": "final",
                            **result
                        })

                    except Exception as error:

                        await websocket.send_json({
                            "type": "error",
                            "message": str(error)
                        })

                    finally:

                        audio_chunks.clear()
                        chunk_count = 0

                else:

                    try:
                        settings = json.loads(text_message)

                        if settings.get("type") == "settings":

                            sensitivity = float(
                                settings.get("sensitivity", 0.5)
                            )

                            sensitivity = max(
                                0.2,
                                min(0.8, sensitivity)
                            )

                            print(
                                "Sensitivity updated:",
                                sensitivity
                            )

                    except (ValueError, TypeError, json.JSONDecodeError):
                        print("Unrecognized WebSocket message.")

    except WebSocketDisconnect:

        print("WebSocket client disconnected")

    finally:

        print("WebSocket session ended")
