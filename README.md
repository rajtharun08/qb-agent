# AI Agent Evaluation System

A FastAPI-based system with two AI agents for educational content generation and English language evaluation.

---

## Project Structure

```
app/
├── agents/
│   ├── admin_agent.py          # Generates grammar questions and passages
│   ├── evaluation_agent.py     # Orchestrates 5 evaluation tools
│   └── prompts.py              # All LLM prompt templates
├── models/
│   ├── qb_grammar.py           # GrammarQuestion DB model
│   └── qb_comprehension.py     # ComprehensionPassage + Question DB models
├── routes/
│   ├── admin.py                # Admin endpoints
│   ├── evaluation.py           # Evaluation endpoints
│   ├── audio.py                # Audio transcription endpoint
│   └── passage.py              # Passage TTS audio endpoint
├── schemas/
│   ├── admin_schemas.py        # Admin request/response models
│   ├── evaluation_schemas.py   # Evaluation request/response models
│   └── tool_schemas.py         # Shared Pydantic models for all tools
├── services/
│   ├── admin_service.py        # Admin business logic + DB persistence
│   ├── evaluation_service.py   # Evaluation business logic
│   ├── audio_service.py        # Whisper transcription service
│   └── tts_service.py          # OpenAI TTS audio generation service
├── tools/
│   ├── grammar_tool.py                   # Generate grammar MCQs
│   ├── comprehension_tool.py             # Generate comprehension passages
│   ├── validate_question_quality_tool.py # Validate and improve questions
│   ├── grammar_evaluation_tool.py        # Evaluate grammar
│   ├── pronunciation_evaluation_tool.py  # Evaluate pronunciation
│   ├── reading_evaluation_tool.py        # Evaluate reading + classify reader
│   ├── vocabulary_evaluation_tool.py     # Analyse vocabulary richness
│   └── structure_evaluation_tool.py      # Validate sentence structure
└── db/
    ├── database.py             # SQLAlchemy engine + session
    └── repository.py           # DB insert functions
main.py                         # FastAPI app entry point
```

---

## Setup

### Install dependencies
```bash
uv sync
```

### Configure environment variables
Create a `.env` file in the root directory:
```
OPENAI_API_KEY=your_openai_api_key_here
DATABASE_URL=postgresql://postgres:password@localhost:5432/question_bank_db
MAX_TOKENS_FROM_TOOLS=1500

# Optional - LangSmith tracing
LANGSMITH_TRACING=true
LANGSMITH_ENDPOINT=https://api.smith.langchain.com
LANGSMITH_API_KEY=your_langsmith_api_key_here
LANGSMITH_PROJECT=your_project_name
```

### Create the database
```bash
psql -U postgres -c "CREATE DATABASE question_bank_db;"
```

### Initialise tables
```bash
uv run python init_db.py
```

### Run the server
```bash
uv run uvicorn app.main:app --reload
```

---

## API Endpoints

### Admin — `/api/v1/admin/qb`

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| POST | `/generate` | Generate grammar questions or comprehension passages |
| GET | `/questions` | Fetch all grammar questions |
| GET | `/questions/{id}` | Fetch a grammar question by ID |
| GET | `/passages` | Fetch all comprehension passages |
| GET | `/passages/{id}` | Fetch a comprehension passage by ID |

#### Generate Grammar Questions
```json
POST /api/v1/admin/qb/generate
{
    "type": "grammar",
    "topic": "tenses",
    "difficulty": "intermediate",
    "count": "5"
}
```

#### Generate Comprehension Passage
```json
POST /api/v1/admin/qb/generate
{
    "type": "comprehension",
    "topic": "climate change",
    "difficulty": "intermediate",
    "count": "3"
}
```

---

### Passage — `/api/v1/passage`

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/play` | Convert a saved passage to audio using TTS |

```json
POST /api/v1/passage/play
{
    "passage_id": 1
}
```

Response:
```json
{
    "message": "Passage audio generated successfully",
    "passage_id": 1,
    "passage_text": "...",
    "audio_url": "audios/output/passage_1.mp3"
}
```

---

### Audio — `/api/v1/audio`

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/transcribe` | Transcribe an audio file using Whisper |

```
POST /api/v1/audio/transcribe
Form-data:
    file → audio file (.mp3, .wav etc.)
```

Response:
```json
{
    "transcript": "transcribed text",
    "language": "en",
    "duration": 45.0
}
```

---

### Evaluation — `/api/v1/evaluation`

| Method | Endpoint | Description | Needs Transcript? |
|--------|----------|-------------|-------------------|
| POST | `/grammar` | Evaluate grammar accuracy | ✅ Yes |
| POST | `/pronunciation` | Evaluate pronunciation | ✅ Yes |
| POST | `/reading` | Evaluate reading + classify reader | ✅ Yes |
| POST | `/vocabulary` | Analyse vocabulary richness | ❌ No |
| POST | `/structure` | Validate sentence structure | ❌ No |

#### Grammar Evaluation
```json
POST /api/v1/evaluation/grammar
{
    "passage": "original passage text",
    "transcribed_text": "transcript from /audio/transcribe"
}
```

#### Pronunciation Evaluation
```json
POST /api/v1/evaluation/pronunciation
{
    "passage": "original passage text",
    "transcribed_text": "transcript from /audio/transcribe"
}
```

#### Reading Evaluation
```json
POST /api/v1/evaluation/reading
{
    "passage": "original passage text",
    "transcribed_text": "transcript from /audio/transcribe",
    "audio_duration_seconds": 45.0,
    "min_wpm": 140,
    "max_wpm": 170
}
```
Returns: `Good Reader` / `Average Reader` / `Bad Reader`

#### Vocabulary Analysis
```json
POST /api/v1/evaluation/vocabulary
{
    "passage": "original passage text"
}
```

#### Structure Validation
```json
POST /api/v1/evaluation/structure
{
    "passage": "original passage text"
}
```

---

## Agent Architecture

### Admin Agent
```
POST /generate
    → AdminService.execute_agent()
    → run_admin_agent()
        → grammar_tool (generate MCQs)
        → comprehension_tool (generate passage)
        → validate_question_quality_tool (improve quality)
    → Save to DB
    → Return response
```

### Evaluation Agent
```
POST /evaluation/<type>
    → EvaluationService.execute_evaluation()
    → run_evaluation_agent()
        → evaluate_grammar        (Tool 1) ← passage + transcript
        → evaluate_pronunciation  (Tool 2) ← passage + transcript
        → evaluate_reading        (Tool 3) ← passage + transcript + duration
        → analyze_vocabulary      (Tool 4) ← passage only
        → validate_structure      (Tool 5) ← passage only
    → Return response
```

---

## Complete Test Flow

**Step 1 — Generate a passage:**
```json
POST /api/v1/admin/qb/generate
{
    "type": "comprehension",
    "topic": "climate change",
    "difficulty": "intermediate",
    "count": "3"
}
```
Note down the `passage_id` from DB.

**Step 2 — Convert passage to audio:**
```json
POST /api/v1/passage/play
{ "passage_id": 1 }
```
Listen to the generated audio.

**Step 3 — Record yourself reading the passage aloud**

**Step 4 — Transcribe your recording:**
```
POST /api/v1/audio/transcribe
form-data: file → your recorded audio
```
Note down `transcript` and `duration` from response.

**Step 5 — Run evaluations:**
```json
POST /api/v1/evaluation/grammar
{ "passage": "...", "transcribed_text": "..." }

POST /api/v1/evaluation/pronunciation
{ "passage": "...", "transcribed_text": "..." }

POST /api/v1/evaluation/reading
{ "passage": "...", "transcribed_text": "...", "audio_duration_seconds": 45.0 }

POST /api/v1/evaluation/vocabulary
{ "passage": "..." }

POST /api/v1/evaluation/structure
{ "passage": "..." }
```

---

## Assumptions

- Grammar, pronunciation and reading evaluation require transcribed text from `/audio/transcribe`
- Vocabulary and structure evaluate the passage text directly — no audio needed
- Evaluation results are not persisted to DB — they are one-time assessments
- Admin-generated questions and passages are saved to PostgreSQL
- Whisper `base` model is used for transcription — can be changed to `small`, `medium`, or `large` for better accuracy
- TTS uses OpenAI `gpt-4o-mini-tts` model with `coral` voice