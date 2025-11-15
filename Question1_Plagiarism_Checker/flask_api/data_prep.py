import pandas as pd
from utils import calculate_cosine_similarity

# Simulated training data for plagiarism detection
data = [
    ("This is the original sentence.", "This is the original sentence.", 1),
    ("The sky is blue and beautiful.", "The sky is blue and beautiful.", 1),
    ("Machine learning is fascinating and powerful.", "Machine learning is fascinating.", 1),
    ("Python is a great programming language.", "Python is an excellent programming language.", 1),
    ("Data science involves statistics and programming.", "Data science requires statistical knowledge.", 1),
    ("The quick brown fox jumps over the lazy dog.", "The quick brown fox jumps over the lazy dog.", 1),
    ("Artificial intelligence is transforming industries.", "AI is changing how we work.", 1),
    ("Climate change is a global challenge.", "Global warming affects everyone.", 1),
    ("Machine learning is fun.", "I like pizza very much.", 0),
    ("Python is a great language.", "I use Java for backend development.", 0),
    ("The weather is nice today.", "Apples are very tasty fruits.", 0),
    ("Database management is important.", "Cooking is my favorite hobby.", 0),
    ("Software engineering requires planning.", "Music brings joy to life.", 0),
    ("Web development uses HTML and CSS.", "Sports keep us physically fit.", 0),
    ("Cybersecurity protects digital assets.", "Gardening is very relaxing.", 0),
    ("Cloud computing offers scalability.", "Reading books expands knowledge.", 0),
]

# Compute similarity and prepare dataset
rows = []
for original, submission, label in data:
    sim = calculate_cosine_similarity(original, submission)
    rows.append([original, submission, sim, label])

df = pd.DataFrame(rows, columns=["Original", "Submission", "Similarity", "Label"])
df.to_csv("plagiarism_dataset.csv", index=False)
print("Training dataset created successfully!")
print(f"Dataset shape: {df.shape}")
print(f"Plagiarized samples: {df['Label'].sum()}")
print(f"Non-plagiarized samples: {len(df) - df['Label'].sum()}")