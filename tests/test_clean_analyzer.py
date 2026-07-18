#!/usr/bin/env python3
"""
Test creating a completely clean analyzer
"""

from presidio_analyzer import AnalyzerEngine, Pattern, PatternRecognizer

def test_clean_analyzer():
    """Test creating analyzer with no default recognizers"""
    
    print("🧹 Testing Clean Analyzer")
    print("=" * 40)
    
    test_text = 'john@example.com | 9876543210 | DOB:01/01/1990'
    
    # Create analyzer with no default recognizers
    analyzer = AnalyzerEngine()
    
    # Remove all recognizers
    all_recognizers = analyzer.registry.recognizers.copy()
    for recognizer in all_recognizers:
        analyzer.registry.remove_recognizer(recognizer)
    
    print(f"After removal: {len(analyzer.registry.recognizers)} recognizers")
    
    # Test with no recognizers
    results = analyzer.analyze(text=test_text, language="en")
    print(f"Results with no recognizers: {len(results)} entities")
    
    # Add only EMAIL recognizer
    from presidio_analyzer.predefined_recognizers import EmailRecognizer
    email_recognizer = EmailRecognizer()
    analyzer.registry.add_recognizer(email_recognizer)
    
    print(f"After adding EMAIL: {len(analyzer.registry.recognizers)} recognizers")
    
    # Test with only EMAIL
    results = analyzer.analyze(text=test_text, entities=["EMAIL_ADDRESS"], language="en")
    print(f"Results with only EMAIL: {len(results)} entities")
    for result in results:
        print(f"  - {result.entity_type}: {test_text[result.start:result.end]}")

if __name__ == "__main__":
    test_clean_analyzer()
