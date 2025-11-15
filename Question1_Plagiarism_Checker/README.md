# Plagiarism Checker - Question 1

This project implements a comprehensive plagiarism detection system using Machine Learning, Cosine Similarity, and text highlighting.

## 🏗️ Architecture

- **Flask API**: Backend service for plagiarism detection
- **Streamlit App**: Interactive web interface
- **ML Model**: Logistic Regression for binary classification
- **Text Processing**: TF-IDF vectorization and cosine similarity
- **Highlighting**: Visual matching segment identification

## 📦 Installation

1. **Install Dependencies**:
```bash
pip install -r requirements.txt
```

2. **Prepare Training Data**:
```bash
cd flask_api
python data_prep.py
```

3. **Train ML Model**:
```bash
python model.py
```

## 🚀 Running the Application

### Step 1: Start Flask API
```bash
cd flask_api
python app.py
```
The API will be available at: `http://localhost:5000`

### Step 2: Start Streamlit App
```bash
cd streamlit_app
streamlit run app.py
```
The web interface will open in your browser.

## 🔍 API Endpoints

- `GET /` - Health check
- `POST /check` - Check plagiarism with file upload
- `POST /test` - Test with JSON text input

## 🎯 Features

1. **File Upload**: Support for .txt files
2. **Similarity Scoring**: TF-IDF + Cosine similarity
3. **ML Classification**: Binary plagiarism detection
4. **Text Highlighting**: Visual matching segments
5. **Detailed Analysis**: Metrics and interpretation
6. **Real-time Results**: Interactive web interface

## 📊 Model Performance

The trained model uses:
- **Algorithm**: Logistic Regression
- **Features**: Cosine similarity scores
- **Training Data**: 16 text pairs (plagiarized and original)
- **Accuracy**: Evaluated on test set

## 🧪 Testing

Use the sample files in `sample_data/` to test the system:
- `original.txt` - Original document
- `submission.txt` - Similar document for testing

## 💡 Technical Details

- **TF-IDF Vectorization**: Converts text to numerical features
- **Cosine Similarity**: Measures document similarity (0-1 scale)
- **difflib**: Identifies and highlights matching text segments
- **Threshold-based Classification**: ML model predicts plagiarism probability