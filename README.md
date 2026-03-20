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
│   └── audio.py                # Audio transcription endpoint
├── schemas/
│   ├── admin_schemas.py        # Admin request/response models
│   ├── evaluation_schemas.py   # Evaluation request/response models
│   └── tool_schemas.py         # Shared Pydantic models for all tools
├── services/
│   ├── admin_service.py        # Admin business logic + DB persistence
│   ├── evaluation_service.py   # Evaluation business logic
│   └── audio_service.py        # Whisper transcription service
├── tools/
│   ├── grammar_tool.py                  # Generate grammar MCQs
│   ├── comprehension_tool.py            # Generate comprehension passages
│   ├── validate_question_quality_tool.py # Validate and improve questions
│   ├── grammar_evaluation_tool.py       # Evaluate grammar
│   ├── pronunciation_evaluation_tool.py # Evaluate pronunciation
│   ├── reading_evaluation_tool.py       # Evaluate reading + classify reader
│   ├── vocabulary_evaluation_tool.py    # Analyse vocabulary richness
│   └── structure_evaluation_tool.py     # Validate sentence structure
└── db/
|   ├── database.py             # SQLAlchemy engine + session
|   └── repository.py           # DB insert functions
main.py                         # FastAPI app entry point
```

---

## Setup

###  Install dependencies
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

###  Create the database
```bash
psql -U postgres -c "CREATE DATABASE question_bank_db;"
```

###  Initialise tables
```bash
uv run python init_db.py
```

###  Run the server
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

### Evaluation — `/api/v1/evaluation`

| Method | Endpoint | Description | Input Type |
|--------|----------|-------------|------------|
| POST | `/grammar` | Evaluate grammar quality | JSON |
| POST | `/pronunciation` | Evaluate pronunciation | Form-data + Audio |
| POST | `/reading` | Evaluate reading + classify reader | Form-data + Audio |
| POST | `/vocabulary` | Analyse vocabulary richness | JSON |
| POST | `/structure` | Validate sentence structure | JSON |

#### Grammar Evaluation
```json
POST /api/v1/evaluation/grammar
{
    "passage": "your passage text here"
}
```

#### Pronunciation Evaluation
```
POST /api/v1/evaluation/pronunciation
Form-data:
    passage    → original passage text
    audio_file → candidate's audio recording (.mp3, .wav)
```

#### Reading Evaluation
```
POST /api/v1/evaluation/reading
Form-data:
    passage    → original passage text
    audio_file → candidate's audio recording (.mp3, .wav)
    min_wpm    → 140 (default)
    max_wpm    → 170 (default)
```
Returns: `Good Reader` / `Average Reader` / `Bad Reader`

#### Vocabulary Analysis
```json
POST /api/v1/evaluation/vocabulary
{
    "passage": "your passage text here"
}
```

#### Structure Validation
```json
POST /api/v1/evaluation/structure
{
    "passage": "your passage text here"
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

Response:
{
    "transcript": "transcribed text",
    "language": "en",
    "duration": 45.0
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
        → evaluate_grammar        (Tool 1)
        → evaluate_pronunciation  (Tool 2) ← requires audio
        → evaluate_reading        (Tool 3) ← requires audio
        → analyze_vocabulary      (Tool 4)
        → validate_structure      (Tool 5)
    → Return response
```

---

## Recommended Test Flow

1. **Generate a passage:**
   ```
   POST /api/v1/admin/qb/generate
   { "type": "comprehension", "topic": "climate change", "difficulty": "intermediate", "count": "3" }
   ```

2. **Copy the `passage_text` from the response**

3. **Record yourself reading the passage aloud**

4. **Test reading evaluation:**
   ```
   POST /api/v1/evaluation/reading
   form-data: passage + audio_file
   ```

5. **Test pronunciation evaluation:**
   ```
   POST /api/v1/evaluation/pronunciation
   form-data: passage + audio_file
   ```

6. **Test grammar, vocabulary, structure:**
   ```
   POST /api/v1/evaluation/grammar     { "passage": "..." }
   POST /api/v1/evaluation/vocabulary  { "passage": "..." }
   POST /api/v1/evaluation/structure   { "passage": "..." }
   ```

---

## Assumptions

- Reading and pronunciation evaluation require audio input — the passage text must be the same passage the candidate read aloud
- Evaluation results are not persisted to DB — they are one-time assessments returned directly
- Admin-generated questions and passages are saved to PostgreSQL
- Whisper `base` model is used for transcription — can be changed to `small`, `medium`, or `large` for better accuracy