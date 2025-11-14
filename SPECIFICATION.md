# CV-to-Job ATS Compatibility Analyzer - Specification Document

## 1. Project Overview

### 1.1 Purpose
Create a web application that analyzes a user's CV against a job advertisement and provides an ATS (Applicant Tracking System) compatibility score with detailed recommendations for improvement.

### 1.2 Core Functionality
- Accept CV uploads (PDF and Word formats)
- Accept job advertisement text via text input
- Analyze compatibility using AI (Gemini API)
- Provide percentage-based scores across 4 categories
- Display detailed recommendations and missing keywords

### 1.3 Target ATS Systems
The analysis is based on best practices for the most commonly used ATS platforms:
- iCIMS
- Taleo
- Jobvite

---

## 2. Technical Architecture

### 2.1 Technology Stack
- **Backend**: Python with Flask framework
- **Frontend**: HTML, CSS (minimal/custom), Vanilla JavaScript
- **AI Service**: Google Gemini API
- **File Processing**: Python libraries (PyPDF2, python-docx for text extraction)

### 2.2 Application Structure
```
cv-generator/
├── app.py                 # Flask application
├── config.py              # Configuration (API keys)
├── requirements.txt       # Python dependencies
├── .gitignore            # Exclude config from version control
├── static/
│   ├── css/
│   │   └── style.css     # Minimal custom CSS
│   └── js/
│       └── main.js       # Frontend JavaScript
├── templates/
│   ├── step1.html        # CV upload page
│   ├── step2.html        # Job ad input page
│   ├── step3.html        # Results page
│   └── error.html        # Error page
└── uploads/              # Temporary CV storage
```

### 2.3 Configuration Management
- API keys stored in `config.py` (not committed to version control)
- `.gitignore` includes `config.py`
- Include `config.example.py` with placeholder values for setup reference

---

## 3. Functional Requirements

### 3.1 Scoring System

#### 3.1.1 Score Categories
The application provides 5 scores:

1. **Searchability** (0-100%)
   - How well ATS can parse and understand the CV
   - Based on formatting and structure best practices

2. **Hard Skills** (0-100%)
   - Matching technical/professional skills between CV and job ad
   - Identifies missing required and preferred skills

3. **Soft Skills** (0-100%)
   - Matching interpersonal skills between CV and job ad
   - Identifies missing required and preferred skills

4. **Recruiter Tips** (0-100%)
   - Adherence to recruiter best practices
   - Professional presentation and content quality

5. **Overall Score** (0-100%)
   - Simple average of the 4 category scores: (Searchability + Hard Skills + Soft Skills + Recruiter Tips) / 4

### 3.2 Category Details

#### 3.2.1 Searchability Category
Evaluates ATS parsing compatibility based on:

**File Format & Structure:**
- PDF or DOCX format (not images or uncommon formats)
- Reverse chronological format
- Single column layout (no multi-column designs)

**Section Headings:**
- Standard section headings used (Work Experience, Education, Skills, Certifications)
- No unconventional or creative headings

**Contact Information:**
- Contact info in main body (not in headers/footers)
- Includes both city name and zip code

**Formatting Elements:**
- No headers or footers with critical information
- Standard fonts (Arial, Calibri, Helvetica, Georgia, Times New Roman)
- Font size: 11-12pt body, 14-16pt headers
- No multiple fonts
- 1-inch margins on all sides

**Problematic Elements to Avoid:**
- No tables, text boxes, or columns
- No special characters (stars, arrows, checkmarks, decorative symbols)
- Standard bullet points only (solid circles, open circles, or squares)
- No images, graphics, charts, or visual elements

**Dates and Abbreviations:**
- Date format: MM/YYYY (e.g., 03/2025)
- Abbreviations spelled out with acronym in parentheses (e.g., "Master of Business Administration (MBA)")

#### 3.2.2 Hard Skills Category
Analyzes technical and professional skills:

**Extraction:**
- Extract all hard skills from CV
- Extract all hard skills from job ad
- Distinguish between required and preferred skills (when indicated)

**Analysis:**
- Identify matching skills
- Identify missing required skills
- Identify missing preferred skills
- Rank missing skills by importance/frequency in job ad

**Output:**
- List of matched skills
- List of missing skills with importance ranking
- Suggestions for incorporating missing skills into CV
- Percentage score based on match rate

#### 3.2.3 Soft Skills Category
Analyzes interpersonal and behavioral skills:

**Extraction:**
- Extract all soft skills from CV
- Extract all soft skills from job ad
- Distinguish between required and preferred skills (when indicated)

**Analysis:**
- Identify matching skills
- Identify missing required skills
- Identify missing preferred skills
- Rank missing skills by importance/frequency in job ad

**Output:**
- List of matched skills
- List of missing skills with importance ranking
- Suggestions for incorporating missing skills into CV
- Percentage score based on match rate

#### 3.2.4 Recruiter Tips Category
Evaluates resume best practices:

**Resume Length:**
- 1 page for <10 years experience
- Maximum 2 pages for extensive experience
- Every detail must add value

**Professional Summary:**
- Presence of professional summary/objective
- Length: 3-5 short sentences
- Tailored to the job

**Action Verbs:**
- Use of strong action verbs at start of bullet points
- Examples: achieved, led, increased, implemented, optimized, innovated, initiated
- Transforms responsibility-based to achievement-based content

**Quantifiable Achievements:**
- Use of specific numbers, percentages, and metrics
- Examples: "increased sales by 25%", "managed team of 12", "reduced costs by $50K"
- Use of numerical symbols (%, $, #) for visibility
- Frameworks: PAR (Problem-Action-Result) or STAR structure

**Grammar and Spelling:**
- No typos or grammatical errors
- Professional language throughout

**Tailoring:**
- Evidence of customization to the specific job
- Use of keywords from job description
- Alignment with job requirements

**Formatting Consistency:**
- Consistent bullet point styles
- Consistent date formatting throughout
- Consistent spacing and alignment
- Professional appearance

**Contact Information:**
- Up-to-date and complete
- Professional email address
- Appropriate phone number format

**Employment Gaps:**
- Appropriate handling of gaps (if present)
- Clear chronological flow

---

## 4. User Experience Flow

### 4.1 Multi-Step Process

**Step 1: Upload CV**
- Page displays file upload interface
- Accepts PDF and DOCX files only
- Maximum file size: 15MB
- Client-side validation for file type and size
- Display selected filename
- "Next" button to proceed to Step 2
- Show loading spinner during file upload

**Step 2: Paste Job Advertisement**
- Page displays large text area
- Placeholder text: "Paste the job advertisement text here..."
- No character limit (any reasonable length accepted)
- "Analyze" button to submit for processing
- "Back" button to return to Step 1 and upload different CV
- Client-side validation to ensure non-empty input

**Step 3: View Results**
- Display loading spinner with message "Analyzing your CV..." during processing
- Show results page with:
  - Overall ATS Compatibility Score (large, prominent)
  - Four category scores with visual indicators
  - Detailed breakdown for each category
  - Specific recommendations
  - Missing keywords/skills
  - Action items for improvement
- Navigation options:
  - "Start New Analysis" button (clears everything, returns to Step 1)
  - "Upload Different CV" button (keeps job ad, returns to Step 1)

### 4.2 Visual Design
- Minimal, clean design with custom CSS
- Professional color scheme
- Responsive layout (mobile-friendly)
- Clear visual hierarchy
- Progress indicator showing current step (1/3, 2/3, 3/3)

### 4.3 Tooltips and Help
- Tooltip icons (?) next to each category name
- Hover/click reveals explanation:
  - **Searchability**: "How well ATS systems can parse and understand your resume format"
  - **Hard Skills**: "Technical and professional skills matching between your CV and the job requirements"
  - **Soft Skills**: "Interpersonal and behavioral skills matching between your CV and the job requirements"
  - **Recruiter Tips**: "Professional presentation and best practices that recruiters expect to see"

---

## 5. Error Handling

### 5.1 File Upload Errors

**Empty/No File Selected:**
- Error: "Please select a file to upload."
- Action: Display error message, remain on Step 1

**Invalid File Type:**
- Error: "Invalid file format. Please upload a PDF or Word document (.pdf, .doc, .docx)."
- Action: Display error message, clear file selection

**File Too Large:**
- Error: "File size exceeds 15MB limit. Please upload a smaller file."
- Action: Display error message, clear file selection

**Corrupted/Unreadable File:**
- Error: "Unable to read the file. Please ensure it's a valid PDF or Word document."
- Action: Display error message, allow retry

**Empty CV Content:**
- Error: "The uploaded file appears to be empty or contains no readable text. Please check your file and try again."
- Action: Display error message, return to Step 1

### 5.2 Job Ad Input Errors

**Empty Text Field:**
- Error: "Please paste the job advertisement text."
- Action: Display error message, remain on Step 2

**Text Too Short:**
- Error: "The job advertisement text seems too short. Please paste the complete job description."
- Action: Display error message with suggestion, remain on Step 2

### 5.3 API Errors

**Invalid API Key:**
- Error: "Configuration error: Invalid API key. Please contact the administrator."
- Action: Display error page with technical details (for developer)

**API Quota Exceeded:**
- Error: "Service temporarily unavailable due to usage limits. Please try again later."
- Action: Display error message with retry option

**API Timeout:**
- Error: "Analysis is taking longer than expected. Please try again."
- Action: Display error message with retry option

**API Failure:**
- Error: "Unable to complete analysis due to a technical error. Please try again later."
- Action: Display error message with option to go back

### 5.4 General Errors

**Network Error:**
- Error: "Network connection issue. Please check your connection and try again."
- Action: Display error with retry button

**Unexpected Error:**
- Error: "An unexpected error occurred. Please try again or contact support if the problem persists."
- Action: Display generic error page with option to start over

---

## 6. Gemini API Integration

### 6.1 API Configuration
- API key stored in `config.py`
- Use `google-generativeai` Python library
- Model: `gemini-1.5-flash` or latest stable version

### 6.2 Prompt Engineering

The application sends a structured prompt to Gemini containing:

1. **CV Text** (extracted from uploaded file)
2. **Job Ad Text** (from user input)
3. **Analysis Instructions** including:
   - Score each category (Searchability, Hard Skills, Soft Skills, Recruiter Tips)
   - Provide detailed breakdown
   - List matched and missing skills
   - Rank missing skills by importance
   - Provide specific, actionable recommendations
   - Output structured JSON response

### 6.3 Expected JSON Response Format
```json
{
  "overall_score": 75,
  "categories": {
    "searchability": {
      "score": 80,
      "findings": [
        "Uses standard section headings ✓",
        "Contains tables which may cause parsing issues ✗",
        "Contact info properly placed in body ✓"
      ],
      "recommendations": [
        "Remove tables and use simple text formatting",
        "Ensure all dates follow MM/YYYY format"
      ]
    },
    "hard_skills": {
      "score": 70,
      "matched_skills": ["Python", "SQL", "Data Analysis"],
      "missing_required": ["Machine Learning", "AWS"],
      "missing_preferred": ["Docker", "Kubernetes"],
      "recommendations": [
        "Add Machine Learning projects or experience to match job requirements",
        "Highlight any AWS experience or consider obtaining AWS certification"
      ]
    },
    "soft_skills": {
      "score": 75,
      "matched_skills": ["Leadership", "Communication"],
      "missing_required": ["Team Collaboration"],
      "missing_preferred": ["Problem Solving"],
      "recommendations": [
        "Add examples demonstrating team collaboration",
        "Include problem-solving scenarios in your achievements"
      ]
    },
    "recruiter_tips": {
      "score": 75,
      "findings": [
        "Good use of action verbs ✓",
        "Resume is 2 pages (appropriate for experience level) ✓",
        "Some achievements lack quantification ✗",
        "Professional summary is clear and focused ✓"
      ],
      "recommendations": [
        "Quantify achievements with specific metrics (%, $, numbers)",
        "Use STAR method for describing accomplishments"
      ]
    }
  }
}
```

### 6.4 Prompt Template Structure

```
You are an expert ATS (Applicant Tracking System) analyzer and resume consultant. Analyze the provided CV against the job advertisement and provide detailed scoring and recommendations.

**CV Content:**
[EXTRACTED_CV_TEXT]

**Job Advertisement:**
[JOB_AD_TEXT]

**Analysis Tasks:**

1. **Searchability (ATS Parsing)**: Score 0-100%
   Evaluate based on:
   - File format compatibility
   - Section heading standards
   - Contact information placement
   - Font and formatting choices
   - Absence of problematic elements (tables, columns, special characters, graphics)
   - Date formatting (MM/YYYY)
   - Proper abbreviation usage

2. **Hard Skills**: Score 0-100%
   - Extract hard skills from CV and job ad
   - Identify matched skills
   - Identify missing required skills (if distinguished in job ad)
   - Identify missing preferred skills (if distinguished in job ad)
   - Rank missing skills by importance/frequency in job ad
   - Provide suggestions for incorporating missing skills

3. **Soft Skills**: Score 0-100%
   - Extract soft skills from CV and job ad
   - Identify matched skills
   - Identify missing required skills (if distinguished in job ad)
   - Identify missing preferred skills (if distinguished in job ad)
   - Rank missing skills by importance/frequency in job ad
   - Provide suggestions for incorporating missing skills

4. **Recruiter Tips**: Score 0-100%
   Evaluate:
   - Resume length appropriateness
   - Professional summary quality
   - Use of action verbs
   - Quantifiable achievements
   - Grammar and spelling
   - Tailoring to job
   - Formatting consistency
   - Professional contact information
   - Employment gap handling

**Output Format:**
Provide your analysis as a JSON object following this exact structure:
[JSON_STRUCTURE_HERE]

Be specific, actionable, and prioritize the most impactful recommendations.
```

---

## 7. File Processing

### 7.1 Text Extraction

**PDF Files:**
- Use `PyPDF2` or `pdfplumber` library
- Extract text content
- Handle multi-page documents
- Preserve basic structure

**Word Files:**
- Use `python-docx` library
- Extract text from paragraphs and tables
- Handle .doc and .docx formats

### 7.2 File Storage
- Uploaded files temporarily saved to `uploads/` directory
- Files named with unique identifier (timestamp + random string)
- Files deleted after analysis completion
- Implement cleanup routine for orphaned files

---

## 8. Development Requirements

### 8.1 Python Dependencies
```
Flask==3.0.0
google-generativeai==0.3.0
PyPDF2==3.0.1
python-docx==1.1.0
Werkzeug==3.0.0
pdfplumber==0.10.0  # Alternative for better PDF extraction
```

### 8.2 Key Commands

**Setup:**
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment (Windows)
venv\Scripts\activate

# Activate virtual environment (Mac/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create config.py from example
cp config.example.py config.py
# Edit config.py and add your Gemini API key
```

**Development:**
```bash
# Run development server
python app.py

# Run on specific port
python app.py --port 5001
```

**Testing:**
```bash
# Run tests (if implemented)
pytest

# Run specific test file
pytest tests/test_analysis.py
```

---

## 9. File Structure and Key Files

### 9.1 Configuration Files

**config.example.py:**
```python
# Copy this file to config.py and add your API key
GEMINI_API_KEY = "your-api-key-here"
MAX_FILE_SIZE = 15 * 1024 * 1024  # 15MB in bytes
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx'}
UPLOAD_FOLDER = 'uploads'
```

**requirements.txt:**
Lists all Python dependencies with versions

**.gitignore:**
```
# Configuration
config.py

# Virtual environment
venv/
env/

# Python
__pycache__/
*.py[cod]
*$py.class
*.so

# Uploads
uploads/*
!uploads/.gitkeep

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db
```

### 9.2 Application Structure

**app.py:**
- Flask application initialization
- Route handlers for all steps
- File upload handling
- API integration
- Error handling

**static/css/style.css:**
- Minimal, clean styling
- Responsive design
- Professional color scheme
- Progress indicators
- Loading spinner styles

**static/js/main.js:**
- Client-side validation
- File upload handling
- Loading spinner management
- Tooltip functionality
- Form submission

---

## 10. Future Enhancements (Backlog)

### 10.1 User Authentication
- User account creation
- Login/logout functionality
- Password reset

### 10.2 Analysis History
- Save previous analyses
- View past results
- Compare multiple CVs
- Track improvements over time

### 10.3 Additional Features
- Download results as PDF
- Side-by-side CV comparison
- Resume templates library
- Real-time CV editor with suggestions
- Multiple job ad comparisons
- Industry-specific analysis

---

## 11. Security Considerations

### 11.1 File Upload Security
- Validate file extensions
- Scan for malicious content
- Limit file sizes
- Use secure filenames (no user input in filenames)
- Temporary storage with automatic cleanup

### 11.2 Data Privacy
- No permanent storage of user CVs
- No tracking or analytics (initially)
- HTTPS in production
- Secure API key storage

### 11.3 API Security
- API key not exposed to client
- Rate limiting on API calls
- Error messages don't expose sensitive info

---

## 12. Testing Strategy

### 12.1 Unit Tests
- File upload validation
- Text extraction functions
- Score calculation logic
- Error handling

### 12.2 Integration Tests
- Complete analysis workflow
- API integration
- File processing pipeline

### 12.3 Manual Testing Scenarios
- Upload various CV formats
- Test with different job ads
- Verify error messages
- Check responsive design
- Test with large files (near 15MB limit)
- Test with minimal/maximum content

---

## 13. Deployment Considerations

### 13.1 Production Environment
- Use production-grade WSGI server (Gunicorn)
- Configure environment variables
- Set up HTTPS
- Implement logging
- Monitor API usage

### 13.2 Environment Variables
```bash
FLASK_ENV=production
GEMINI_API_KEY=<your-key>
SECRET_KEY=<random-secret>
MAX_CONTENT_LENGTH=15728640  # 15MB
```

---

## Document Version
Version 1.0 - Initial Specification
Created: 2025-11-13
