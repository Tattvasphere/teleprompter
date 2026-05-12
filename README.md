# Voice Teleprompter

Voice-controlled teleprompter that advances word-by-word when you speak. Built with FastAPI + MongoDB + browser Speech Recognition.

## Requirements

- Python 3.10+
- MongoDB running locally (Docker: `docker run -d -p 27017:27017 --name mongodb mongo:8`)

## Setup

```bash
# Create virtual environment
python -m venv venv

# Activate it
.\venv\Scripts\Activate    # PowerShell
# or: source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt
```

## Run

```bash
.\venv\Scripts\python.exe -m uvicorn main:app --host 0.0.0.0 --port 8000
```

Open http://localhost:8000 in Chrome or Edge.

## Usage

1. Click **+ New Script** and paste your script
2. Click **Save & Open Teleprompter**
3. Speak the words aloud — it advances automatically
4. Keyboard: `Space` = next, `Backspace` = back, `R` = restart

## Notes

- Speech recognition works in Chrome, Edge, and Safari (requires HTTPS on non-localhost)
- Scripts are stored in MongoDB database `teleprompter`, collection `scripts`
