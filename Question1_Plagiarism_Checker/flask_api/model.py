import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import joblib
import os

def train_model():
    """Train the plagiarism detection model."""
    # Check if dataset exists
    if not os.path.exists("plagiarism_dataset.csv"):
        print("Dataset not found. Please run data_prep.py first.")
        return
    
    # Load data
    df = pd.read_csv("plagiarism_dataset.csv")
    print(f"Loaded dataset with {len(df)} samples")
    
    # Prepare features and labels
    X = df[['Similarity']]
    y = df['Label']
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Train model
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

if __name__ == "__main__":
    train_model()