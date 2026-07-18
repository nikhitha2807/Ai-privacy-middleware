from presidio_analyzer import AnalyzerEngine, Pattern, PatternRecognizer

# Custom recognizer for Groq-style API keys (gsk_...)
groq_pattern = Pattern(
    name="Groq API Key Pattern",
    regex=r"gsk_[A-Za-z0-9]+",
    score=0.8,
)

groq_recognizer = PatternRecognizer(
    supported_entity="API_KEY",
    patterns=[groq_pattern],
)

analyzer = AnalyzerEngine()
analyzer.registry.add_recognizer(groq_recognizer)

text = """
mail id : shivasaiyama05@gmail.com
call : 9347434581
groq api key: gsk_iakDs8Y2ITN2D01hF1RGWGdyb3FYwJSaMPtshhsWgHd5mSodha3Uz
"""

results = analyzer.analyze(
    text=text,
    entities=["EMAIL_ADDRESS", "PHONE_NUMBER", "API_KEY"],
    language="en",
)

for r in results:
    print(r)