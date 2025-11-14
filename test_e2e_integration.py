"""
End-to-End Integration Test
Tests the complete CV analysis pipeline from upload to results
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.prompt_builder import build_analysis_prompt
from utils.ai_client import GeminiClient
from utils.response_parser import parse_analysis_response
import config

# Sample data
SAMPLE_CV = """
John Doe
Software Engineer
john.doe@email.com | (555) 123-4567 | New York, NY 10001

PROFESSIONAL SUMMARY
Experienced software engineer with 5+ years in Python and JavaScript development.
Proven track record of delivering scalable web applications and leading development teams.

SKILLS
Programming: Python, JavaScript, React, Node.js, HTML/CSS
Databases: PostgreSQL, MongoDB, Redis
Tools & Platforms: Git, Docker, AWS, Jenkins, Kubernetes
Methodologies: Agile, Scrum, TDD

WORK EXPERIENCE

Senior Software Engineer | Tech Corp | New York, NY | 2020 - Present
- Developed and maintained web applications using React and Node.js, serving 100K+ users
- Improved system performance by 40% through code optimization and caching strategies
- Led team of 3 developers in implementing new features and fixing critical bugs
- Implemented CI/CD pipelines using Jenkins, reducing deployment time by 60%
- Collaborated with product managers and designers on feature planning

Software Engineer | StartupCo | San Francisco, CA | 2018 - 2020
- Built RESTful APIs with Python Flask serving 10K+ daily requests
- Designed and implemented database schemas for PostgreSQL
- Worked with cross-functional teams to deliver features on tight deadlines
- Mentored 2 junior developers on coding best practices

EDUCATION
Bachelor of Science in Computer Science | University of Technology | 2018
GPA: 3.7/4.0
"""

SAMPLE_JOB_AD = """
Senior Software Engineer

We are seeking a talented Senior Software Engineer to join our innovative team!

REQUIREMENTS:
- 3+ years of professional software development experience
- Strong proficiency in Python and JavaScript
- Experience with modern frontend frameworks (React, Vue, or Angular)
- Solid understanding of SQL databases and data modeling
- Excellent communication and teamwork skills
- Proven leadership abilities and experience mentoring junior developers
- Experience with cloud platforms (AWS, Azure, or GCP)

PREFERRED QUALIFICATIONS:
- Experience with Docker and container orchestration (Kubernetes)
- Knowledge of microservices architecture
- Experience with CI/CD pipelines
- Familiarity with Agile/Scrum methodologies
- Strong problem-solving skills and attention to detail

WHAT WE OFFER:
- Competitive salary and equity
- Comprehensive health benefits
- Professional development opportunities
- Collaborative and inclusive work environment

Join us and help build the future of technology!
"""


def test_end_to_end():
    """Test complete analysis pipeline"""

    print("=" * 80)
    print("END-TO-END INTEGRATION TEST")
    print("=" * 80)

    # Step 1: Initialize Gemini client
    print("\n1. Initializing Gemini client...")
    try:
        client = GeminiClient(config.GEMINI_API_KEY, config.GEMINI_MODEL)
        if not client.is_available():
            print("❌ FAILED: Gemini client not available")
            return False
        print("✓ Gemini client initialized")
    except Exception as e:
        print(f"❌ FAILED: Error initializing client: {e}")
        return False

    # Step 2: Build analysis prompt
    print("\n2. Building analysis prompt...")
    try:
        prompt = build_analysis_prompt(SAMPLE_CV, SAMPLE_JOB_AD)
        print(f"✓ Prompt built ({len(prompt)} characters)")
    except Exception as e:
        print(f"❌ FAILED: Error building prompt: {e}")
        return False

    # Step 3: Send to Gemini API
    print("\n3. Sending request to Gemini API...")
    try:
        response = client.generate_response(prompt)
        if response is None:
            print("❌ FAILED: No response from Gemini")
            return False
        print(f"✓ Response received ({len(response)} characters)")
    except Exception as e:
        print(f"❌ FAILED: Error getting response: {e}")
        return False

    # Step 4: Parse response
    print("\n4. Parsing AI response...")
    try:
        success, result = parse_analysis_response(response)
        if not success:
            print(f"❌ FAILED: Parsing failed: {result}")
            return False
        print("✓ Response parsed successfully")
    except Exception as e:
        print(f"❌ FAILED: Error parsing response: {e}")
        return False

    # Step 5: Validate result structure
    print("\n5. Validating result structure...")

    # Check overall score
    if 'overall_score' not in result:
        print("❌ FAILED: Missing overall_score")
        return False
    print(f"✓ Overall score: {result['overall_score']}%")

    # Check categories
    if 'categories' not in result:
        print("❌ FAILED: Missing categories")
        return False

    categories = result['categories']
    required_categories = ['searchability', 'hard_skills', 'soft_skills', 'recruiter_tips']

    for cat_name in required_categories:
        if cat_name not in categories:
            print(f"❌ FAILED: Missing category '{cat_name}'")
            return False

        cat = categories[cat_name]

        # Check score
        if 'score' not in cat:
            print(f"❌ FAILED: Missing score in '{cat_name}'")
            return False

        print(f"✓ {cat_name}: {cat['score']}%")

        # Category-specific validation
        if cat_name in ['searchability', 'recruiter_tips']:
            if 'findings' not in cat:
                print(f"  ⚠ Warning: Missing findings in '{cat_name}'")
            else:
                print(f"  - Findings: {len(cat['findings'])} items")

            if 'recommendations' not in cat:
                print(f"  ⚠ Warning: Missing recommendations in '{cat_name}'")
            else:
                print(f"  - Recommendations: {len(cat['recommendations'])} items")

        elif cat_name in ['hard_skills', 'soft_skills']:
            if 'matched_skills' not in cat:
                print(f"  ⚠ Warning: Missing matched_skills in '{cat_name}'")
            else:
                print(f"  - Matched skills: {len(cat['matched_skills'])} items")

            if 'missing_required' not in cat:
                print(f"  ⚠ Warning: Missing missing_required in '{cat_name}'")
            else:
                print(f"  - Missing required: {len(cat['missing_required'])} items")

            if 'missing_preferred' not in cat:
                print(f"  ⚠ Warning: Missing missing_preferred in '{cat_name}'")
            else:
                print(f"  - Missing preferred: {len(cat['missing_preferred'])} items")

            if 'recommendations' not in cat:
                print(f"  ⚠ Warning: Missing recommendations in '{cat_name}'")
            else:
                print(f"  - Recommendations: {len(cat['recommendations'])} items")

    # Step 6: Display sample analysis
    print("\n" + "=" * 80)
    print("SAMPLE ANALYSIS RESULTS")
    print("=" * 80)

    print(f"\nOverall ATS Compatibility: {result['overall_score']}%")
    print("\nCategory Breakdown:")
    for cat_name in required_categories:
        cat = categories[cat_name]
        print(f"  • {cat_name.replace('_', ' ').title()}: {cat['score']}%")

    # Show sample recommendations
    print("\n" + "-" * 80)
    print("SAMPLE RECOMMENDATIONS (Hard Skills)")
    print("-" * 80)
    if 'hard_skills' in categories and 'recommendations' in categories['hard_skills']:
        for i, rec in enumerate(categories['hard_skills']['recommendations'][:3], 1):
            print(f"{i}. {rec}")

    print("\n" + "=" * 80)
    print("✓ ALL TESTS PASSED!")
    print("=" * 80)

    return True


if __name__ == "__main__":
    success = test_end_to_end()
    sys.exit(0 if success else 1)
