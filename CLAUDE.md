# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

CV ATS Analyzer is a Flask web application that analyzes CV/resume compatibility with job advertisements using Google Gemini AI. It evaluates CVs across 4 categories (Searchability, Hard Skills, Soft Skills, Recruiter Tips) and provides actionable recommendations based on ATS best practices.

## Development Commands

### Environment Setup
```bash
# Activate virtual environment (required for all commands)
source venv/bin/activate

# Install/update dependencies
pip install -r requirements.txt
```

### Running the Application
```bash
# Run Flask development server
python app.py
# Server starts at http://localhost:5000
```

### Testing
```bash
# Run all tests
python -m pytest tests/ -v

# Run specific test file
python -m pytest tests/test_prompt_builder.py -v
python -m pytest tests/test_response_parser.py -v

# Run single test
python -m pytest tests/test_prompt_builder.py::TestBuildAnalysisPrompt::test_valid_inputs -v

# Run Gemini API integration test
python test_gemini_integration.py
```

### Configuration
- API key configuration: Edit `config.py` (not version controlled)
- Use `config.example.py` as template
- Current model: `gemini-2.5-flash`

## Architecture Overview

### Multi-Phase AI Analysis Pipeline

The application follows a 3-step user flow with a sophisticated AI analysis backend:

**User Flow:**
1. Upload CV (PDF/DOCX) → text extraction → stored in session
2. Paste job advertisement → validation → stored in session
3. AI analysis → results display with scores and recommendations

**AI Analysis Pipeline (3 stages):**

1. **Prompt Construction** (`utils/prompt_builder.py`)
   - Combines CV text + job ad text into structured prompt
   - Includes detailed category-specific instructions (200+ chars each)
   - Defines expected JSON response schema
   - Validates inputs (minimum lengths: CV 100 chars, job ad 50 chars)
   - Key function: `build_analysis_prompt(cv_text, job_ad_text)`

2. **Gemini API Interaction** (`utils/ai_client.py`)
   - `GeminiClient` class handles all API communication
   - Retry logic: 3 attempts with exponential backoff (2s, 4s, 8s)
   - Connection testing at startup
   - Graceful degradation if API unavailable
   - Key method: `generate_response(prompt, temperature=0.7)`

3. **Response Parsing** (`utils/response_parser.py`)
   - Multi-strategy JSON extraction (handles markdown-wrapped responses)
   - Strategy 1: Pure JSON
   - Strategy 2: Markdown code blocks (```json ... ```)
   - Strategy 3: Generic code blocks
   - Strategy 4: Brace-delimited content
   - Validates all scores (0-100 range)
   - Fills missing fields with defaults
   - Recalculates overall_score if suspicious
   - Key function: `parse_analysis_response(response_text)`

**Data Flow:**
```
CV Upload → extract_text_from_file() → session['cv_text']
Job Ad Input → validation → session['job_ad']
                ↓
build_analysis_prompt() → structured prompt (8000+ chars)
                ↓
GeminiClient.generate_response() → raw AI response
                ↓
parse_analysis_response() → validated JSON
                ↓
Results display with 4 category scores + recommendations
```

### Session Management Architecture

**Session Storage:**
- Flask filesystem-based sessions (30-minute lifetime)
- HTTPOnly cookies for security
- Permanent sessions enabled

**Session Keys:**
- `cv_text`: Extracted CV text content
- `cv_filename`: Original filename
- `cv_extension`: File extension (pdf/docx)
- `job_ad`: Job advertisement text

**Session Flow Control:**
- `@require_cv_upload` decorator: Protects routes requiring uploaded CV
- `@require_job_ad` decorator: Protects routes requiring job ad input
- Enforces sequential flow: Upload → Job Input → Results
- `/clear-session` route: Resets workflow

### File Processing (`utils/text_extractor.py`)

Handles multiple file formats with fallback strategies:

**PDF Extraction (2 strategies):**
1. Primary: `pdfplumber` (better formatting preservation)
2. Fallback: `PyPDF2` (basic text extraction)

**DOCX Extraction:**
- Uses `python-docx` library
- Extracts from paragraphs AND tables

**Security:**
- Files immediately deleted after text extraction
- Cleanup routine for orphaned uploads (1+ hour old)
- Secure filenames with timestamps
- Max file size: 15MB

### Scoring System

**Overall Score Calculation:**
- Simple average of 4 category scores
- Function: `calculate_overall_score(categories)` in `utils/scorer.py`
- Formula: `(searchability + hard_skills + soft_skills + recruiter_tips) / 4`

**Category Definitions:**
- **Searchability**: ATS parsing compatibility (formatting, structure)
- **Hard Skills**: Technical skills matching (programming languages, tools)
- **Soft Skills**: Interpersonal skills matching (leadership, communication)
- **Recruiter Tips**: Professional presentation (action verbs, metrics, length)

### Logging System

**Configuration** (`utils/logger.py`):
- Dual output: File (`logs/app.log`) + Console
- File handler: DEBUG level with detailed format
- Console handler: INFO level with simpler format
- Format includes: timestamp, level, module, function, line number

**Usage:**
```python
from utils.logger import get_logger
logger = get_logger()
logger.info("message")
logger.error("error message")
```

## Critical Implementation Details

### Gemini Model Version
- **Current:** `gemini-2.5-flash` (not `gemini-1.5-flash`)
- Model name validated at startup with connection test
- Incorrect model names result in 404 errors

### JSON Response Handling
Gemini frequently wraps JSON in markdown code blocks. The response parser MUST handle this:
```
Response format: ```json\n{...}\n```
NOT raw JSON: {...}
```
All 4 extraction strategies are necessary for robustness.

### Test Data Management
When writing tests that modify data structures, use `copy.deepcopy()` NOT `.copy()` to avoid shallow copy mutations affecting subsequent tests.

### Prompt Engineering Constraints
- CV minimum: 100 characters
- Job ad minimum: 50 characters
- Prompt length target: <8000 characters
- Each category instruction: 200+ characters (for detail)
- Must include JSON schema in prompt for structured output

### Error Handling Strategy
- File upload: Immediate cleanup on error
- API failures: Retry 3x with exponential backoff
- Session validation: Decorators enforce workflow order
- Missing data: Fill with sensible defaults, never fail

## Project Structure

```
CV generator/
├── app.py                      # Flask app, routes, Gemini initialization
├── config.py                   # API keys, settings (not in git)
├── config.example.py           # Template for config.py
├── requirements.txt            # Python dependencies
├── pytest.ini                  # Test configuration
├── test_gemini_integration.py  # Live API integration test
├── utils/
│   ├── ai_client.py           # GeminiClient with retry logic
│   ├── prompt_builder.py      # Prompt construction + validation
│   ├── response_parser.py     # Multi-strategy JSON extraction
│   ├── text_extractor.py      # PDF/DOCX text extraction
│   ├── session_helper.py      # Session decorators + utilities
│   ├── scorer.py              # Score calculation
│   └── logger.py              # Logging configuration
├── tests/
│   ├── test_prompt_builder.py     # 26 tests for prompts
│   └── test_response_parser.py    # 38 tests for parsing
├── templates/                 # Jinja2 HTML templates
├── static/                    # CSS, JavaScript
├── uploads/                   # Temporary file storage
└── logs/                      # Application logs

Total: 64 automated tests
```

## Dependencies

**Core Framework:**
- Flask 3.0.0 (web framework)
- Werkzeug 3.0.0 (WSGI utilities)

**AI Integration:**
- google-generativeai 0.8.3 (Gemini API)

**File Processing:**
- PyPDF2 3.0.1 (PDF text extraction)
- pdfplumber 0.10.3 (PDF with formatting)
- python-docx 1.1.0 (DOCX extraction)

**Testing:**
- pytest 7.4.3

**Configuration:**
- python-dotenv 1.0.0

## Key Files Reference

**app.py:65-90** - Gemini client initialization with connection testing
**utils/prompt_builder.py:9-147** - Category instructions (critical for AI quality)
**utils/response_parser.py:13-76** - JSON extraction strategies
**utils/ai_client.py:60-99** - Retry logic with exponential backoff
**utils/session_helper.py** - Workflow enforcement decorators

## Testing Philosophy

**Test Coverage:**
- Prompt building: Input validation, schema structure, category presence
- Response parsing: All 4 extraction strategies, validation edge cases
- Integration: End-to-end with real Gemini API responses

**Run tests before:**
- Modifying prompt instructions (affects AI output quality)
- Changing response parsing logic (fragile JSON extraction)
- Updating Gemini model version (may change response format)
