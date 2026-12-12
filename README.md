# AGH Live Voice-to-Text

## Project Overview
AGH Live Voice-to-Text is a real-time speech recognition application that converts spoken English into written text. It uses Faster-Whisper for speech recognition and FastAPI with WebSockets for communication between the frontend and backend.

## Features
- Real-time audio streaming using WebSockets.
- Speech-to-text conversion using Faster-Whisper.
- Live draft transcription and final transcription.
- Microphone selection.
- Adjustable speech detection sensitivity.
- Live audio waveform visualization.
- Copy and clear transcription options.
- Responsive web interface.

## Technologies Used
**Backend**
- Python
- FastAPI
- Faster-Whisper
- WebSockets

**Frontend**
- HTML
- CSS
- JavaScript
- Web Audio API
- MediaRecorder API

## Project Structure
```text
AGH_Live_Voice_to_Text/
│
├── backend/
│   └── main.py
│
├── frontend/
│   └── index.html
│
├── docs/
│
├── venv/
│
└── README.md
```

## Installation and Setup

### 1. Clone the repository
```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd AGH_Live_Voice_to_Text
```

### 2. Create a virtual environment
```bash
python -m venv venv
```

### 3. Activate the environment (Windows)
```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies
```bash
pip install fastapi "uvicorn[standard]" faster-whisper numpy soundfile python-multipart
```

### 5. Run the application
```bash
uvicorn backend.main:app --reload
```

Open the application in your browser at:
`http://127.0.0.1:8000`

## Speech Recognition Model
The application uses the Faster-Whisper base model for English speech recognition.

## Performance Evaluation
Recognition performance can be evaluated using Word Error Rate (WER), Word Accuracy, and processing time against a verified set of spoken reference sentences. Actual measured results will be added after testing.

## Future Improvements
- Improve recognition of technical terminology.
- Evaluate performance across different accents and noise conditions.
- Optimize transcription speed.
- Improve continuous audio streaming and draft updates.

## Project Information
Developed as part of the AGH AI/ML Internship.