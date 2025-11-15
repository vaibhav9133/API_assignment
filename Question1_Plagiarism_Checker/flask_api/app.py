from flask import Flask, request, jsonify
from flask_cors import CORS
from utils import calculate_cosine_similarity, highlight_matching_text
import joblib
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for cross-origin requests

# Load the trained model
try:
    model = joblib.load("plagiarism_model.pkl")
    print("Model loaded successfully!")
except FileNotFoundError:
    print("Model not found. Please run model.py to train the model first.")
    model = None

@app.route("/", methods=["GET"])
def home():
    """Health check endpoint."""
    return jsonify({
        "status": "API is running",
        "endpoints": {
            "/check": "POST - Check plagiarism between two text files"
        }
    })

@app.route("/check", methods=["POST"])
def check_plagiarism():
    """Main endpoint to check plagiarism between two text files."""
    try:
        if model is None:
            return jsonify({"error": "Model not loaded. Please train the model first."}), 500
        
        # Check if files are provided
        if 'original' not in request.files or 'submission' not in request.files:
            return jsonify({"error": "Both 'original' and 'submission' files are required"}), 400
        
        file1 = request.files['original']
        file2 = request.files['submission']
        
        # Check if files are not empty
        if file1.filename == '' or file2.filename == '':
            return jsonify({"error": "Both files must be selected"}), 400
        
        # Read file contents
        text1 = file1.read().decode("utf-8")
        text2 = file2.read().decode("utf-8")
        
        # Calculate similarity
        similarity = calculate_cosine_similarity(text1, text2)
        
        # Predict plagiarism
        prediction = model.predict([[similarity]])[0]
        probability = model.predict_proba([[similarity]])[0][1]
        
        # Get highlighted text
        highlight1, highlight2 = highlight_matching_text(text1, text2)
        
        # Prepare response
        response = {
            "similarity_score": round(float(similarity), 4),
            "plagiarized": bool(prediction),
            "probability": round(float(probability), 4),
            "highlighted_original": highlight1,
            "highlighted_submission": highlight2,
            "original_text": text1,
            "submission_text": text2
        }
        
        return jsonify(response)
    
    except Exception as e:
        return jsonify({"error": f"An error occurred: {str(e)}"}), 500

@app.route("/test", methods=["POST"])
def test_with_text():
    """Test endpoint that accepts plain text instead of files."""
    try:
        if model is None:
            return jsonify({"error": "Model not loaded. Please train the model first."}), 500
        
        data = request.get_json()
        if not data or 'original' not in data or 'submission' not in data:
            return jsonify({"error": "Both 'original' and 'submission' text are required"}), 400
        
        text1 = data['original']
        text2 = data['submission']
        
        # Calculate similarity
        similarity = calculate_cosine_similarity(text1, text2)
        
        # Predict plagiarism
        prediction = model.predict([[similarity]])[0]
        probability = model.predict_proba([[similarity]])[0][1]
        
        # Get highlighted text
        highlight1, highlight2 = highlight_matching_text(text1, text2)
        
        response = {
            "similarity_score": round(float(similarity), 4),
            "plagiarized": bool(prediction),
            "probability": round(float(probability), 4),
            "highlighted_original": highlight1,
            "highlighted_submission": highlight2
        }
        
        return jsonify(response)
    
    except Exception as e:
        return jsonify({"error": f"An error occurred: {str(e)}"}), 500

if __name__ == "__main__":
    print("Starting Flask API server...")
    print("API will be available at: http://localhost:5000")
    print("Endpoints:")
    print("  GET  / - Health check")
    print("  POST /check - Check plagiarism with file upload")
    print("  POST /test - Test with JSON text input")
    app.run(debug=True, port=5000, host='0.0.0.0')