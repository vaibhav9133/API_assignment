# Question 1: Technical Implementation Guide

## Quick Start Guide

### 1. **Setup & Installation**
```bash
# Navigate to project directory
cd "Question1_Plagiarism_Checker"

# Create virtual environment
python -m venv .venv
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt
```

### 2. **Train the Model**
```bash
# Prepare training data
python flask_api/data_prep.py

# Train the ML model
python flask_api/model.py
```

### 3. **Run the Application**

#### Option A: Flask API Server
```bash
python flask_api/app.py
# Server starts at http://localhost:5000
```

#### Option B: Streamlit Web Interface
```bash
streamlit run streamlit_app/app.py
# Interface opens at http://localhost:8501
```

## Code Walkthrough

### 1. **Core Similarity Function** (`utils.py`)
```python
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def calculate_cosine_similarity(text1, text2):
    """
    Calculate cosine similarity between two texts using TF-IDF.
    
    Args:
        text1 (str): First text
        text2 (str): Second text
        
    Returns:
        float: Similarity score between 0 and 1
    """
    # Create TF-IDF vectorizer
    vectorizer = TfidfVectorizer(
        stop_words='english',  # Remove common English words
        lowercase=True,        # Convert to lowercase
        ngram_range=(1, 2)     # Use both unigrams and bigrams
    )
    
    # Transform texts to TF-IDF vectors
    tfidf_matrix = vectorizer.fit_transform([text1, text2])
    
    # Calculate cosine similarity
    similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])
    
    return similarity[0][0]
```

### 2. **Text Highlighting** (`utils.py`)
```python
from difflib import SequenceMatcher

def highlight_matching_text(text1, text2):
    """
    Highlight matching portions in both texts.
    
    Returns:
        tuple: (highlighted_text1, highlighted_text2)
    """
    # Split texts into words
    words1 = text1.split()
    words2 = text2.split()
    
    # Find matching blocks
    matcher = SequenceMatcher(None, words1, words2)
    matches = matcher.get_matching_blocks()
    
    # Apply highlighting
    highlighted1 = ""
    highlighted2 = ""
    
    last_i, last_j = 0, 0
    
    for match in matches:
        if match.size > 0:  # Ignore zero-length matches
            # Add unmatched text before this match
            highlighted1 += " ".join(words1[last_i:match.a])
            highlighted2 += " ".join(words2[last_j:match.b])
            
            # Add matched text with highlighting
            matched_text1 = " ".join(words1[match.a:match.a + match.size])
            matched_text2 = " ".join(words2[match.b:match.b + match.size])
            
            if matched_text1:
                highlighted1 += f"<mark style='background-color: yellow; padding: 2px;'>{matched_text1}</mark>"
                highlighted2 += f"<mark style='background-color: yellow; padding: 2px;'>{matched_text2}</mark>"
            
            last_i = match.a + match.size
            last_j = match.b + match.size
    
    # Add remaining unmatched text
    highlighted1 += " ".join(words1[last_i:])
    highlighted2 += " ".join(words2[last_j:])
    
    return highlighted1.strip(), highlighted2.strip()
```

### 3. **Dataset Preparation** (`data_prep.py`)
```python
import pandas as pd
import numpy as np
from utils import calculate_cosine_similarity

def create_training_dataset():
    """Create synthetic training dataset for plagiarism detection."""
    
    # Sample text pairs for training
    data = [
        # Plagiarized examples (high similarity)
        ("The quick brown fox jumps over the lazy dog", 
         "A quick brown fox leaps over the lazy dog", 1),
        ("Python is a powerful programming language", 
         "Python is a robust programming language", 1),
        ("Machine learning algorithms can detect patterns", 
         "ML algorithms are capable of detecting patterns", 1),
        ("Data science involves analyzing large datasets", 
         "Data science includes analysis of big data", 1),
        
        # Original examples (low similarity)
        ("The weather is sunny today", 
         "I love reading books", 0),
        ("Cats are independent animals", 
         "Mathematics is challenging subject", 0),
        ("Music helps people relax", 
         "Technology advances rapidly", 0),
        ("Cooking requires practice and patience", 
         "Space exploration fascinates scientists", 0),
    ]
    
    # Calculate similarities and prepare dataset
    dataset = []
    for text1, text2, label in data:
        similarity = calculate_cosine_similarity(text1, text2)
        dataset.append({
            'text1': text1,
            'text2': text2,
            'similarity': similarity,
            'label': label
        })
    
    # Save to CSV
    df = pd.DataFrame(dataset)
    df.to_csv('plagiarism_dataset.csv', index=False)
    
    print(f"Training dataset created successfully!")
    print(f"Dataset shape: {df.shape}")
    print(f"Plagiarized samples: {sum(df['label'])}")
    print(f"Non-plagiarized samples: {len(df) - sum(df['label'])}")
    
    return df
```

### 4. **Model Training** (`model.py`)
```python
import pandas as pd
import joblib
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score

def train_plagiarism_model():
    """Train the plagiarism detection model."""
    
    # Load dataset
    df = pd.read_csv('plagiarism_dataset.csv')
    print(f"Loaded dataset with {len(df)} samples")
    
    # Prepare features and labels
    X = df['similarity'].values.reshape(-1, 1)  # Similarity scores as features
    y = df['label'].values  # Binary labels (0=original, 1=plagiarized)
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )
    
    # Train logistic regression model
    model = LogisticRegression(random_state=42)
    model.fit(X_train, y_train)
    
    # Evaluate model
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    
    print(f"Model Accuracy: {accuracy:.2f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))
    
    # Save model
    joblib.dump(model, 'plagiarism_model.pkl')
    print("Model saved as 'plagiarism_model.pkl'")
    
    return model
```

### 5. **Flask API Implementation** (`app.py`)
```python
from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import os
from utils import calculate_cosine_similarity, highlight_matching_text

app = Flask(__name__)
CORS(app)

# Load trained model
MODEL_PATH = 'plagiarism_model.pkl'
model = None

try:
    if os.path.exists(MODEL_PATH):
        model = joblib.load(MODEL_PATH)
        print("Model loaded successfully!")
    else:
        print("Model not found. Please run model.py to train the model first.")
except Exception as e:
    print(f"Error loading model: {e}")

@app.route("/", methods=["GET"])
def health_check():
    """Health check endpoint."""
    return jsonify({
        "status": "API is running",
        "endpoints": {
            "/check": "POST - Check plagiarism between two text files"
        }
    })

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
        
        # Prepare response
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
    
    app.run(host='0.0.0.0', port=5000, debug=True)
```

## API Testing Examples

### 1. **Using cURL**
```bash
# Health check
curl -X GET http://localhost:5000/

# Test plagiarism detection
curl -X POST http://localhost:5000/test \
  -H "Content-Type: application/json" \
  -d '{
    "original": "The quick brown fox jumps over the lazy dog",
    "submission": "A quick brown fox leaps over the lazy dog"
  }'
```

### 2. **Using PowerShell**
```powershell
# Health check
Invoke-RestMethod -Uri "http://localhost:5000/" -Method GET

# Test plagiarism detection
$body = @{
    original = "The quick brown fox jumps over the lazy dog"
    submission = "A quick brown fox leaps over the lazy dog"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:5000/test" -Method POST -Headers @{"Content-Type"="application/json"} -Body $body
```

### 3. **Using Python requests**
```python
import requests
import json

# Health check
response = requests.get('http://localhost:5000/')
print(response.json())

# Test plagiarism detection
data = {
    "original": "The quick brown fox jumps over the lazy dog",
    "submission": "A quick brown fox leaps over the lazy dog"
}

response = requests.post(
    'http://localhost:5000/test',
    headers={'Content-Type': 'application/json'},
    data=json.dumps(data)
)

result = response.json()
print(f"Similarity: {result['similarity_score']}")
print(f"Plagiarized: {result['plagiarized']}")
print(f"Probability: {result['probability']}")
```

## Performance Optimization Tips

### 1. **Text Preprocessing**
```python
import re
import string

def preprocess_text(text):
    """Clean and preprocess text for better similarity calculation."""
    # Convert to lowercase
    text = text.lower()
    
    # Remove punctuation
    text = text.translate(str.maketrans('', '', string.punctuation))
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    return text
```

### 2. **Caching for Performance**
```python
from functools import lru_cache

@lru_cache(maxsize=1000)
def cached_similarity(text1_hash, text2_hash, text1, text2):
    """Cache similarity calculations for repeated requests."""
    return calculate_cosine_similarity(text1, text2)
```

### 3. **Async Processing**
```python
import asyncio
from concurrent.futures import ThreadPoolExecutor

async def process_multiple_files(file_pairs):
    """Process multiple file comparisons concurrently."""
    loop = asyncio.get_event_loop()
    
    with ThreadPoolExecutor() as executor:
        tasks = [
            loop.run_in_executor(
                executor, 
                calculate_cosine_similarity, 
                pair[0], 
                pair[1]
            )
            for pair in file_pairs
        ]
        
        results = await asyncio.gather(*tasks)
        return results
```

## Troubleshooting Guide

### Common Issues & Solutions

1. **Model Not Found Error**
   ```bash
   # Solution: Train the model first
   python flask_api/model.py
   ```

2. **Import Errors**
   ```bash
   # Solution: Install dependencies
   pip install -r requirements.txt
   ```

3. **Port Already in Use**
   ```python
   # Solution: Change port in app.py
   app.run(host='0.0.0.0', port=5001, debug=True)
   ```

4. **Memory Issues with Large Files**
   ```python
   # Solution: Add file size limits
   app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max
   ```

This implementation provides a solid foundation for plagiarism detection with room for enhancement and scaling as needed.