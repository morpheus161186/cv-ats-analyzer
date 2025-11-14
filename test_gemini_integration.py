"""
Integration test for Gemini API with prompt builder and response parser
"""

import config
from utils.ai_client import GeminiClient
from utils.prompt_builder import build_analysis_prompt
from utils.response_parser import parse_analysis_response, get_category_summary

# Sample CV and Job Ad
SAMPLE_CV = """
John Doe
Software Engineer
john.doe@email.com | (555) 123-4567

PROFESSIONAL SUMMARY
Experienced software engineer with 5+ years in Python and JavaScript development.
Proven track record of delivering scalable web applications.

SKILLS
- Programming: Python, JavaScript, React, Node.js
- Databases: SQL, PostgreSQL, MongoDB
- Tools: Git, Docker, AWS
- Methodologies: Agile, Scrum

WORK EXPERIENCE
Senior Developer, Tech Corp (2020 - Present)
- Developed web applications using React and Node.js
- Improved system performance by 40%
- Led team of 3 developers
- Implemented CI/CD pipelines using Jenkins

Developer, StartupCo (2018 - 2020)
- Built RESTful APIs with Python Flask
- Designed database schemas for PostgreSQL
- Collaborated with cross-functional teams

EDUCATION
Bachelor of Science in Computer Science
University of Technology, 2018
"""

SAMPLE_JOB_AD = """
Senior Software Engineer

We are seeking a talented Senior Software Engineer to join our growing team.

REQUIREMENTS:
- 3+ years of experience in Python development
- Strong knowledge of JavaScript and modern frameworks (React, Vue, or Angular)
- Experience with SQL databases
- Excellent communication and collaboration skills
- Proven leadership abilities
- Experience with cloud platforms (AWS, Azure, or GCP)

PREFERRED QUALIFICATIONS:
- Docker and containerization experience
- Kubernetes knowledge
- Experience with Agile/Scrum methodologies
- CI/CD pipeline experience
- Microservices architecture experience

We offer competitive salary, excellent benefits, and opportunities for growth.
"""


def test_gemini_integration():
    """Test complete workflow with Gemini API"""

    print("=" * 80)
    print("GEMINI API INTEGRATION TEST")
    print("=" * 80)

    # Step 1: Initialize Gemini client
    print("\n1. Initializing Gemini client...")
    client = GeminiClient(config.GEMINI_API_KEY, config.GEMINI_MODEL)

    if not client.is_available():
        print("❌ ERROR: Gemini client not available!")
        return False

    print("✓ Gemini client initialized successfully")

    # Step 2: Build analysis prompt
    print("\n2. Building analysis prompt...")
    try:
        prompt = build_analysis_prompt(SAMPLE_CV, SAMPLE_JOB_AD)
        print(f"✓ Prompt built successfully ({len(prompt)} characters)")
    except Exception as e:
        print(f"❌ ERROR building prompt: {e}")
        return False

    # Step 3: Send to Gemini API
    print("\n3. Sending request to Gemini API...")
    try:
        response = client.generate_response(prompt)
        if response is None:
            print("❌ ERROR: No response from Gemini")
            return False
        print(f"✓ Response received ({len(response)} characters)")
        print("\nRaw response preview (first 300 chars):")
        print("-" * 80)
        print(response[:300] + "...")
        print("-" * 80)
    except Exception as e:
        print(f"❌ ERROR getting response: {e}")
        return False

    # Step 4: Parse response
    print("\n4. Parsing response...")
    try:
        success, result = parse_analysis_response(response)

        if not success:
            print(f"❌ ERROR parsing response: {result}")
            return False

        print("✓ Response parsed successfully")
    except Exception as e:
        print(f"❌ ERROR during parsing: {e}")
        return False

    # Step 5: Validate parsed data
    print("\n5. Validating parsed data...")

    if not isinstance(result, dict):
        print("❌ ERROR: Result is not a dictionary")
        return False

    if "overall_score" not in result:
        print("❌ ERROR: Missing overall_score")
        return False

    if "categories" not in result:
        print("❌ ERROR: Missing categories")
        return False

    required_categories = ["searchability", "hard_skills", "soft_skills", "recruiter_tips"]
    for cat in required_categories:
        if cat not in result["categories"]:
            print(f"❌ ERROR: Missing category '{cat}'")
            return False

        if "score" not in result["categories"][cat]:
            print(f"❌ ERROR: Missing score in '{cat}'")
            return False

    print("✓ All required fields present")

    # Step 6: Display results
    print("\n6. Analysis Results:")
    print("=" * 80)

    print(f"\nOverall Score: {result['overall_score']}%")
    print("\nCategory Scores:")
    for category, data in result["categories"].items():
        score = data["score"]
        print(f"  - {category.replace('_', ' ').title()}: {score}%")

    # Display detailed findings
    print("\n" + "=" * 80)
    print("DETAILED FINDINGS")
    print("=" * 80)

    for category, data in result["categories"].items():
        print(f"\n{category.upper().replace('_', ' ')}")
        print("-" * 40)

        if "matched_skills" in data:
            print(f"Matched Skills: {', '.join(data['matched_skills']) if data['matched_skills'] else 'None'}")
        if "missing_required" in data:
            print(f"Missing Required: {', '.join(data['missing_required']) if data['missing_required'] else 'None'}")
        if "missing_preferred" in data:
            print(f"Missing Preferred: {', '.join(data['missing_preferred']) if data['missing_preferred'] else 'None'}")

        if "findings" in data:
            print("Findings:")
            for finding in data.get("findings", []):
                print(f"  • {finding}")

        if "recommendations" in data:
            print("Recommendations:")
            for rec in data.get("recommendations", []):
                print(f"  • {rec}")

    # Step 7: Test summary generation
    print("\n" + "=" * 80)
    print("7. Generating summary...")
    summary = get_category_summary(result)

    if summary is None:
        print("❌ ERROR: Failed to generate summary")
        return False

    print("✓ Summary generated successfully")
    print(f"\nSummary: {summary}")

    print("\n" + "=" * 80)
    print("✓ ALL TESTS PASSED!")
    print("=" * 80)

    return True


if __name__ == "__main__":
    success = test_gemini_integration()
    exit(0 if success else 1)
