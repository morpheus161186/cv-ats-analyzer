"""
Prompt Builder for CV Analysis
Creates structured prompts for Gemini API to analyze CVs against job ads
"""

import json

# Detailed analysis instructions for each category
CATEGORY_INSTRUCTIONS = {
    "searchability": """
Evaluate ATS (Applicant Tracking System) parsing compatibility based on:

KEY CRITERIA TO CHECK:
- Standard section headings (e.g., "Work Experience", "Education", "Skills", "Summary")
- Single column layout (not multi-column)
- Standard fonts (Arial, Calibri, Times New Roman, etc.)
- No tables, text boxes, headers/footers, or images
- Standard bullet points (•, -, *) - no special characters
- Date formats are clear (MM/YYYY or Month YYYY)
- Contact information in main document body (not header/footer)
- File format compatibility (PDF, DOCX)
- No graphics, charts, or special formatting
- Consistent formatting throughout

SCORING:
- Give a score from 0-100% based on how many ATS best practices are followed
- 90-100%: Excellent ATS compatibility
- 70-89%: Good with minor improvements needed
- 50-69%: Moderate issues present
- Below 50%: Major ATS compatibility issues

OUTPUT:
- List specific issues found (be concrete and specific)
- Provide actionable recommendations to improve ATS compatibility
""",

    "hard_skills": """
Evaluate technical/hard skills match between CV and job requirements.

KEY CRITERIA TO CHECK:
1. Required Skills Analysis:
   - Extract all required technical skills from job ad
   - Check if CV explicitly mentions each required skill
   - Look for skills in multiple sections (Skills, Experience, Projects)
   - Consider synonyms and related technologies

2. Preferred/Nice-to-Have Skills:
   - Identify preferred skills mentioned in job ad
   - Check CV for these additional skills

3. Skill Depth/Experience:
   - Look for years of experience with key technologies
   - Check for practical application (projects, achievements)
   - Consider certifications or formal training

SCORING:
- Score 0-100% based on skill match percentage
- Required skills weighted more heavily than preferred
- Formula: (Required skills matched / Total required) * 70% + (Preferred skills matched / Total preferred) * 30%
- Award bonus points for exceeding requirements

OUTPUT:
- List all matched skills with evidence from CV
- List all missing required skills
- List missing preferred skills
- Provide specific recommendations for addressing skill gaps
""",

    "soft_skills": """
Evaluate interpersonal/soft skills match between CV and job requirements.

KEY CRITERIA TO CHECK:
1. Required Soft Skills:
   - Extract soft skills from job ad (e.g., "leadership", "communication", "teamwork")
   - Look for evidence in CV (achievements, responsibilities, action verbs)
   - Check Experience section for demonstrated soft skills

2. Common Soft Skills to Assess:
   - Communication (written, verbal, presentation)
   - Leadership (managed, led, mentored)
   - Teamwork (collaborated, coordinated)
   - Problem-solving (resolved, improved, optimized)
   - Adaptability (learned, transitioned)
   - Time management (prioritized, organized)

3. Evidence Quality:
   - Specific examples > generic claims
   - Quantified achievements > vague statements
   - Action verbs indicating skill use

SCORING:
- Score 0-100% based on soft skills demonstrated
- Required soft skills: 70% of score
- Additional relevant soft skills: 30% of score
- Award points for strong evidence (numbers, outcomes)

OUTPUT:
- List matched soft skills with evidence from CV
- List missing required soft skills
- List missing preferred soft skills
- Provide recommendations for better demonstrating soft skills
""",

    "recruiter_tips": """
Evaluate overall CV professional presentation and recruiter appeal.

KEY CRITERIA TO CHECK:
1. Summary/Objective:
   - Present and compelling?
   - Tailored to this job?
   - Highlights key qualifications?

2. Achievement Focus:
   - Uses quantified achievements (numbers, percentages, metrics)?
   - Shows impact and results?
   - Uses strong action verbs?

3. Relevance and Tailoring:
   - Recent experience relevant to job?
   - Key qualifications prominent?
   - Keywords from job ad incorporated?

4. Professional Presentation:
   - Appropriate length (1-2 pages for most roles)?
   - No typos or grammatical errors?
   - Consistent formatting?
   - Clear contact information?

5. Red Flags to Check:
   - Employment gaps explained?
   - Job hopping patterns?
   - Overly generic content?
   - Unprofessional email address?

SCORING:
- Score 0-100% based on professional presentation
- Strong achievements and metrics: 30%
- Relevance and tailoring: 30%
- Professional presentation: 25%
- No red flags: 15%

OUTPUT:
- List positive findings (strengths)
- List areas for improvement
- Provide specific, actionable recommendations
- Highlight any red flags that need addressing
"""
}


def build_json_schema():
    """
    Build the expected JSON response schema for Gemini.

    Returns:
        str: JSON schema as formatted string
    """
    schema = {
        "overall_score": 0,
        "categories": {
            "searchability": {
                "score": 0,
                "findings": ["List specific issues found"],
                "recommendations": ["List actionable recommendations"]
            },
            "hard_skills": {
                "score": 0,
                "matched_skills": ["List matched skills with evidence"],
                "missing_required": ["List missing required skills"],
                "missing_preferred": ["List missing preferred/nice-to-have skills"],
                "recommendations": ["List recommendations"]
            },
            "soft_skills": {
                "score": 0,
                "matched_skills": ["List matched soft skills with evidence"],
                "missing_required": ["List missing required soft skills"],
                "missing_preferred": ["List missing preferred soft skills"],
                "recommendations": ["List recommendations"]
            },
            "recruiter_tips": {
                "score": 0,
                "findings": ["List positive findings and areas for improvement"],
                "recommendations": ["List specific actionable recommendations"]
            }
        }
    }

    return json.dumps(schema, indent=2)


def validate_prompt_inputs(cv_text, job_ad_text):
    """
    Validate CV and job ad inputs before building prompt.

    Args:
        cv_text (str): CV text content
        job_ad_text (str): Job advertisement text

    Returns:
        tuple: (is_valid: bool, error_message: str or None)
    """
    # Check if inputs are strings
    if not isinstance(cv_text, str) or not isinstance(job_ad_text, str):
        return False, "CV and job ad must be strings"

    # Check if inputs are non-empty
    if not cv_text or not cv_text.strip():
        return False, "CV text is empty"

    if not job_ad_text or not job_ad_text.strip():
        return False, "Job ad text is empty"

    # Check minimum lengths
    cv_text = cv_text.strip()
    job_ad_text = job_ad_text.strip()

    if len(cv_text) < 100:
        return False, f"CV text is too short ({len(cv_text)} characters). Minimum 100 characters required."

    if len(job_ad_text) < 50:
        return False, f"Job ad text is too short ({len(job_ad_text)} characters). Minimum 50 characters required."

    return True, None


def build_analysis_prompt(cv_text, job_ad_text):
    """
    Build a complete analysis prompt for Gemini API.

    Args:
        cv_text (str): The CV text to analyze
        job_ad_text (str): The job advertisement text

    Returns:
        str: Complete formatted prompt for Gemini
    """
    # Validate inputs first
    is_valid, error_msg = validate_prompt_inputs(cv_text, job_ad_text)
    if not is_valid:
        raise ValueError(f"Invalid prompt inputs: {error_msg}")

    # Build the structured prompt
    prompt = f"""You are an expert ATS (Applicant Tracking System) analyzer and career consultant. Your task is to analyze a CV against a job advertisement and provide detailed feedback across four categories.

=== CV CONTENT ===
{cv_text.strip()}

=== END CV ===

=== JOB ADVERTISEMENT ===
{job_ad_text.strip()}

=== END JOB AD ===

=== ANALYSIS TASK ===

Analyze the CV against the job advertisement in these four categories:

1. **SEARCHABILITY (ATS Compatibility)**
{CATEGORY_INSTRUCTIONS['searchability']}

2. **HARD SKILLS**
{CATEGORY_INSTRUCTIONS['hard_skills']}

3. **SOFT SKILLS**
{CATEGORY_INSTRUCTIONS['soft_skills']}

4. **RECRUITER TIPS**
{CATEGORY_INSTRUCTIONS['recruiter_tips']}

=== OUTPUT FORMAT ===

You MUST respond with ONLY a valid JSON object (no markdown, no extra text) in this exact structure:

{build_json_schema()}

IMPORTANT INSTRUCTIONS:
- Provide ONLY the JSON response, with no additional text before or after
- All scores must be integers between 0 and 100
- Be specific and actionable in your findings and recommendations
- Base your analysis on actual content from the CV and job ad
- For hard_skills and soft_skills, list actual skills found, not generic statements
- Calculate overall_score as the average of the four category scores
- Ensure the JSON is properly formatted and valid

Begin your analysis now:"""

    return prompt
