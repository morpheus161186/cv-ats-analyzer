"""
Tests for prompt_builder module
"""

import pytest
import json
from utils.prompt_builder import (
    build_analysis_prompt,
    build_json_schema,
    validate_prompt_inputs,
    CATEGORY_INSTRUCTIONS
)


# Sample test data
SAMPLE_CV = """
John Doe
Software Engineer

SUMMARY
Experienced software engineer with 5 years of Python and JavaScript development.

SKILLS
- Python, JavaScript, React, Node.js
- SQL, MongoDB
- Git, Docker, AWS

WORK EXPERIENCE
Senior Developer at Tech Corp (2020-Present)
- Developed web applications using React and Node.js
- Improved system performance by 40%
- Led team of 3 developers

Developer at StartupCo (2018-2020)
- Built RESTful APIs with Python Flask
- Implemented CI/CD pipelines

EDUCATION
BS Computer Science, University of Tech (2018)
"""

SAMPLE_JOB_AD = """
Software Engineer Position

We are seeking a talented Software Engineer to join our team.

REQUIREMENTS:
- 3+ years of experience in Python
- Strong knowledge of JavaScript and React
- Experience with SQL databases
- Excellent communication skills
- Team player with leadership abilities

PREFERRED:
- AWS experience
- Docker knowledge
- Agile/Scrum experience

Join our dynamic team and work on exciting projects!
"""


class TestValidatePromptInputs:
    """Tests for validate_prompt_inputs function"""

    def test_valid_inputs(self):
        """Test with valid CV and job ad"""
        is_valid, error = validate_prompt_inputs(SAMPLE_CV, SAMPLE_JOB_AD)
        assert is_valid is True
        assert error is None

    def test_empty_cv(self):
        """Test with empty CV"""
        is_valid, error = validate_prompt_inputs("", SAMPLE_JOB_AD)
        assert is_valid is False
        assert "CV text is empty" in error

    def test_empty_job_ad(self):
        """Test with empty job ad"""
        is_valid, error = validate_prompt_inputs(SAMPLE_CV, "")
        assert is_valid is False
        assert "Job ad text is empty" in error

    def test_short_cv(self):
        """Test with CV too short"""
        short_cv = "John Doe - Engineer"
        is_valid, error = validate_prompt_inputs(short_cv, SAMPLE_JOB_AD)
        assert is_valid is False
        assert "too short" in error
        assert "100 characters" in error

    def test_short_job_ad(self):
        """Test with job ad too short"""
        short_job = "We need a developer"
        is_valid, error = validate_prompt_inputs(SAMPLE_CV, short_job)
        assert is_valid is False
        assert "too short" in error
        assert "50 characters" in error

    def test_non_string_inputs(self):
        """Test with non-string inputs"""
        is_valid, error = validate_prompt_inputs(123, SAMPLE_JOB_AD)
        assert is_valid is False
        assert "must be strings" in error

    def test_whitespace_only(self):
        """Test with whitespace-only inputs"""
        is_valid, error = validate_prompt_inputs("   ", SAMPLE_JOB_AD)
        assert is_valid is False
        assert "CV text is empty" in error


class TestBuildJsonSchema:
    """Tests for build_json_schema function"""

    def test_returns_string(self):
        """Test that function returns a string"""
        schema = build_json_schema()
        assert isinstance(schema, str)

    def test_valid_json(self):
        """Test that returned schema is valid JSON"""
        schema = build_json_schema()
        parsed = json.loads(schema)  # Should not raise exception
        assert isinstance(parsed, dict)

    def test_has_required_keys(self):
        """Test that schema has all required keys"""
        schema = build_json_schema()
        parsed = json.loads(schema)

        assert "overall_score" in parsed
        assert "categories" in parsed
        assert isinstance(parsed["categories"], dict)

    def test_has_all_categories(self):
        """Test that schema includes all four categories"""
        schema = build_json_schema()
        parsed = json.loads(schema)
        categories = parsed["categories"]

        assert "searchability" in categories
        assert "hard_skills" in categories
        assert "soft_skills" in categories
        assert "recruiter_tips" in categories

    def test_category_structure(self):
        """Test that each category has expected structure"""
        schema = build_json_schema()
        parsed = json.loads(schema)

        # Check searchability structure (new schema with strengths/issues)
        searchability = parsed["categories"]["searchability"]
        assert "score" in searchability
        assert "strengths" in searchability
        assert "issues" in searchability
        assert "recommendations" in searchability

        # Check hard_skills structure
        hard_skills = parsed["categories"]["hard_skills"]
        assert "score" in hard_skills
        assert "matched_skills" in hard_skills
        assert "missing_required" in hard_skills
        assert "missing_preferred" in hard_skills
        assert "recommendations" in hard_skills

        # Check recruiter_tips structure (new schema with strengths/areas_for_improvement)
        recruiter_tips = parsed["categories"]["recruiter_tips"]
        assert "score" in recruiter_tips
        assert "strengths" in recruiter_tips
        assert "areas_for_improvement" in recruiter_tips
        assert "recommendations" in recruiter_tips


class TestBuildAnalysisPrompt:
    """Tests for build_analysis_prompt function"""

    def test_returns_string(self):
        """Test that function returns a string"""
        prompt = build_analysis_prompt(SAMPLE_CV, SAMPLE_JOB_AD)
        assert isinstance(prompt, str)

    def test_includes_cv_content(self):
        """Test that prompt includes CV content"""
        prompt = build_analysis_prompt(SAMPLE_CV, SAMPLE_JOB_AD)
        assert "John Doe" in prompt
        assert "Software Engineer" in prompt

    def test_includes_job_ad_content(self):
        """Test that prompt includes job ad content"""
        prompt = build_analysis_prompt(SAMPLE_CV, SAMPLE_JOB_AD)
        assert "3+ years of experience" in prompt
        assert "Python" in prompt

    def test_includes_all_categories(self):
        """Test that prompt mentions all four categories"""
        prompt = build_analysis_prompt(SAMPLE_CV, SAMPLE_JOB_AD)
        assert "SEARCHABILITY" in prompt or "searchability" in prompt
        assert "HARD SKILLS" in prompt or "hard_skills" in prompt
        assert "SOFT SKILLS" in prompt or "soft_skills" in prompt
        assert "RECRUITER TIPS" in prompt or "recruiter_tips" in prompt

    def test_includes_json_schema(self):
        """Test that prompt includes the JSON schema"""
        prompt = build_analysis_prompt(SAMPLE_CV, SAMPLE_JOB_AD)
        assert "overall_score" in prompt
        assert "categories" in prompt

    def test_prompt_length_reasonable(self):
        """Test that prompt length is under 9000 characters with sample data"""
        prompt = build_analysis_prompt(SAMPLE_CV, SAMPLE_JOB_AD)
        assert len(prompt) < 9000  # Updated to accommodate improved, more detailed prompts

    def test_raises_on_invalid_inputs(self):
        """Test that function raises ValueError on invalid inputs"""
        with pytest.raises(ValueError):
            build_analysis_prompt("", SAMPLE_JOB_AD)

        with pytest.raises(ValueError):
            build_analysis_prompt(SAMPLE_CV, "")

    def test_has_clear_markers(self):
        """Test that prompt has clear section markers"""
        prompt = build_analysis_prompt(SAMPLE_CV, SAMPLE_JOB_AD)
        assert "=== CV CONTENT ===" in prompt
        assert "=== JOB ADVERTISEMENT ===" in prompt
        assert "=== ANALYSIS TASK ===" in prompt
        assert "=== OUTPUT FORMAT ===" in prompt

    def test_includes_category_instructions(self):
        """Test that prompt includes category instructions"""
        prompt = build_analysis_prompt(SAMPLE_CV, SAMPLE_JOB_AD)
        # Should include parts of the instructions
        assert "ATS" in prompt
        assert "score" in prompt.lower()


class TestCategoryInstructions:
    """Tests for CATEGORY_INSTRUCTIONS constant"""

    def test_has_all_categories(self):
        """Test that all required categories are defined"""
        assert "searchability" in CATEGORY_INSTRUCTIONS
        assert "hard_skills" in CATEGORY_INSTRUCTIONS
        assert "soft_skills" in CATEGORY_INSTRUCTIONS
        assert "recruiter_tips" in CATEGORY_INSTRUCTIONS

    def test_instructions_are_strings(self):
        """Test that all instructions are non-empty strings"""
        for category, instructions in CATEGORY_INSTRUCTIONS.items():
            assert isinstance(instructions, str)
            assert len(instructions) > 0

    def test_instructions_have_substance(self):
        """Test that instructions are detailed (not just placeholders)"""
        for category, instructions in CATEGORY_INSTRUCTIONS.items():
            # Each instruction should be at least 200 characters
            assert len(instructions) > 200, f"{category} instructions are too short"


class TestPromptIntegration:
    """Integration tests for the complete prompt building process"""

    def test_full_prompt_workflow(self):
        """Test complete workflow from validation to prompt building"""
        # Validate inputs
        is_valid, error = validate_prompt_inputs(SAMPLE_CV, SAMPLE_JOB_AD)
        assert is_valid

        # Build prompt
        prompt = build_analysis_prompt(SAMPLE_CV, SAMPLE_JOB_AD)
        assert len(prompt) > 0

        # Verify structure
        assert "CV CONTENT" in prompt
        assert "JOB ADVERTISEMENT" in prompt
        assert "overall_score" in prompt

    def test_prompt_suitable_for_ai(self):
        """Test that prompt has good structure for AI consumption"""
        prompt = build_analysis_prompt(SAMPLE_CV, SAMPLE_JOB_AD)

        # Should have clear sections
        assert prompt.count("===") >= 6  # Multiple section markers

        # Should request JSON output
        assert "JSON" in prompt

        # Should have instructions
        assert "analyze" in prompt.lower() or "Analyze" in prompt
