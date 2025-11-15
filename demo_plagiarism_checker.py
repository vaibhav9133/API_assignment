import sys
import os

# Add the flask_api directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'Question1_Plagiarism_Checker', 'flask_api'))

from utils import calculate_cosine_similarity, highlight_matching_text
import joblib
import time

def main():
    print("=" * 70)
    print("🚀 PLAGIARISM CHECKER - TERMINAL DEMONSTRATION")
    print("=" * 70)
    print()
    
    # Load the trained model
    try:
        model_path = os.path.join('Question1_Plagiarism_Checker', 'flask_api', 'plagiarism_model.pkl')
        model = joblib.load(model_path)
        print("✅ Machine Learning model loaded successfully!")
    except Exception as e:
        print(f"❌ Error loading model: {e}")
        return
    
    print()
    
    # Load sample files
    try:
        original_path = os.path.join('Question1_Plagiarism_Checker', 'sample_data', 'original.txt')
        submission_path = os.path.join('Question1_Plagiarism_Checker', 'sample_data', 'submission.txt')
        
        with open(original_path, 'r') as f:
            original_text = f.read()
        
        with open(submission_path, 'r') as f:
            submission_text = f.read()
        
        print("✅ Sample files loaded successfully!")
    except Exception as e:
        print(f"❌ Error loading files: {e}")
        return
    
    print()
    print("📄 ORIGINAL DOCUMENT:")
    print("-" * 50)
    print(original_text[:200] + "..." if len(original_text) > 200 else original_text)
    print()
    
    print("📄 SUBMISSION DOCUMENT:")
    print("-" * 50)
    print(submission_text[:200] + "..." if len(submission_text) > 200 else submission_text)
    print()
    
    print("🔍 ANALYZING FOR PLAGIARISM...")
    print("-" * 50)
    
    # Calculate similarity
    start_time = time.time()
    similarity = calculate_cosine_similarity(original_text, submission_text)
    analysis_time = time.time() - start_time
    
    # Get ML prediction
    prediction = model.predict([[similarity]])[0]
    probability = model.predict_proba([[similarity]])[0][1]
    
    # Get highlighted text
    highlight1, highlight2 = highlight_matching_text(original_text, submission_text)
    
    print(f"📊 RESULTS:")
    print(f"   Cosine Similarity Score: {similarity:.4f} ({similarity*100:.2f}%)")
    print(f"   ML Model Prediction: {'PLAGIARIZED' if prediction else 'ORIGINAL'}")
    print(f"   Plagiarism Probability: {probability:.4f} ({probability*100:.2f}%)")
    print(f"   Analysis Time: {analysis_time:.3f} seconds")
    print()
    
    # Interpretation
    print("🧠 INTERPRETATION:")
    print("-" * 50)
    if similarity > 0.8:
        print("🔴 HIGH SIMILARITY - Very likely plagiarized")
        print("   Recommendation: Investigate further")
    elif similarity > 0.5:
        print("🟡 MODERATE SIMILARITY - Possible plagiarism")
        print("   Recommendation: Manual review recommended")
    else:
        print("🟢 LOW SIMILARITY - Likely original")
        print("   Recommendation: Appears to be original work")
    
    print()
    print("🎨 TEXT HIGHLIGHTING PREVIEW:")
    print("-" * 50)
    
    # Show highlighted text (simplified for terminal)
    clean_highlight1 = highlight1.replace('<mark style=\'background-color: yellow; padding: 2px;\'>', '[MATCH]').replace('</mark>', '[/MATCH]')
    clean_highlight2 = highlight2.replace('<mark style=\'background-color: yellow; padding: 2px;\'>', '[MATCH]').replace('</mark>', '[/MATCH]')
    
    print("Original with matches marked:")
    print(clean_highlight1[:300] + "..." if len(clean_highlight1) > 300 else clean_highlight1)
    print()
    print("Submission with matches marked:")
    print(clean_highlight2[:300] + "..." if len(clean_highlight2) > 300 else clean_highlight2)
    
    print()
    print("=" * 70)
    print("✅ PLAGIARISM ANALYSIS COMPLETE!")
    print("=" * 70)
    print()
    print("💡 ADDITIONAL FEATURES AVAILABLE:")
    print("   • Web interface with drag & drop file upload")
    print("   • Real-time similarity visualization")
    print("   • Detailed analysis dashboard")
    print("   • Multiple file format support")
    print("   • REST API for integration")
    print("   • Batch processing capabilities")
    print()
    print("🌐 TO RUN WEB INTERFACE:")
    print("   1. cd Question1_Plagiarism_Checker/flask_api")
    print("   2. python app.py")
    print("   3. In another terminal:")
    print("      cd Question1_Plagiarism_Checker/streamlit_app")
    print("      streamlit run app.py")
    print()
    print("🔗 API ENDPOINTS:")
    print("   GET  http://localhost:5000/           - Health check")
    print("   POST http://localhost:5000/check      - File upload check")
    print("   POST http://localhost:5000/test       - JSON text check")
    print()
    
if __name__ == "__main__":
    main()