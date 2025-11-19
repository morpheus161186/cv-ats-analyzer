"""
Tests for response_parser module
"""

import pytest
import json
import copy
from utils.response_parser import (
    extract_json_from_response,
    validate_analysis_response,
    parse_analysis_response,
    get_category_summary
)


# Sample valid response data
VALID_RESPONSE_DATA = {
    "overall_score": 75,
    "categories": {
        "searchability": {
            "score": 80,
            "findings": ["Good ATS compatibility", "Standard formatting used"],
            "recommendations": ["Add keywords", "Use standard section headings"]
        },
        "hard_skills": {
            "score": 70,
            "matched_skills": ["Python", "JavaScript", "React"],
            "missing_required": ["AWS"],
            "missing_preferred": ["Docker"],
            "recommendations": ["Add AWS experience", "Include Docker projects"]
        },
        "soft_skills": {
            "score": 75,
            "matched_skills": ["Leadership", "Communication"],
            "missing_required": ["Team management"],
            "missing_preferred": [],
            "recommendations": ["Demonstrate team management experience"]
        },
        "recruiter_tips": {
            "score": 75,
            "findings": ["Strong achievements", "Good quantification"],
            "recommendations": ["Add more metrics", "Tailor to job description"]
        }
    }
}


class TestExtractJsonFromResponse:
    """Tests for extract_json_from_response function"""

    def test_pure_json_strategy(self):
        """Test Strategy 1: Pure JSON response"""
        json_str = json.dumps(VALID_RESPONSE_DATA)
        result = extract_json_from_response(json_str)

        assert result is not None
        assert result["overall_score"] == 75
        assert "categories" in result

    def test_markdown_json_block_strategy(self):
        """Test Strategy 2: JSON in markdown code blocks"""
        json_str = json.dumps(VALID_RESPONSE_DATA, indent=2)
        markdown_response = f"Here's the analysis:\n```json\n{json_str}\n```\nHope this helps!"

        result = extract_json_from_response(markdown_response)

        assert result is not None
        assert result["overall_score"] == 75
        assert "categories" in result

    def test_generic_code_block_strategy(self):
        """Test Strategy 3: JSON in generic code blocks"""
        json_str = json.dumps(VALID_RESPONSE_DATA, indent=2)
        code_block_response = f"Analysis results:\n```\n{json_str}\n```\n"

        result = extract_json_from_response(code_block_response)

        assert result is not None
        assert result["overall_score"] == 75

    def test_brace_delimited_strategy(self):
        """Test Strategy 4: JSON with surrounding text"""
        json_str = json.dumps(VALID_RESPONSE_DATA)
        text_response = f"Sure, here's the analysis: {json_str} Let me know if you need more details."

        result = extract_json_from_response(text_response)

        assert result is not None
        assert result["overall_score"] == 75

    def test_none_input(self):
        """Test with None input"""
        result = extract_json_from_response(None)
        assert result is None

    def test_empty_string(self):
        """Test with empty string"""
        result = extract_json_from_response("")
        assert result is None

    def test_non_string_input(self):
        """Test with non-string input"""
        result = extract_json_from_response(123)
        assert result is None

    def test_invalid_json(self):
        """Test with invalid JSON that fails all strategies"""
        invalid_response = "This is not JSON at all, just plain text."
        result = extract_json_from_response(invalid_response)
        assert result is None

    def test_malformed_json(self):
        """Test with malformed JSON"""
        malformed = '{"overall_score": 75, "categories": {'
        result = extract_json_from_response(malformed)
        assert result is None


class TestValidateAnalysisResponse:
    """Tests for validate_analysis_response function"""

    def test_valid_complete_response(self):
        """Test with valid complete response"""
        is_valid, result = validate_analysis_response(copy.deepcopy(VALID_RESPONSE_DATA))

        assert is_valid is True
        assert isinstance(result, dict)
        assert result["overall_score"] == 75

    def test_non_dict_input(self):
        """Test with non-dictionary input"""
        is_valid, error = validate_analysis_response("not a dict")

        assert is_valid is False
        assert "not a dictionary" in error

    def test_missing_overall_score(self):
        """Test with missing overall_score (should calculate from categories)"""
        data = copy.deepcopy(VALID_RESPONSE_DATA)
        del data["overall_score"]

        is_valid, result = validate_analysis_response(data)

        assert is_valid is True
        # Should calculate: (80 + 70 + 75 + 75) / 4 = 75
        assert result["overall_score"] == 75

    def test_invalid_overall_score_range(self):
        """Test with overall_score out of range"""
        data = copy.deepcopy(VALID_RESPONSE_DATA)
        data["overall_score"] = 150

        is_valid, error = validate_analysis_response(data)

        assert is_valid is False
        assert "out of range" in error

    def test_invalid_overall_score_type(self):
        """Test with non-integer overall_score"""
        data = copy.deepcopy(VALID_RESPONSE_DATA)
        data["overall_score"] = "not a number"

        is_valid, error = validate_analysis_response(data)

        assert is_valid is False
        assert "must be an integer" in error

    def test_missing_categories(self):
        """Test with missing categories key"""
        data = {"overall_score": 75}

        is_valid, error = validate_analysis_response(data)

        assert is_valid is False
        assert "Missing 'categories'" in error

    def test_categories_not_dict(self):
        """Test with categories not being a dictionary"""
        data = {
            "overall_score": 75,
            "categories": "not a dict"
        }

        is_valid, error = validate_analysis_response(data)

        assert is_valid is False
        assert "'categories' must be a dictionary" in error

    def test_missing_required_category(self):
        """Test with missing required category (should add default)"""
        data = {
            "overall_score": 75,
            "categories": {
                "searchability": {
                    "score": 80,
                    "findings": [],
                    "recommendations": []
                }
                # Missing other 3 categories
            }
        }

        is_valid, result = validate_analysis_response(data)

        assert is_valid is True
        assert "hard_skills" in result["categories"]
        assert "soft_skills" in result["categories"]
        assert "recruiter_tips" in result["categories"]
        assert result["categories"]["hard_skills"]["score"] == 0

    def test_missing_category_score(self):
        """Test with missing score in category (should default to 0)"""
        data = copy.deepcopy(VALID_RESPONSE_DATA)
        del data["categories"]["searchability"]["score"]

        is_valid, result = validate_analysis_response(data)

        assert is_valid is True
        assert result["categories"]["searchability"]["score"] == 0

    def test_invalid_category_score_range(self):
        """Test with category score out of range"""
        data = copy.deepcopy(VALID_RESPONSE_DATA)
        data["categories"]["searchability"]["score"] = 150

        is_valid, error = validate_analysis_response(data)

        assert is_valid is False
        assert "out of range" in error

    def test_missing_recommendations(self):
        """Test with missing recommendations (should add empty list)"""
        data = copy.deepcopy(VALID_RESPONSE_DATA)
        del data["categories"]["searchability"]["recommendations"]

        is_valid, result = validate_analysis_response(data)

        assert is_valid is True
        assert result["categories"]["searchability"]["recommendations"] == []

    def test_string_recommendations_converted_to_list(self):
        """Test that string recommendations are converted to list"""
        data = copy.deepcopy(VALID_RESPONSE_DATA)
        data["categories"]["searchability"]["recommendations"] = "Single recommendation"

        is_valid, result = validate_analysis_response(data)

        assert is_valid is True
        assert isinstance(result["categories"]["searchability"]["recommendations"], list)
        assert len(result["categories"]["searchability"]["recommendations"]) == 1

    def test_hard_skills_structure(self):
        """Test hard_skills category specific validation"""
        data = {
            "overall_score": 75,
            "categories": {
                "searchability": {"score": 80, "findings": [], "recommendations": []},
                "hard_skills": {"score": 70},  # Missing fields
                "soft_skills": {"score": 75, "matched_skills": [], "missing_required": [], "missing_preferred": [], "recommendations": []},
                "recruiter_tips": {"score": 75, "findings": [], "recommendations": []}
            }
        }

        is_valid, result = validate_analysis_response(data)

        assert is_valid is True
        assert "matched_skills" in result["categories"]["hard_skills"]
        assert "missing_required" in result["categories"]["hard_skills"]
        assert "missing_preferred" in result["categories"]["hard_skills"]
        assert isinstance(result["categories"]["hard_skills"]["matched_skills"], list)

    def test_soft_skills_structure(self):
        """Test soft_skills category specific validation"""
        data = {
            "overall_score": 75,
            "categories": {
                "searchability": {"score": 80, "findings": [], "recommendations": []},
                "hard_skills": {"score": 70, "matched_skills": [], "missing_required": [], "missing_preferred": [], "recommendations": []},
                "soft_skills": {"score": 75},  # Missing fields
                "recruiter_tips": {"score": 75, "findings": [], "recommendations": []}
            }
        }

        is_valid, result = validate_analysis_response(data)

        assert is_valid is True
        assert "matched_skills" in result["categories"]["soft_skills"]
        assert "missing_required" in result["categories"]["soft_skills"]
        assert "missing_preferred" in result["categories"]["soft_skills"]

    def test_overall_score_recalculation(self):
        """Test that overall_score is recalculated if suspicious"""
        data = copy.deepcopy(VALID_RESPONSE_DATA)
        data["overall_score"] = 0  # Suspicious - should recalculate

        is_valid, result = validate_analysis_response(data)

        assert is_valid is True
        # Should calculate: (80 + 70 + 75 + 75) / 4 = 75
        assert result["overall_score"] == 75

    def test_overall_score_recalculation_significant_difference(self):
        """Test that overall_score is recalculated if differs significantly"""
        data = copy.deepcopy(VALID_RESPONSE_DATA)
        data["overall_score"] = 50  # Differs by >10 from calculated 75

        is_valid, result = validate_analysis_response(data)

        assert is_valid is True
        assert result["overall_score"] == 75  # Recalculated


class TestParseAnalysisResponse:
    """Tests for parse_analysis_response function"""

    def test_valid_pure_json_response(self):
        """Test with valid pure JSON response"""
        json_str = json.dumps(VALID_RESPONSE_DATA)

        success, result = parse_analysis_response(json_str)

        assert success is True
        assert isinstance(result, dict)
        assert result["overall_score"] == 75

    def test_valid_markdown_response(self):
        """Test with valid markdown-wrapped JSON"""
        json_str = json.dumps(VALID_RESPONSE_DATA, indent=2)
        markdown_response = f"```json\n{json_str}\n```"

        success, result = parse_analysis_response(markdown_response)

        assert success is True
        assert result["overall_score"] == 75

    def test_invalid_json_extraction(self):
        """Test with response that fails JSON extraction"""
        invalid_response = "This is just text, no JSON here."

        success, error = parse_analysis_response(invalid_response)

        assert success is False
        assert "Failed to extract JSON" in error

    def test_invalid_validation(self):
        """Test with JSON that fails validation"""
        invalid_data = {"overall_score": 150}  # Out of range
        json_str = json.dumps(invalid_data)

        success, error = parse_analysis_response(json_str)

        assert success is False
        assert "validation failed" in error

    def test_integration_with_missing_fields(self):
        """Test complete flow with missing optional fields"""
        minimal_data = {
            "overall_score": 75,
            "categories": {
                "searchability": {"score": 80},
                "hard_skills": {"score": 70},
                "soft_skills": {"score": 75},
                "recruiter_tips": {"score": 75}
            }
        }
        json_str = json.dumps(minimal_data)

        success, result = parse_analysis_response(json_str)

        assert success is True
        # Should have filled in missing fields with new schema
        assert "strengths" in result["categories"]["searchability"]
        assert "issues" in result["categories"]["searchability"]
        assert "matched_skills" in result["categories"]["hard_skills"]
        assert "strengths" in result["categories"]["recruiter_tips"]
        assert "areas_for_improvement" in result["categories"]["recruiter_tips"]


class TestGetCategorySummary:
    """Tests for get_category_summary function"""

    def test_valid_analysis_data(self):
        """Test with valid analysis data"""
        summary = get_category_summary(VALID_RESPONSE_DATA)

        assert summary is not None
        assert summary["overall_score"] == 75
        assert "category_scores" in summary
        assert summary["category_scores"]["searchability"] == 80
        assert summary["category_scores"]["hard_skills"] == 70
        assert summary["category_scores"]["soft_skills"] == 75
        assert summary["category_scores"]["recruiter_tips"] == 75

    def test_missing_categories(self):
        """Test with missing categories key"""
        invalid_data = {"overall_score": 75}
        summary = get_category_summary(invalid_data)

        assert summary is None

    def test_non_dict_input(self):
        """Test with non-dictionary input"""
        summary = get_category_summary("not a dict")

        assert summary is None

    def test_missing_overall_score(self):
        """Test with missing overall_score (should default to 0)"""
        data = {
            "categories": {
                "searchability": {"score": 80},
                "hard_skills": {"score": 70}
            }
        }
        summary = get_category_summary(data)

        assert summary is not None
        assert summary["overall_score"] == 0

    def test_empty_categories(self):
        """Test with empty categories"""
        data = {
            "overall_score": 75,
            "categories": {}
        }
        summary = get_category_summary(data)

        assert summary is not None
        assert summary["category_scores"] == {}


class TestResponseParserIntegration:
    """Integration tests for the complete parsing process"""

    def test_real_world_gemini_response(self):
        """Test with realistic Gemini API response format"""
        # Simulates actual Gemini response with markdown wrapper
        gemini_response = """Sure, I've analyzed the CV against the job advertisement. Here's my detailed analysis:

```json
{
  "overall_score": 72,
  "categories": {
    "searchability": {
      "score": 85,
      "findings": [
        "Uses standard section headings",
        "Single column layout detected",
        "No complex formatting or tables"
      ],
      "recommendations": [
        "Add more industry keywords",
        "Ensure consistent date formatting"
      ]
    },
    "hard_skills": {
      "score": 65,
      "matched_skills": ["Python", "JavaScript", "React"],
      "missing_required": ["AWS", "Kubernetes"],
      "missing_preferred": ["Docker", "CI/CD"],
      "recommendations": [
        "Add AWS certification or projects",
        "Include containerization experience"
      ]
    },
    "soft_skills": {
      "score": 70,
      "matched_skills": ["Leadership", "Communication"],
      "missing_required": ["Agile methodology"],
      "missing_preferred": ["Mentoring"],
      "recommendations": [
        "Demonstrate Agile/Scrum experience",
        "Add examples of mentoring junior developers"
      ]
    },
    "recruiter_tips": {
      "score": 68,
      "findings": [
        "Good use of metrics in achievements",
        "Experience section well-structured"
      ],
      "recommendations": [
        "Add summary section at top",
        "Quantify more achievements with percentages"
      ]
    }
  }
}
```

Let me know if you need any clarification on the analysis!"""

        success, result = parse_analysis_response(gemini_response)

        assert success is True
        assert result["overall_score"] == 72
        assert len(result["categories"]) == 4
        assert result["categories"]["searchability"]["score"] == 85

    def test_complete_workflow_with_summary(self):
        """Test complete parsing and summary generation workflow"""
        json_str = json.dumps(VALID_RESPONSE_DATA, indent=2)
        markdown_response = f"```json\n{json_str}\n```"

        # Parse response
        success, result = parse_analysis_response(markdown_response)
        assert success is True

        # Generate summary
        summary = get_category_summary(result)
        assert summary is not None
        assert summary["overall_score"] == 75
        assert len(summary["category_scores"]) == 4

    def test_error_handling_chain(self):
        """Test that errors propagate correctly through the chain"""
        invalid_response = "No JSON here at all!"

        # Should fail at extraction
        success, error = parse_analysis_response(invalid_response)
        assert success is False

        # Summary should handle None gracefully
        summary = get_category_summary(None)
        assert summary is None
