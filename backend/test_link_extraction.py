"""
Integration Test for Link Extraction Feature
Tests the new link extraction and question generation capabilities
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment
load_dotenv()

def test_link_extraction():
    """Test URL extraction from sample resume text"""
    from link_extractor import extract_urls_from_text, categorize_urls
    
    sample_resume = """
    JOHN SMITH
    Senior Software Engineer
    
    Contact:
    Email: john@example.com
    Phone: +1-555-0123
    LinkedIn: https://linkedin.com/in/johnsmith
    GitHub: https://github.com/johnsmith
    Portfolio: https://johnsmith.dev
    
    Experience:
    Senior Developer at TechCorp (2020-2023)
    - Built microservices using Python and FastAPI
    - Led team of 5 engineers
    
    Education:
    BS Computer Science from State University
    """
    
    print("=" * 60)
    print("TEST 1: URL EXTRACTION")
    print("=" * 60)
    
    urls = extract_urls_from_text(sample_resume)
    print(f"✓ Found {len(urls)} URLs:")
    for url in urls:
        print(f"  - {url}")
    
    assert len(urls) == 3, f"Expected 3 URLs, found {len(urls)}"
    print("✅ URL extraction test PASSED\n")
    
    # Test categorization
    print("=" * 60)
    print("TEST 2: URL CATEGORIZATION")
    print("=" * 60)
    
    categorized = categorize_urls(urls)
    print(f"✓ LinkedIn profiles: {len(categorized['linkedin'])}")
    print(f"✓ GitHub profiles: {len(categorized['github'])}")
    print(f"✓ Portfolio sites: {len(categorized['portfolio'])}")
    print(f"✓ Other links: {len(categorized['other'])}")
    
    assert len(categorized['linkedin']) == 1, "LinkedIn count mismatch"
    assert len(categorized['github']) == 1, "GitHub count mismatch"
    assert len(categorized['portfolio']) == 1, "Portfolio count mismatch"
    print("✅ URL categorization test PASSED\n")


def test_link_data_extraction():
    """Test extraction of data from categorized links"""
    from link_extractor import extract_link_data
    
    test_urls = [
        "https://linkedin.com/in/johndoe",
        "https://github.com/johndoe",
        "https://johndoe.dev"
    ]
    
    print("=" * 60)
    print("TEST 3: LINK DATA EXTRACTION")
    print("=" * 60)
    
    extracted = extract_link_data(test_urls)
    
    assert extracted['linkedin'][0]['extracted'] == True, "LinkedIn extraction failed"
    assert extracted['github'][0]['extracted'] == True, "GitHub extraction failed"
    assert extracted['portfolio'][0]['extracted'] == True, "Portfolio extraction failed"
    
    print(f"✓ LinkedIn: {extracted['linkedin'][0]['data']}")
    print(f"✓ GitHub: {extracted['github'][0]['data']}")
    print(f"✓ Portfolio: {extracted['portfolio'][0]['data']}")
    print("✅ Link data extraction test PASSED\n")


def test_link_summary():
    """Test summary generation"""
    from link_extractor import extract_link_data, generate_link_summary
    
    test_urls = [
        "https://linkedin.com/in/johndoe",
        "https://github.com/johndoe",
        "https://johndoe.dev"
    ]
    
    print("=" * 60)
    print("TEST 4: LINK SUMMARY GENERATION")
    print("=" * 60)
    
    extracted = extract_link_data(test_urls)
    summary = generate_link_summary(extracted)
    
    print(summary)
    
    assert "LinkedIn" in summary, "LinkedIn not in summary"
    assert "GitHub" in summary, "GitHub not in summary"
    assert "Portfolio" in summary, "Portfolio not in summary"
    print("✅ Summary generation test PASSED\n")


def test_no_links():
    """Test handling when no links are present"""
    from link_extractor import extract_urls_from_text, generate_link_summary
    
    resume_no_links = """
    JANE DOE
    Software Developer
    
    Experience:
    Developer at Company Inc (2021-2023)
    
    Skills: Python, JavaScript, React
    """
    
    print("=" * 60)
    print("TEST 5: NO LINKS HANDLING")
    print("=" * 60)
    
    urls = extract_urls_from_text(resume_no_links)
    print(f"✓ Found {len(urls)} URLs (expected 0)")
    
    assert len(urls) == 0, "Should find no URLs"
    
    summary = generate_link_summary({})
    print(summary)
    
    assert "No professional links" in summary or "detected" in summary.lower(), \
        "Summary should indicate no links"
    
    print("✅ No links handling test PASSED\n")


def test_url_validation():
    """Test URL format validation"""
    from link_extractor import extract_urls_from_text
    
    print("=" * 60)
    print("TEST 6: URL FORMAT VALIDATION")
    print("=" * 60)
    
    test_cases = [
        ("https://linkedin.com/in/user", 1, "Standard HTTPS URL"),
        ("http://example.com", 1, "HTTP URL"),
        ("www.example.com", 1, "www. prefix"),
        ("not-a-url", 0, "Invalid URL"),
        ("example.com/user (no protocol)", 0, "No protocol"),
    ]
    
    for text, expected_count, description in test_cases:
        urls = extract_urls_from_text(text)
        status = "✓" if len(urls) == expected_count else "✗"
        print(f"{status} {description}: {len(urls)} URL(s)")
        assert len(urls) == expected_count, f"Failed for: {description}"
    
    print("✅ URL validation test PASSED\n")


def test_duplicate_removal():
    """Test that duplicate URLs are removed"""
    from link_extractor import extract_urls_from_text
    
    resume_duplicates = """
    Check my profiles:
    LinkedIn: https://linkedin.com/in/user
    More info: https://linkedin.com/in/user
    Also: https://linkedin.com/in/user
    """
    
    print("=" * 60)
    print("TEST 7: DUPLICATE URL REMOVAL")
    print("=" * 60)
    
    urls = extract_urls_from_text(resume_duplicates)
    print(f"✓ Found {len(urls)} unique URL(s) (expected 1)")
    
    assert len(urls) == 1, "Should remove duplicates"
    print("✅ Duplicate removal test PASSED\n")


def run_all_tests():
    """Run all tests"""
    print("\n")
    print("=" * 60)
    print("LINK EXTRACTION FEATURE - TEST SUITE")
    print("=" * 60)
    print()
    
    tests = [
        test_link_extraction,
        test_link_data_extraction,
        test_link_summary,
        test_no_links,
        test_url_validation,
        test_duplicate_removal
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            print(f"❌ TEST FAILED: {str(e)}\n")
            failed += 1
    
    print("=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"PASSED: {passed}/{len(tests)}")
    print(f"FAILED: {failed}/{len(tests)}")
    print("=" * 60)
    
    if failed == 0:
        print("\nALL TESTS PASSED!\n")
        return True
    else:
        print(f"\n{failed} TEST(S) FAILED\n")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)
