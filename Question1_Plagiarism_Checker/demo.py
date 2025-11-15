#!/usr/bin/env python3
"""
Question 1 - Plagiarism Checker Demo Script
==========================================

This script demonstrates the key features of the plagiarism detection system.
Run this script to see the plagiarism checker in action with various examples.
"""

import sys
import os
import time
import json

# Add the flask_api directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'flask_api'))

from utils import calculate_cosine_similarity, highlight_matching_text

def print_header(title):
    """Print a formatted header."""
    print("\n" + "="*60)
    print(f" {title}")
    print("="*60)

def print_result(original, submission, similarity, is_plagiarized, probability=None):
    """Print formatted results."""
    print(f"\n📄 Original Text:")
    print(f"   '{original}'")
    print(f"\n📄 Submission Text:")
    print(f"   '{submission}'")
    print(f"\n📊 Analysis Results:")
    print(f"   • Similarity Score: {similarity:.4f} ({similarity*100:.2f}%)")
    print(f"   • Classification: {'🚨 PLAGIARIZED' if is_plagiarized else '✅ ORIGINAL'}")
    if probability:
        print(f"   • Confidence: {probability:.4f} ({probability*100:.2f}%)")
    
    # Get highlighted text
    highlight1, highlight2 = highlight_matching_text(original, submission)
    print(f"\n🎨 Highlighted Similarities:")
    print(f"   Original: {highlight1}")
    print(f"   Submission: {highlight2}")

def demo_similarity_calculation():
    """Demonstrate cosine similarity calculation."""
    print_header("COSINE SIMILARITY DEMONSTRATION")
    
    test_cases = [
        {
            "name": "High Similarity (Likely Plagiarized)",
            "original": "The quick brown fox jumps over the lazy dog",
            "submission": "A quick brown fox leaps over the lazy dog",
            "expected": "High"
        },
        {
            "name": "Medium Similarity (Requires Review)",
            "original": "Machine learning algorithms can detect patterns in data",
            "submission": "AI algorithms are capable of pattern recognition in datasets",
            "expected": "Medium"
        },
        {
            "name": "Low Similarity (Original Work)",
            "original": "Python is a programming language",
            "submission": "The weather is sunny today",
            "expected": "Low"
        },
        {
            "name": "Academic Example",
            "original": "Climate change refers to long-term shifts in temperatures and weather patterns",
            "submission": "Global warming indicates extended changes in temperature and climate conditions",
            "expected": "Medium-High"
        }
    ]
    
    for i, case in enumerate(test_cases, 1):
        print(f"\n🔍 Test Case {i}: {case['name']}")
        print("-" * 50)
        
        similarity = calculate_cosine_similarity(case['original'], case['submission'])
        
        # Simple threshold-based classification for demo
        if similarity > 0.7:
            classification = "PLAGIARIZED"
            is_plagiarized = True
        elif similarity > 0.3:
            classification = "SUSPICIOUS - MANUAL REVIEW NEEDED"
            is_plagiarized = False
        else:
            classification = "ORIGINAL"
            is_plagiarized = False
        
        print_result(case['original'], case['submission'], similarity, is_plagiarized)
        print(f"   • Expected Range: {case['expected']}")
        print(f"   • Classification: {classification}")

def demo_ml_model():
    """Demonstrate ML model predictions if available."""
    print_header("MACHINE LEARNING MODEL DEMONSTRATION")
    
    try:
        import joblib
        model_path = os.path.join(os.path.dirname(__file__), 'flask_api', 'plagiarism_model.pkl')
        
        if os.path.exists(model_path):
            model = joblib.load(model_path)
            print("✅ ML Model loaded successfully!")
            
            test_cases = [
                ("The quick brown fox jumps over the lazy dog", 
                 "A quick brown fox leaps over the lazy dog"),
                ("Python is a programming language", 
                 "The weather is sunny today"),
                ("Data science involves statistical analysis", 
                 "Data science includes statistical methods")
            ]
            
            for i, (original, submission) in enumerate(test_cases, 1):
                print(f"\n🤖 ML Prediction {i}:")
                print("-" * 30)
                
                similarity = calculate_cosine_similarity(original, submission)
                prediction = model.predict([[similarity]])[0]
                probability = model.predict_proba([[similarity]])[0][1]
                
                print_result(original, submission, similarity, bool(prediction), probability)
                
        else:
            print("❌ ML Model not found. Please run 'python flask_api/model.py' to train the model.")
            
    except ImportError:
        print("❌ Required libraries not installed. Please run 'pip install -r requirements.txt'")

def demo_text_highlighting():
    """Demonstrate text highlighting functionality."""
    print_header("TEXT HIGHLIGHTING DEMONSTRATION")
    
    original = "Machine learning is a subset of artificial intelligence that enables computers to learn and make decisions from data without being explicitly programmed."
    submission = "Machine learning represents a branch of artificial intelligence allowing computers to learn and decide from data without explicit programming."
    
    print("📝 Text Highlighting Analysis:")
    print("-" * 40)
    
    similarity = calculate_cosine_similarity(original, submission)
    highlight1, highlight2 = highlight_matching_text(original, submission)
    
    print(f"\n📄 Original Text:")
    print(f"   {original}")
    print(f"\n📄 Submission Text:")
    print(f"   {submission}")
    print(f"\n🎨 Highlighted Results:")
    print(f"   Original: {highlight1}")
    print(f"   Submission: {highlight2}")
    print(f"\n📊 Similarity Score: {similarity:.4f} ({similarity*100:.2f}%)")

def demo_api_simulation():
    """Simulate API responses."""
    print_header("API RESPONSE SIMULATION")
    
    print("🌐 Simulating Flask API responses...")
    
    api_test_case = {
        "original": "Artificial intelligence is transforming modern technology",
        "submission": "AI is revolutionizing contemporary tech"
    }
    
    similarity = calculate_cosine_similarity(api_test_case['original'], api_test_case['submission'])
    highlight1, highlight2 = highlight_matching_text(api_test_case['original'], api_test_case['submission'])
    
    # Simulate API response
    api_response = {
        "similarity_score": round(float(similarity), 4),
        "plagiarized": similarity > 0.5,
        "highlighted_original": highlight1,
        "highlighted_submission": highlight2,
        "status": "success",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
    }
    
    print("\n📤 API Request:")
    print(json.dumps(api_test_case, indent=2))
    
    print("\n📥 API Response:")
    print(json.dumps(api_response, indent=2))

def main():
    """Run all demonstrations."""
    print("🚀 PLAGIARISM CHECKER DEMONSTRATION")
    print("="*60)
    print("This demo showcases the key features of the plagiarism detection system.")
    print("The system uses TF-IDF vectorization and cosine similarity for text comparison.")
    
    try:
        # Run demonstrations
        demo_similarity_calculation()
        demo_text_highlighting()
        demo_ml_model()
        demo_api_simulation()
        
        print_header("DEMONSTRATION COMPLETE")
        print("✅ All demonstrations completed successfully!")
        print("\n🔗 To test the live API:")
        print("   1. Run: python flask_api/app.py")
        print("   2. Visit: http://localhost:5000")
        print("   3. Use POST /test endpoint with JSON data")
        
        print("\n🌐 To test the web interface:")
        print("   1. Run: streamlit run streamlit_app/app.py")
        print("   2. Visit: http://localhost:8501")
        
        print("\n📖 For more details, see:")
        print("   • EXPLANATION.md - Complete technical explanation")
        print("   • IMPLEMENTATION_GUIDE.md - Setup and usage guide")
        print("   • README.md - Quick start guide")
        
    except Exception as e:
        print(f"\n❌ Error during demonstration: {e}")
        print("Please ensure all dependencies are installed:")
        print("   pip install -r requirements.txt")

if __name__ == "__main__":
    main()