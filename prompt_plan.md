# CV ATS Analyzer - Implementation Blueprint & Prompts

## Overview

This document provides a complete implementation plan broken down into small, testable, incremental steps. Each step builds on the previous ones with no orphaned code. The approach prioritizes test-driven development, best practices, and gradual complexity increases.

## Implementation Strategy

The project is organized into **6 phases**, each containing **3-5 small prompts** that can be implemented and tested independently. Each phase delivers a working feature that can be tested end-to-end.

### Phase Overview:
1. **Foundation** - Basic Flask app with routing and structure
2. **File Processing** - Upload and text extraction functionality
3. **User Flow** - Multi-step interface with session management
4. **AI Integration** - Gemini API setup and basic analysis
5. **Full Analysis** - Complete scoring across all 4 categories
6. **Polish & Production** - Error handling, UX improvements, deployment readiness

---

## Phase 1: Foundation (Steps 1-3)

### Context for Phase 1
We're building the absolute minimum Flask application to ensure our development environment works. Each step adds one small piece of functionality that can be tested immediately.

---

### Prompt 1.1: Project Initialization

```
Create a new Flask project for a CV ATS analyzer with the following requirements:

PROJECT SETUP:
1. Create project structure:
   - app.py (main Flask application)
   - requirements.txt
   - config.example.py
   - .gitignore
   - README.md (basic setup instructions)

2. In requirements.txt, include:
   - Flask==3.0.0
   - Werkzeug==3.0.0

3. In app.py, create a minimal Flask application:
   - Import Flask
   - Create Flask app instance
   - Add one route for "/" that returns "CV ATS Analyzer - Coming Soon"
   - Add main block to run app in debug mode
   - Use port 5000

4. In config.example.py, create:
   - MAX_FILE_SIZE = 15 * 1024 * 1024  # 15MB
   - ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx'}
   - UPLOAD_FOLDER = 'uploads'
   - Add comment: "Copy to config.py and add your GEMINI_API_KEY"

5. In .gitignore, exclude:
   - config.py
   - venv/
   - __pycache__/
   - *.pyc
   - uploads/*
   - .DS_Store

6. In README.md, include:
   - Project title and description
   - Setup instructions (venv creation, pip install, run command)
   - Note about copying config.example.py

TESTING:
After implementation, verify:
- Can create venv and install dependencies
- Flask app runs without errors
- Visiting http://localhost:5000 shows the coming soon message
- All files are created in correct locations

DELIVERABLE:
A working Flask application that starts successfully and displays a basic message.
```

---

### Prompt 1.2: Static Files and Base Template

```
Building on the existing Flask app, add static file support and a base HTML template.

REQUIREMENTS:
1. Create directory structure:
   - static/css/
   - static/js/
   - templates/

2. Create static/css/style.css with minimal, clean styling:
   - CSS reset/normalize
   - Body: sans-serif font, centered content, max-width 800px, padding
   - Color scheme: professional blues/grays
   - Button styles: primary button (blue), secondary button (gray)
   - Form input styles: consistent padding, borders, focus states
   - Card/container styles for content sections
   - Responsive design (mobile-friendly)

3. Create templates/base.html:
   - HTML5 doctype
   - Head: title block, meta viewport, link to style.css
   - Body:
     - Header with app title "CV ATS Analyzer"
     - Main content block (use {% block content %}{% endblock %})
     - Footer with copyright
   - Clean, minimal design

4. Create templates/home.html:
   - Extends base.html
   - Welcome message
   - Brief description: "Analyze your CV against job advertisements and get ATS compatibility scores"
   - "Get Started" button (styled, links to /upload)

5. Update app.py:
   - Configure static folder
   - Configure templates folder
   - Update "/" route to render home.html instead of plain text
   - Add /upload route that returns "Upload page coming soon"

TESTING:
- Visit http://localhost:5000 - see styled home page
- CSS loads correctly
- "Get Started" button is styled and clickable
- /upload route works (even if showing placeholder)
- Page is responsive on mobile

DELIVERABLE:
A styled home page with working navigation structure and base template ready for extension.
```

---

### Prompt 1.3: Upload Page Structure

```
Create the upload page (Step 1) with form validation, building on the existing templates and styles.

REQUIREMENTS:
1. Create templates/upload.html:
   - Extends base.html
   - Shows step indicator: "Step 1 of 3: Upload Your CV"
   - Form with enctype="multipart/form-data", method="POST", action="/upload"
   - File input: accept=".pdf,.doc,.docx", name="cv_file", required
   - Display selected filename below input (initially hidden)
   - Submit button: "Next Step" (disabled until file selected)
   - Back link to home page
   - Help text: "Accepted formats: PDF, DOC, DOCX. Maximum size: 15MB"

2. Create static/js/main.js:
   - File input change handler:
     - Show selected filename
     - Validate file extension (pdf, doc, docx)
     - Validate file size (15MB max)
     - Enable/disable submit button based on validation
     - Show error message if validation fails
   - Use vanilla JavaScript (no jQuery)
   - Clear, readable code with comments

3. Update static/css/style.css:
   - Step indicator styles (numbered steps, current step highlighted)
   - File input custom styling
   - Error message styles (red text, icon optional)
   - Success message styles (green text)
   - Form layout and spacing
   - Disabled button styles

4. Update app.py:
   - Modify /upload GET route to render upload.html
   - Add /upload POST route (placeholder for now):
     - Return "File received: {filename}" (we'll process it later)
   - Keep routes simple, no file processing yet

5. Update templates/base.html:
   - Add script tag to load main.js before closing body tag
   - Add meta charset UTF-8

TESTING:
- Visit /upload - see upload form
- Select valid file - filename shows, button enables
- Select invalid file type - error message shows
- Try selecting file >15MB - error message (may need test file)
- Submit form - POST route receives request
- JavaScript validation works without page refresh
- Back link returns to home

DELIVERABLE:
A fully functional upload page with client-side validation and proper styling, ready to receive files.
```

---

## Phase 2: File Processing (Steps 4-6)

### Context for Phase 2
Now we implement actual file handling and text extraction. We'll process uploaded files, extract text from PDFs and Word documents, and store data for the next steps.

---

### Prompt 2.1: File Upload Backend

```
Implement secure file upload handling in the Flask backend, building on the existing upload form.

REQUIREMENTS:
1. Update requirements.txt:
   - Add: python-dotenv==1.0.0 (for environment variables)

2. Create config.py (manually, not in code):
   - Copy from config.example.py
   - Add: SECRET_KEY = 'dev-secret-key-change-in-production'
   - Add: GEMINI_API_KEY = '' (empty for now)

3. Update app.py:
   - Import: os, secure_filename from werkzeug.utils
   - Load config from config.py
   - Configure app.config from config variables
   - Configure session with secret key

4. Create uploads/ directory with .gitkeep file

5. Update /upload POST route:
   - Check if 'cv_file' in request.files
   - Get file object
   - Validate file exists and has filename
   - Validate file extension using ALLOWED_EXTENSIONS
   - Validate file size doesn't exceed MAX_FILE_SIZE
   - Generate secure filename with timestamp: f"{int(time.time())}_{secure_filename(file.filename)}"
   - Create uploads directory if it doesn't exist
   - Save file to uploads folder
   - Return success message with filename

6. Add helper function: allowed_file(filename)
   - Check if file extension is in ALLOWED_EXTENSIONS
   - Return True/False

7. Error responses:
   - No file: return "No file uploaded", 400
   - No filename: return "Invalid file", 400
   - Invalid extension: return "Invalid file type. Please upload PDF or Word document", 400
   - File too large: return "File too large. Maximum size is 15MB", 400

TESTING:
- Upload valid PDF - file saved to uploads/
- Upload valid DOCX - file saved to uploads/
- Upload .txt file - error message about invalid type
- Upload >15MB file - error message about size
- No file selected - error message
- Check uploads/ folder - files have secure, unique names
- Try malicious filename (../../etc/passwd.pdf) - secured by secure_filename

DELIVERABLE:
Working file upload with security validation, files saved to disk with secure names.
```

---

### Prompt 2.2: PDF Text Extraction

```
Add PDF text extraction functionality to process uploaded CV files.

REQUIREMENTS:
1. Update requirements.txt:
   - Add: PyPDF2==3.0.1
   - Add: pdfplumber==0.10.3

2. Create utils/ directory and utils/__init__.py (empty file)

3. Create utils/text_extractor.py:
   - Import PyPDF2 and pdfplumber
   - Function: extract_text_from_pdf(file_path)
     - Try pdfplumber first (better extraction):
       - Open PDF with pdfplumber
       - Extract text from all pages
       - Join pages with newlines
       - Return extracted text
     - If pdfplumber fails, fallback to PyPDF2:
       - Open PDF with PyPDF2.PdfReader
       - Extract text from all pages
       - Join pages with newlines
       - Return extracted text
     - Handle exceptions gracefully
     - Return empty string if both fail
   - Add detailed error logging
   - Add docstring explaining function

4. Update app.py:
   - Import extract_text_from_pdf from utils.text_extractor
   - After saving file in /upload POST route:
     - Get full file path
     - If file is PDF (check extension):
       - Extract text using extract_text_from_pdf
       - Store extracted text in session: session['cv_text'] = extracted_text
       - Store filename in session: session['cv_filename'] = filename
       - Return JSON response: {"status": "success", "text_preview": text[:200], "filename": filename}
     - If not PDF (will handle Word next):
       - Return JSON response: {"status": "success", "message": "Word processing coming soon"}

5. Add error handling:
   - Empty PDF: return error message
   - Corrupted PDF: return error message
   - Extraction failure: return specific error

TESTING:
- Upload simple PDF with text - text extracted successfully
- Upload PDF with multiple pages - all pages extracted
- Upload scanned/image PDF - returns empty or partial text (expected)
- Upload corrupted PDF - error message returned
- Check session contains cv_text and cv_filename
- Verify text preview in response

DELIVERABLE:
Working PDF text extraction with both pdfplumber and PyPDF2 fallback, text stored in session.
```

---

### Prompt 2.3: Word Document Text Extraction

```
Add Microsoft Word document text extraction to complete file processing.

REQUIREMENTS:
1. Update requirements.txt:
   - Add: python-docx==1.1.0

2. Update utils/text_extractor.py:
   - Import docx (from python-docx)

   - Add function: extract_text_from_docx(file_path)
     - Try to open document with docx.Document(file_path)
     - Extract text from all paragraphs
     - Join paragraphs with newlines
     - Extract text from tables (iterate through tables, rows, cells)
     - Combine paragraph and table text
     - Return extracted text
     - Handle exceptions (corrupted files, wrong format)
     - Return empty string on failure
     - Add docstring

   - Add function: extract_text_from_file(file_path)
     - Get file extension from file_path
     - Route to appropriate extraction function:
       - .pdf -> extract_text_from_pdf
       - .docx -> extract_text_from_docx
       - .doc -> extract_text_from_docx (try, may fail for old .doc)
     - Return extracted text or error message
     - This is the main public function to use

3. Update app.py:
   - Import extract_text_from_file (replace previous import)
   - Update /upload POST route:
     - After saving file, call extract_text_from_file (works for all types)
     - Store extracted text in session
     - Store original filename in session
     - Store file extension in session for later use
     - Check if text is empty:
       - If empty: return error "Unable to extract text from file"
       - If not empty: return success with preview
     - Delete uploaded file after extraction (we have text in session)
     - Handle all errors with specific messages

4. Add cleanup function in app.py:
   - Function: cleanup_old_uploads()
     - Remove files from uploads/ older than 1 hour
     - Call this at start of /upload route
     - Prevents disk space issues from abandoned uploads

TESTING:
- Upload .docx file - text extracted, shows in preview
- Upload .doc file - text extracted (may need old format test)
- Upload Word doc with tables - table text extracted
- Upload corrupted Word doc - error message
- Upload PDF - still works (regression test)
- Check uploaded file is deleted after extraction
- Verify session contains all necessary data
- Check cleanup removes old files

DELIVERABLE:
Complete file processing system supporting PDF and Word documents, with automatic cleanup and session storage.
```

---

## Phase 3: User Flow (Steps 7-9)

### Context for Phase 3
We now build the multi-step user interface. Users will flow from upload → job ad input → results. We'll use Flask sessions to maintain state between steps.

---

### Prompt 3.1: Job Ad Input Page (Step 2)

```
Create the job advertisement input page (Step 2) that accepts the user after file upload.

REQUIREMENTS:
1. Create templates/job_input.html:
   - Extends base.html
   - Step indicator: "Step 2 of 3: Paste Job Advertisement"
   - Show uploaded CV filename from session (e.g., "Analyzing: resume.pdf")
   - Form with POST to /analyze:
     - Large textarea: name="job_ad", rows=20, required
     - Placeholder: "Paste the complete job advertisement here..."
     - Character counter below textarea (updates live, informational only)
     - Submit button: "Analyze CV" (disabled if textarea empty)
     - Secondary button: "Upload Different CV" (links to /upload, clears session)
   - Back button to /upload
   - Help text: "Paste the full job description including requirements and qualifications"

2. Update static/css/style.css:
   - Textarea styling: full width, good padding, readable font
   - Character counter style: small, gray text, right-aligned
   - File badge style: small pill showing uploaded filename
   - Button group layout (primary + secondary)
   - Responsive textarea (smaller on mobile)

3. Update static/js/main.js:
   - Add textarea character counter:
     - Update count on input
     - Format: "X characters"
   - Enable/disable submit button:
     - Disabled if textarea empty or only whitespace
     - Enabled if has content
   - Add confirmation on "Upload Different CV":
     - Alert: "This will clear your uploaded CV. Continue?"
     - Only navigate if user confirms

4. Update app.py:
   - Add /job-input GET route:
     - Check if session has 'cv_text' (user uploaded file)
     - If no cv_text: redirect to /upload with message "Please upload your CV first"
     - If has cv_text: render job_input.html
     - Pass cv_filename from session to template

   - Add /clear-session route:
     - Clear all session data
     - Redirect to /upload
     - Used by "Upload Different CV" button

5. Update templates/upload.html:
   - On successful upload, redirect to /job-input (not just show message)
   - Update form to handle this redirect

6. Update /upload POST in app.py:
   - On success, redirect to /job-input instead of returning JSON
   - Flash success message: "CV uploaded successfully"
   - Ensure session is saved before redirect

TESTING:
- Upload CV - redirected to /job-input
- See uploaded filename displayed
- Paste job ad - character counter updates
- Empty textarea - submit button disabled
- Fill textarea - submit button enabled
- Click "Upload Different CV" - confirmation shown, session cleared
- Try to access /job-input without upload - redirected back
- Verify session persistence between pages

DELIVERABLE:
Working Step 2 page with job ad input, validation, and proper flow from Step 1.
```

---

### Prompt 3.2: Session Management and Flow Control

```
Strengthen session management and create a robust flow control system.

REQUIREMENTS:
1. Update app.py configuration:
   - Set session to permanent
   - Set permanent session lifetime to 30 minutes
   - Configure session cookie settings (httponly, secure in production)

2. Create utils/session_helper.py:
   - Function: require_cv_upload(route_function)
     - Decorator that checks if cv_text in session
     - If not: redirect to /upload with error message
     - If yes: proceed with route
     - Use functools.wraps to preserve function metadata

   - Function: require_job_ad(route_function)
     - Decorator that checks if both cv_text and job_ad in session
     - If not: redirect to appropriate step with error
     - If yes: proceed with route

   - Function: clear_session_data()
     - Clear all CV analysis related session keys
     - Keep other session data if any
     - Return confirmation

   - Function: get_session_data()
     - Return dict with all current session analysis data
     - Safe access with defaults

3. Update app.py routes:
   - Apply @require_cv_upload to /job-input route
   - Add /analyze POST route:
     - Get job_ad from form
     - Validate job_ad is not empty and has minimum length (50 chars)
     - Store in session: session['job_ad'] = job_ad
     - Redirect to /results (will build next)
     - Flash success message
   - Update /clear-session to use session_helper

4. Add flash message display to templates/base.html:
   - Add container for flash messages below header
   - Style flash messages (success = green, error = red, info = blue)
   - Auto-dismiss after 5 seconds (JavaScript)
   - Support multiple messages

5. Update static/js/main.js:
   - Add flash message auto-dismiss:
     - After 5 seconds, fade out and remove
     - Add close button for manual dismiss

6. Create templates/error.html:
   - Extends base.html
   - Display error message
   - Button to return to home or appropriate step
   - Use for general error handling

7. Add error handlers in app.py:
   - 404 handler: render error.html with "Page not found"
   - 500 handler: render error.html with "Server error"
   - 413 handler: render error.html with "File too large"

TESTING:
- Upload CV, navigate to /job-input - works
- Try to access /job-input without upload - redirected
- Submit job ad - stored in session
- Session expires after 30 minutes - user redirected
- Flash messages appear and auto-dismiss
- Test 404 by visiting invalid URL
- Test file size limit to trigger 413
- Clear session - all data removed

DELIVERABLE:
Robust session management with decorators, proper flow control, flash messages, and error handling.
```

---

### Prompt 3.3: Results Page Skeleton

```
Create the results page structure (Step 3) that will display analysis results.

REQUIREMENTS:
1. Create templates/results.html:
   - Extends base.html
   - Step indicator: "Step 3 of 3: Analysis Results"
   - Overall score section (prominent, large):
     - Circle/gauge showing percentage (we'll use CSS for now)
     - Number display: "X%"
     - Label: "Overall ATS Compatibility"
     - Color-coded: red (<50%), yellow (50-74%), green (75%+)

   - Four category cards:
     - Each card shows:
       - Category name (e.g., "Searchability")
       - Score percentage with progress bar
       - Tooltip icon (?) that shows category description
       - Expandable section for details (collapsed by default)
     - Categories: Searchability, Hard Skills, Soft Skills, Recruiter Tips

   - Action buttons at bottom:
     - "Analyze Another CV" (clears session, returns to home)
     - "Upload Different CV" (keeps job ad, returns to upload)

   - Initially display mock data (hardcoded scores)

2. Update static/css/style.css:
   - Overall score circle: large circular display, color-coded
   - Category cards: grid layout (2x2 on desktop, stack on mobile)
   - Progress bars: colorful, animated fill
   - Expandable sections: smooth accordion animation
   - Score colors:
     - 0-49%: #dc3545 (red)
     - 50-74%: #ffc107 (yellow/orange)
     - 75-100%: #28a745 (green)
   - Card shadows and hover effects
   - Responsive grid

3. Update static/js/main.js:
   - Accordion toggle for category details:
     - Click category card to expand/collapse
     - Smooth height animation
     - Toggle icon (▼ ▶)

   - Tooltip implementation:
     - Click (?) icon to show tooltip
     - Click outside to dismiss
     - Show category descriptions:
       - Searchability: "How well ATS systems can parse your resume"
       - Hard Skills: "Technical skills matching job requirements"
       - Soft Skills: "Interpersonal skills matching job requirements"
       - Recruiter Tips: "Professional presentation best practices"

   - Animate progress bars on page load:
     - Start at 0%, animate to actual percentage
     - Stagger animation (one after another)

4. Update app.py:
   - Add /results GET route:
     - Apply @require_job_ad decorator
     - For now, pass mock data to template:
       - overall_score = 72
       - categories = {
           "searchability": {"score": 80, "details": []},
           "hard_skills": {"score": 70, "details": []},
           "soft_skills": {"score": 75, "details": []},
           "recruiter_tips": {"score": 65, "details": []}
         }
     - Render results.html with this data

   - Update /analyze POST:
     - After storing job_ad, redirect to /results

5. Create utility function for score calculation:
   - In utils/scorer.py:
     - Function: calculate_overall_score(categories_dict)
     - Takes dict with category scores
     - Returns average (sum of 4 scores / 4)
     - Round to nearest integer

TESTING:
- Complete flow: upload CV → paste job ad → see results
- Results page shows mock scores
- Category cards display correctly
- Click card to expand/collapse details
- Hover tooltips work
- Progress bars animate on load
- Overall score displays with correct color
- Responsive on mobile (cards stack)
- "Analyze Another" clears session
- "Upload Different CV" keeps job ad

DELIVERABLE:
Fully functional results page UI with mock data, ready to receive real analysis results.
```

---

## Phase 4: AI Integration (Steps 10-11)

### Context for Phase 4
We integrate the Gemini API and build the analysis engine. We'll start with basic API connection, then build the prompt and response parsing.

---

### Prompt 4.1: Gemini API Setup and Basic Connection

```
Set up Google Gemini API integration with basic connection testing.

REQUIREMENTS:
1. Update requirements.txt:
   - Add: google-generativeai==0.3.2

2. Update config.example.py and config.py:
   - Add: GEMINI_API_KEY = "your-api-key-here"
   - Add: GEMINI_MODEL = "gemini-1.5-flash"
   - Add comment about getting API key from Google AI Studio

3. Create utils/ai_client.py:
   - Import google.generativeai as genai
   - Function: initialize_gemini(api_key)
     - Configure genai with API key
     - Return True if successful
     - Handle authentication errors
     - Add logging

   - Function: test_connection(api_key, model_name)
     - Initialize Gemini
     - Create model instance
     - Send simple test prompt: "Reply with 'OK'"
     - Return True if response received
     - Return False and log error if fails
     - Catch API errors, network errors, quota errors

   - Class: GeminiClient
     - __init__(api_key, model_name):
       - Store credentials
       - Initialize client
       - Set up model

     - Method: generate_response(prompt, temperature=0.7)
       - Send prompt to model
       - Get response text
       - Handle errors (quota, timeout, invalid request)
       - Return response text or None
       - Add retry logic (max 3 attempts)
       - Log all API calls

     - Method: is_available()
       - Check if API is initialized and working
       - Return True/False

4. Create utils/logger.py:
   - Set up Python logging
   - Configure file logger (logs/app.log)
   - Configure console logger
   - Different log levels (DEBUG, INFO, WARNING, ERROR)
   - Create logs/ directory with .gitkeep
   - Add logs/*.log to .gitignore

5. Update app.py:
   - Import GeminiClient and logger
   - Initialize GeminiClient at app startup:
     - Load API key from config
     - Create client instance
     - Test connection
     - Log result
     - If connection fails, log warning but don't crash

   - Add /api/test route (for debugging):
     - Check if Gemini client is available
     - Send test prompt
     - Return JSON with status and response
     - Protected route (only in debug mode)

6. Add error handling:
   - Missing API key: log error, set client to None
   - Invalid API key: log error, helpful message
   - Network errors: log with context
   - Quota exceeded: specific error message

TESTING:
- Add valid API key to config.py
- Start app - see connection test in logs
- Visit /api/test - get successful response
- Try invalid API key - see error logged
- Remove API key - app starts but logs warning
- Check logs/app.log exists and contains entries
- Test network error handling (disconnect internet briefly)

DELIVERABLE:
Working Gemini API integration with error handling, logging, and connection testing.
```

---

### Prompt 4.2: Analysis Prompt Engineering

```
Create the AI prompt template and analysis request structure.

REQUIREMENTS:
1. Create utils/prompt_builder.py:

   - Define CATEGORY_INSTRUCTIONS constant (detailed dict):
     - Keys: "searchability", "hard_skills", "soft_skills", "recruiter_tips"
     - Each value is a detailed instruction set including:
       - What to analyze
       - Specific criteria to check
       - How to calculate score
       - What to include in output

     Example for searchability:
     ```
     Evaluate ATS parsing compatibility based on:
     - Standard section headings (Work Experience, Education, Skills, etc.)
     - Single column layout
     - Standard fonts
     - No tables, text boxes, or multi-column layouts
     - Standard bullet points (no special characters)
     - Date format (MM/YYYY)
     - Contact information in body
     - File format compatibility

     Score 0-100% based on number of best practices followed.
     List specific issues found and provide actionable recommendations.
     ```

   - Function: build_analysis_prompt(cv_text, job_ad_text)
     - Take CV and job ad as strings
     - Build structured prompt with sections:
       1. System instruction (role: expert ATS analyzer)
       2. CV content (with clear markers)
       3. Job ad content (with clear markers)
       4. Analysis instructions for each category
       5. Output format specification (JSON structure)

     - Return complete prompt as string
     - Use clear formatting and markers
     - Include examples of good vs bad practices

   - Function: build_json_schema()
     - Define expected JSON response structure:
       ```json
       {
         "overall_score": 0,
         "categories": {
           "searchability": {
             "score": 0,
             "findings": [],
             "recommendations": []
           },
           "hard_skills": {
             "score": 0,
             "matched_skills": [],
             "missing_required": [],
             "missing_preferred": [],
             "recommendations": []
           },
           "soft_skills": {
             "score": 0,
             "matched_skills": [],
             "missing_required": [],
             "missing_preferred": [],
             "recommendations": []
           },
           "recruiter_tips": {
             "score": 0,
             "findings": [],
             "recommendations": []
           }
         }
       }
       ```
     - Return as formatted string for prompt

   - Function: validate_prompt_inputs(cv_text, job_ad_text)
     - Check both inputs are non-empty strings
     - Check minimum lengths (CV: 100 chars, Job ad: 50 chars)
     - Return (True, None) or (False, error_message)

2. Create tests/test_prompt_builder.py:
   - Test build_analysis_prompt with sample CV and job ad
   - Test validate_prompt_inputs with various inputs
   - Test prompt length is reasonable (<8000 chars with sample data)
   - Verify all categories included in prompt

3. Update requirements.txt:
   - Add: pytest==7.4.3 (for testing)

4. Create pytest.ini:
   - Configure test discovery
   - Set test path to tests/

TESTING:
- Run pytest - all tests pass
- Build prompt with sample data - verify structure
- Check prompt includes all 4 categories
- Validate inputs - reject empty or too-short texts
- Print sample prompt - manually review for clarity
- Verify JSON schema is valid JSON

DELIVERABLE:
Complete prompt engineering system with validation and testing, ready to send to Gemini API.
```

---

### Prompt 4.3: Response Parsing and Score Calculation

```
Implement response parsing from Gemini and score calculation logic.

REQUIREMENTS:
1. Create utils/response_parser.py:

   - Function: extract_json_from_response(response_text)
     - Gemini might return JSON wrapped in markdown or extra text
     - Try to extract JSON using multiple strategies:
       1. Parse as pure JSON
       2. Look for ```json ... ``` blocks
       3. Look for first { to last }
     - Return parsed dict or None
     - Handle malformed JSON gracefully

   - Function: validate_analysis_response(response_dict)
     - Check response has required keys
     - Check overall_score is 0-100
     - Check categories dict exists
     - Check each category has required fields
     - Check all scores are 0-100
     - Return (True, cleaned_data) or (False, error_message)
     - Fill in missing optional fields with defaults

   - Function: calculate_overall_score(categories)
     - Take categories dict
     - Extract 4 category scores
     - Calculate average
     - Round to nearest integer
     - Return overall score
     - Handle missing scores (use 0)

   - Function: parse_analysis_response(response_text)
     - Main function that combines above steps
     - Extract JSON from response
     - Validate structure
     - Calculate overall score if not provided
     - Return complete, validated analysis dict
     - Return None and log errors if parsing fails

2. Create utils/mock_analyzer.py (for testing):
   - Function: generate_mock_analysis(cv_text, job_ad_text)
     - Create realistic mock analysis response
     - Use simple keyword matching for skills
     - Generate scores based on basic heuristics
     - Return properly structured dict
     - Useful for testing without API calls

3. Update utils/ai_client.py:
   - Add method to GeminiClient: analyze_cv(cv_text, job_ad_text)
     - Build prompt using prompt_builder
     - Send to Gemini API
     - Get response
     - Parse response using response_parser
     - Return analysis dict or None
     - Handle all errors (API, parsing, validation)
     - Add timeout (30 seconds)
     - Log API usage (for monitoring)

4. Create tests/test_response_parser.py:
   - Test extract_json_from_response with various formats
   - Test validate_analysis_response with good and bad data
   - Test calculate_overall_score
   - Test parse_analysis_response end-to-end
   - Use sample response fixtures

5. Create tests/fixtures/sample_responses.py:
   - Valid JSON response
   - JSON wrapped in markdown
   - JSON with extra text
   - Malformed JSON
   - Missing fields
   - Invalid score values

TESTING:
- Run pytest - all tests pass
- Test JSON extraction from various formats
- Test validation catches errors
- Test score calculation is accurate
- Test with mock analyzer - returns valid structure
- Test parsing handles errors gracefully
- Verify logging captures errors

DELIVERABLE:
Complete response parsing system with validation, error handling, and testing.
```

---

## Phase 5: Full Analysis (Steps 12-13)

### Context for Phase 5
We now connect everything together - sending real CV and job ad data to Gemini, getting analysis back, and displaying real results to users.

---

### Prompt 5.1: Integrate Real Analysis into Flow

```
Connect the analysis engine to the user flow, replacing mock data with real AI analysis.

REQUIREMENTS:
1. Update app.py:

   - Modify /analyze POST route:
     - Get cv_text and job_ad from session
     - Validate both exist
     - Check Gemini client is available
     - If client unavailable: flash error, redirect back to /job-input
     - Call client.analyze_cv(cv_text, job_ad)
     - If analysis fails: flash error "Analysis failed, please try again"
     - If analysis succeeds:
       - Store analysis result in session: session['analysis'] = result
       - Store timestamp: session['analyzed_at'] = current_time
       - Redirect to /results
     - Add loading state management

   - Modify /results GET route:
     - Remove mock data
     - Get analysis from session
     - If no analysis: redirect to /upload with error
     - Pass analysis data to template
     - Add error handling for corrupt analysis data

   - Add /analyze GET route (loading page):
     - Display "Analyzing your CV..." with spinner
     - Auto-submit form that POSTs to /analyze
     - This creates smooth loading UX

2. Update templates/job_input.html:
   - Form submits to /analyze-loading instead of /analyze
   - This shows loading page before processing

3. Create templates/analyzing.html:
   - Extends base.html
   - Large loading spinner
   - Message: "Analyzing your CV against the job advertisement..."
   - Sub-message: "This may take 10-30 seconds"
   - Auto-submit form that POSTs to /analyze (hidden)
   - JavaScript submits form after 1 second delay
   - No user interaction needed

4. Update templates/results.html:
   - Remove hardcoded mock scores
   - Use Jinja2 to display analysis data from backend
   - Loop through categories to display scores
   - Display findings and recommendations for each category
   - Handle missing data gracefully (show "N/A" if field missing)
   - Format skills as bullet lists
   - Color-code scores dynamically

5. Update static/css/style.css:
   - Loading spinner animation (pure CSS)
   - Larger, smoother spinner for analyzing page
   - Pulse animation

6. Add error recovery:
   - If analysis takes >45 seconds: timeout and show error
   - If API quota exceeded: specific message with retry later
   - If parsing fails: log error, show generic message
   - Always preserve CV and job ad in session for retry

TESTING:
- Complete full flow with real API key
- Upload CV → paste job ad → see loading → see real results
- Verify all 4 categories show real scores
- Verify recommendations appear
- Test with different CV/job ad combinations
- Test error cases:
  - Invalid API key
  - Network timeout
  - Malformed response
- Verify session management works
- Test retry after error

DELIVERABLE:
Fully integrated system performing real AI analysis and displaying results to users.
```

---

### Prompt 5.2: Enhance Results Display with Details

```
Improve the results page to show detailed findings, matched skills, and recommendations.

REQUIREMENTS:
1. Update templates/results.html:

   - For Searchability category expanded view:
     - "What's Working" section (green checkmarks):
       - List findings that are positive
       - Use ✓ icon for each
     - "Issues Found" section (red X marks):
       - List findings that are problems
       - Use ✗ icon for each
     - "Recommendations" section:
       - Numbered list of actionable items
       - Each recommendation on own line
       - Use highlight styling for key actions

   - For Hard Skills category expanded view:
     - "Matched Skills" section (green):
       - Display as pill badges
       - Example: [Python] [SQL] [JavaScript]
     - "Missing Required Skills" section (red):
       - Display as pill badges with priority indicators
       - Show importance if available
       - Example: [Machine Learning - High Priority]
     - "Missing Preferred Skills" section (orange):
       - Display as pill badges
     - "Recommendations" section:
       - How to incorporate missing skills
       - Where to add them in CV

   - For Soft Skills category: Same structure as Hard Skills

   - For Recruiter Tips category:
     - Same as Searchability (findings + recommendations)

   - Add "Export Tips" button (placeholder for now):
     - Will eventually export recommendations

2. Update static/css/style.css:
   - Skill pill badges:
     - Rounded, colorful tags
     - Different colors for matched/missing/preferred
     - Hover effects
   - Findings lists:
     - Clear icons (✓ and ✗)
     - Color coding
     - Good spacing
   - Recommendations:
     - Numbered list styling
     - Highlight key actions
     - Easy to scan
   - Expandable sections:
     - Smooth transitions
     - Clear expanded/collapsed states
     - Section dividers

3. Create utils/response_formatter.py:
   - Function: format_findings_for_display(findings_list)
     - Separate positive and negative findings
     - Return dict: {"positive": [...], "negative": [...]}
     - Look for keywords: "good", "correct", "properly" vs "missing", "avoid", "incorrect"

   - Function: format_skills_for_display(skills_list, importance_dict=None)
     - Take list of skills
     - Optionally add importance/priority
     - Return formatted structure for template

   - Function: prepare_results_for_template(analysis_dict)
     - Take raw analysis
     - Format all sections for display
     - Add display helpers
     - Return template-ready dict

4. Update app.py:
   - In /results route:
     - Get analysis from session
     - Format using prepare_results_for_template
     - Pass formatted data to template
   - Handle edge cases (empty lists, missing fields)

5. Add sample data helpers for development:
   - Create tests/fixtures/sample_analysis.py
   - Full realistic analysis response
   - Use for manual testing and screenshots

TESTING:
- View results with formatted display
- Verify matched skills show in green
- Verify missing skills show in red/orange
- Expand/collapse each category
- Check findings separated into positive/negative
- Verify recommendations are numbered and clear
- Test with various analysis results
- Ensure responsive on mobile
- Check accessibility (color contrast, keyboard nav)

DELIVERABLE:
Polished results page with detailed, well-formatted analysis display.
```

---

## Phase 6: Polish & Production (Steps 14-16)

### Context for Phase 6
Final phase focuses on error handling, UX improvements, performance, and production readiness.

---

### Prompt 6.1: Comprehensive Error Handling

```
Implement comprehensive error handling throughout the application.

REQUIREMENTS:
1. Create utils/error_handlers.py:

   - Class: AppError (base exception):
     - Custom exception with message and error code
     - User-friendly message
     - Technical details for logging

   - Specific exception classes:
     - FileUploadError
     - TextExtractionError
     - APIConnectionError
     - AnalysisError
     - SessionError

   - Function: get_user_friendly_message(error)
     - Convert technical errors to user-friendly messages
     - Return tuple: (message, suggested_action)

2. Update app.py error handlers:

   - 404 Not Found:
     - Render custom 404 page
     - Log page that was requested
     - Offer navigation back to home

   - 413 Request Entity Too Large:
     - Render error page with file size message
     - Show max file size (15MB)
     - Offer to return to upload

   - 500 Internal Server Error:
     - Log full error details
     - Show generic message to user
     - Don't expose technical details in production
     - Offer to report issue

   - Add catch-all error handler:
     - Catch any unhandled exceptions
     - Log with full traceback
     - Show user-friendly error page
     - Email admin if configured (optional)

3. Update all route handlers:

   - Wrap file processing in try/except:
     - Catch specific exceptions
     - Log with context
     - Flash appropriate error message
     - Redirect to appropriate page

   - Wrap API calls in try/except:
     - Handle timeout errors
     - Handle quota errors
     - Handle network errors
     - Provide retry options

   - Wrap session access in try/except:
     - Handle corrupt session data
     - Gracefully degrade
     - Clear corrupt session

4. Create templates/errors/ directory:
   - 404.html
   - 413.html
   - 500.html
   - generic_error.html
   Each with:
   - Clear error message
   - Suggested action
   - Navigation options
   - Consistent styling

5. Add user-facing error messages:
   - Create config/error_messages.py
   - Dict of error codes to friendly messages
   - Include suggestions for resolution
   - Multilingual support structure (English for now)

6. Add error logging enhancements:
   - Log user context (session ID, timestamp, route)
   - Log request details (method, IP, user agent)
   - Structured logging (JSON format)
   - Different log levels for different errors
   - Rotate log files (daily)

TESTING:
- Trigger 404 - see custom page
- Upload 20MB file - see 413 error
- Simulate 500 error - see generic message
- Break API key - see friendly error
- Corrupt session data - gracefully handled
- Check logs contain detailed error info
- Test error recovery flows
- Verify no sensitive data in user-facing errors

DELIVERABLE:
Production-ready error handling with user-friendly messages and detailed logging.
```

---

### Prompt 6.2: Loading States and UX Polish

```
Add loading states, progress indicators, and UX improvements throughout the application.

REQUIREMENTS:
1. Update templates/analyzing.html:
   - Add progress stages display:
     - Stage 1: "Uploading and processing your CV..." (0-20%)
     - Stage 2: "Analyzing document structure..." (20-40%)
     - Stage 3: "Comparing skills and requirements..." (40-70%)
     - Stage 4: "Generating recommendations..." (70-90%)
     - Stage 5: "Finalizing results..." (90-100%)

   - Implement fake progress bar:
     - Start at 0%
     - Progress through stages over 20 seconds
     - Pause at 95% until real results arrive
     - Jump to 100% when redirecting
     - Use JavaScript to update

   - Add animation:
     - Pulse effect on loading spinner
     - Progress bar fills smoothly
     - Stage text fades in/out

2. Update static/js/main.js:

   - Add progress simulation:
     - Function: simulateProgress(callback)
     - Updates progress bar over time
     - Calls callback when complete or interrupted

   - Add file upload progress:
     - On upload page, show upload progress
     - Use XMLHttpRequest or Fetch with progress events
     - Display percentage and file size
     - Disable submit during upload

   - Add form validation improvements:
     - Real-time validation feedback
     - Highlight invalid fields
     - Show checkmarks for valid fields
     - Count-down for textarea max length if we add one

   - Add keyboard shortcuts:
     - Ctrl/Cmd + Enter to submit forms
     - Escape to close modals/tooltips

   - Add smooth scrolling:
     - Auto-scroll to errors
     - Smooth navigation between sections

3. Update static/css/style.css:

   - Add loading state styles:
     - Skeleton screens for loading content
     - Pulse animations
     - Smooth transitions

   - Add micro-interactions:
     - Button hover effects with transforms
     - Input focus effects
     - Card hover elevations
     - Smooth color transitions

   - Add progress indicators:
     - Step indicator improvements (breadcrumb style)
     - Progress bar with gradient
     - Percentage display

   - Improve responsive design:
     - Better mobile layouts
     - Touch-friendly button sizes
     - Mobile-optimized forms
     - Readable text sizes

4. Add accessibility improvements:

   - Add ARIA labels to all interactive elements
   - Add role attributes where appropriate
   - Ensure keyboard navigation works everywhere
   - Add focus indicators
   - Add screen reader announcements for loading states
   - Ensure color contrast meets WCAG AA standards
   - Add alt text for any icons/images

5. Update templates/base.html:
   - Add skip to content link
   - Add language attribute
   - Add viewport meta tag
   - Add favicon (create simple icon)
   - Add loading class to body while page loads

6. Create utils/rate_limiter.py:
   - Simple rate limiting for analysis endpoint
   - Prevent abuse (max 10 analyses per hour per IP)
   - Store in session or simple in-memory dict
   - Return 429 Too Many Requests if exceeded
   - Flash message: "Please wait before analyzing another CV"

TESTING:
- Upload file - see progress bar
- Analyzing page - progress moves through stages
- Test keyboard shortcuts
- Tab through all forms - logical order
- Test with screen reader
- Test on mobile devices
- Verify rate limiting works
- Check all animations are smooth
- Test accessibility with automated tools

DELIVERABLE:
Polished UX with loading states, progress indicators, accessibility, and rate limiting.
```

---

### Prompt 6.3: Production Readiness and Documentation

```
Prepare application for production deployment with configuration, documentation, and optimization.

REQUIREMENTS:
1. Update configuration management:

   - Create config/development.py:
     - DEBUG = True
     - TESTING = False
     - Development-specific settings

   - Create config/production.py:
     - DEBUG = False
     - TESTING = False
     - Production-specific settings
     - Stricter session settings
     - HTTPS enforcement

   - Update app.py:
     - Load config based on environment variable
     - Default to development
     - Use environment variables for sensitive data
     - Validate required config on startup

2. Add environment variable support:
   - Create .env.example file:
     - List all required environment variables
     - Example values
     - Documentation for each

   - Update requirements.txt:
     - Ensure python-dotenv included

   - Load .env file in development:
     - Use dotenv to load automatically
     - Don't require .env in production (use system env vars)

3. Create deployment documentation:

   - Update README.md with comprehensive guide:
     - Project description
     - Features list
     - Technology stack
     - Prerequisites
     - Installation steps
     - Configuration guide
     - Running the application
     - Testing instructions
     - Deployment guide
     - Troubleshooting
     - Contributing guidelines (if open source)
     - License information

   - Create DEPLOYMENT.md:
     - Production deployment steps
     - Server requirements
     - Web server configuration (Nginx/Apache)
     - WSGI server setup (Gunicorn)
     - Environment variables
     - Database setup (if we add one later)
     - SSL/TLS configuration
     - Monitoring and logging
     - Backup procedures
     - Scaling considerations

4. Add performance optimizations:

   - Add caching headers to static files
   - Minify CSS in production (optional, simple version)
   - Compress responses with gzip
   - Add browser caching for assets
   - Optimize session storage
   - Add database connection pooling (future)

   - Create utils/performance.py:
     - Function: minify_css(css_content)
     - Function: get_cache_headers(file_type)

5. Add health check endpoint:
   - Route: /health
   - Returns JSON with:
     - Status: "ok" or "error"
     - Timestamp
     - Version number
     - API status (Gemini connection)
     - Disk space available
   - Use for monitoring and load balancer health checks

6. Add version and about page:
   - Create VERSION file with semantic versioning (1.0.0)
   - Route: /about
   - Display:
     - Application version
     - Description
     - Technology stack
     - Credits
     - Contact information
   - Template: templates/about.html

7. Create requirements-dev.txt:
   - Development-only dependencies:
     - pytest
     - pytest-cov (coverage)
     - black (code formatter)
     - flake8 (linter)
     - mypy (type checking)
   - Keep production requirements.txt clean

8. Add basic monitoring:
   - Create utils/metrics.py:
     - Track analysis count
     - Track average processing time
     - Track error rates
     - Store in simple JSON file or memory
   - Route: /metrics (admin only, or remove in production)
   - Display basic stats

9. Add security headers:
   - Content Security Policy
   - X-Frame-Options
   - X-Content-Type-Options
   - Strict-Transport-Security (HTTPS only)
   - X-XSS-Protection
   - Create middleware in app.py

10. Create docker support (optional):
    - Dockerfile
    - docker-compose.yml
    - Include all dependencies
    - Environment variable handling
    - Volume mounts for logs

TESTING:
- Test in production mode (DEBUG=False)
- Verify environment variables load correctly
- Test health check endpoint
- Run application with Gunicorn
- Verify static files served correctly
- Test security headers present
- Run through full deployment process
- Verify rate limiting in production
- Test error handling in production mode
- Check logs are written correctly

DELIVERABLE:
Production-ready application with comprehensive documentation, security headers, health checks, and deployment guides.
```

---

## Summary of Implementation Steps

### Total Prompts: 16 prompts across 6 phases

**Phase 1: Foundation (3 prompts)**
1. Project initialization with Flask basics
2. Static files and base template
3. Upload page structure with validation

**Phase 2: File Processing (3 prompts)**
4. Secure file upload backend
5. PDF text extraction
6. Word document text extraction

**Phase 3: User Flow (3 prompts)**
7. Job ad input page (Step 2)
8. Session management and flow control
9. Results page skeleton with mock data

**Phase 4: AI Integration (3 prompts)**
10. Gemini API setup and connection
11. Analysis prompt engineering
12. Response parsing and validation

**Phase 5: Full Analysis (2 prompts)**
13. Integrate real analysis into flow
14. Enhance results display with details

**Phase 6: Polish & Production (3 prompts)**
15. Comprehensive error handling
16. Loading states and UX polish
17. Production readiness and documentation

---

## How to Use These Prompts

### For Sequential Implementation:
1. Start with Prompt 1.1 and implement completely
2. Test thoroughly before moving to 1.2
3. Continue in order through all 16 prompts
4. Each prompt builds on previous work
5. No code is left orphaned or unintegrated

### For Code Generation LLMs:
- Copy each prompt exactly as written
- Provide context from previous prompts if needed
- Request tests for each implementation
- Ask for code review before proceeding
- Verify integration with existing code

### Best Practices:
- ✅ Complete each prompt fully before moving on
- ✅ Run tests after each prompt
- ✅ Commit code after each working step
- ✅ Document any deviations from the prompt
- ✅ Test the full application flow regularly
- ❌ Don't skip prompts or combine them
- ❌ Don't proceed if tests fail
- ❌ Don't skip error handling

This structured approach ensures a robust, well-tested application built incrementally with no big jumps in complexity.
