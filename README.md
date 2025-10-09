# Voice-to-Voice Translation API

High-performance backend for real-time voice translation using OpenAI APIs.

**Pipeline:** Audio → Whisper (transcribe) → GPT-4 (translate) → TTS (speak) → Translated Audio

## Setup

```bash
# Install uv
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# Install dependencies
uv sync

# Create .env file with your API key
OPENAI_API_KEY=sk-your-key-here
HOST=0.0.0.0
PORT=8000
```

## Run

```bash
uv run uvicorn app.main:app --reload
```

Server runs at `http://localhost:8000`

## API

### POST `/api/translate-voice`

**Parameters:**
- `audio` (file): Audio file (mp3, wav, m4a, etc.) - Max 25MB
- `target_language` (string): Target language name (e.g., "Spanish", "Japanese")
- `source_language` (string, optional): Source language code in ISO-639-1 format (e.g., "en", "es", "fr"). Leave empty for auto-detection
- `voice` (string, optional): alloy, echo, fable, onyx, nova, shimmer (default: alloy)

**Returns:** Translated audio file (MP3)

### Example

```bash
curl -X POST "http://localhost:8000/api/translate-voice" \
  -F "audio=@input.mp3" \
  -F "target_language=Spanish" \
  -F "voice=nova" \
  -o output.mp3
```

### JavaScript

```javascript
const formData = new FormData();
formData.append('audio', audioFile);
formData.append('target_language', 'French');

const response = await fetch('http://localhost:8000/api/translate-voice', {
    method: 'POST',
    body: formData
});

const audioBlob = await response.blob();
const audioUrl = URL.createObjectURL(audioBlob);
new Audio(audioUrl).play();
```

## Test

Interactive API docs: `http://localhost:8000/docs`

## Configuration

Edit `app/config.py` for:
- Model selection (Whisper, GPT-4, TTS)
- Quality vs speed tradeoffs
- Timeout and size limits

## Supported Languages

English, Spanish, French, German, Italian, Portuguese, Chinese, Japanese, Korean, Arabic, Russian, Hindi, and 40+ more.

## Project Structure

```
voice/
├── app/
│   ├── main.py              # FastAPI app & endpoints
│   ├── config.py            # Settings
│   ├── models.py            # Request/response models
│   └── services/
│       └── voice_service.py # Translation logic
├── pyproject.toml           # Dependencies
├── .python-version          # Python version
├── .gitignore
└── README.md
```