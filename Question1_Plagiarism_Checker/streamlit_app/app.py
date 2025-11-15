import streamlit as st
import requests
import time

# Configure page
st.set_page_config(
    page_title="Plagiarism Checker",
    page_icon="📄",
    layout="wide"
)

# Title and description
st.title("📄 Plagiarism Checker with ML")
st.markdown("Upload original and submitted text files to check for plagiarism using Machine Learning and Cosine Similarity.")

# API endpoint
API_URL = "http://localhost:5000/check"

# Create two columns for file upload
col1, col2 = st.columns(2)

with col1:
    st.subheader("📋 Original File")
    original_file = st.file_uploader("Upload Original File", type=["txt"], key="original")
    
with col2:
    st.subheader("📄 Submission File")
    submission_file = st.file_uploader("Upload Submission File", type=["txt"], key="submission")

# Display file contents if uploaded
if original_file:
    with col1:
        with st.expander("View Original File Content"):
            original_content = original_file.read().decode("utf-8")
            st.text_area("", original_content, height=200, disabled=True, key="orig_content")
            original_file.seek(0)  # Reset file pointer

if submission_file:
    with col2:
        with st.expander("View Submission File Content"):
            submission_content = submission_file.read().decode("utf-8")
            st.text_area("", submission_content, height=200, disabled=True, key="sub_content")
            submission_file.seek(0)  # Reset file pointer

# Check plagiarism button
if st.button("🔍 Check Plagiarism", type="primary", use_container_width=True):
    if original_file and submission_file:
        with st.spinner("Analyzing documents for plagiarism..."):
            try:
                # Prepare files for API request
                files = {
                    "original": original_file,
                    "submission": submission_file
                }
                
                # Make API request
                response = requests.post(API_URL, files=files, timeout=30)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    # Display results
                    st.success("✅ Analysis Complete!")
                    
                    # Metrics in columns
                    metric_col1, metric_col2, metric_col3 = st.columns(3)
                    
                    with metric_col1:
                        similarity_percent = data['similarity_score'] * 100
                        st.metric(
                            "Cosine Similarity", 
                            f"{similarity_percent:.2f}%",
                            delta=f"{similarity_percent - 50:.1f}% from baseline" if similarity_percent != 50 else None
                        )
                    
                    with metric_col2:
                        prob_percent = data['probability'] * 100
                        st.metric(
                            "Plagiarism Probability", 
                            f"{prob_percent:.2f}%",
                            delta=f"{'High' if prob_percent > 70 else 'Medium' if prob_percent > 30 else 'Low'} Risk"
                        )
                    
                    with metric_col3:
                        if data["plagiarized"]:
                            st.error("🔴 **PLAGIARISM DETECTED**")
                        else:
                            st.success("🟢 **NO PLAGIARISM**")
                    
                    # Detailed Analysis
                    st.markdown("---")
                    st.subheader("📊 Detailed Analysis")
                    
                    # Create tabs for different views
                    tab1, tab2, tab3 = st.tabs(["🔍 Highlighted Comparison", "📈 Analysis Details", "📝 Raw Text"])
                    
                    with tab1:
                        st.markdown("### 🔍 Highlighted Matching Text")
                        st.markdown("*Yellow highlights show matching segments between documents*")
                        
                        # Original with highlights
                        st.markdown("**📋 Original Document (with highlights):**")
                        st.markdown(
                            f"<div style='background-color:#f9f9f9;padding:15px;border-radius:8px;border-left:4px solid #007acc;'>{data['highlighted_original']}</div>", 
                            unsafe_allow_html=True
                        )
                        
                        st.markdown("")  # Add spacing
                        
                        # Submission with highlights
                        st.markdown("**📄 Submission Document (with highlights):**")
                        st.markdown(
                            f"<div style='background-color:#f0f0f0;padding:15px;border-radius:8px;border-left:4px solid #ff6b6b;'>{data['highlighted_submission']}</div>", 
                            unsafe_allow_html=True
                        )
                    
                    with tab2:
                        st.markdown("### 📈 Technical Analysis")
                        
                        analysis_col1, analysis_col2 = st.columns(2)
                        
                        with analysis_col1:
                            st.markdown("**Similarity Metrics:**")
                            st.write(f"• Cosine Similarity Score: `{data['similarity_score']:.4f}`")
                            st.write(f"• ML Model Prediction: `{'Plagiarized' if data['plagiarized'] else 'Original'}`")
                            st.write(f"• Confidence Level: `{data['probability']:.4f}`")
                            
                        with analysis_col2:
                            st.markdown("**Document Statistics:**")
                            original_words = len(data.get('original_text', '').split())
                            submission_words = len(data.get('submission_text', '').split())
                            st.write(f"• Original Document: `{original_words} words`")
                            st.write(f"• Submission Document: `{submission_words} words`")
                            st.write(f"• Length Ratio: `{submission_words/original_words:.2f}`" if original_words > 0 else "• Length Ratio: N/A")
                        
                        # Interpretation
                        st.markdown("**🧠 Interpretation:**")
                        if data['similarity_score'] > 0.8:
                            st.warning("Very high similarity detected. The documents are likely copies or heavily based on each other.")
                        elif data['similarity_score'] > 0.5:
                            st.info("Moderate similarity detected. Some content overlap exists.")
                        else:
                            st.success("Low similarity. Documents appear to be largely original.")
                    
                    with tab3:
                        raw_col1, raw_col2 = st.columns(2)
                        
                        with raw_col1:
                            st.markdown("**Original Text:**")
                            st.text_area("", data.get('original_text', ''), height=300, disabled=True, key="raw_orig")
                        
                        with raw_col2:
                            st.markdown("**Submission Text:**")
                            st.text_area("", data.get('submission_text', ''), height=300, disabled=True, key="raw_sub")
                    
                else:
                    st.error(f"❌ API Error: {response.status_code}")
                    if response.text:
                        st.code(response.text)
                        
            except requests.exceptions.ConnectionError:
                st.error("❌ **Connection Error**: Cannot connect to the Flask API server.")
                st.info("💡 **Solution**: Make sure the Flask API is running on `http://localhost:5000`")
                st.code("cd flask_api\npython app.py", language="bash")
                
            except requests.exceptions.Timeout:
                st.error("❌ **Timeout Error**: The API request took too long.")
                
            except Exception as e:
                st.error(f"❌ **Unexpected Error**: {str(e)}")
    else:
        st.warning("⚠️ Please upload both files before checking for plagiarism.")

# Sidebar with instructions
with st.sidebar:
    st.markdown("## 📖 Instructions")
    st.markdown("""
    1. **Upload Files**: Select both original and submission text files
    2. **Click Check**: Press the 'Check Plagiarism' button
    3. **Review Results**: Analyze the similarity score and highlighted matches
    4. **Interpret**: Use the detailed analysis for understanding
    """)
    
    st.markdown("## ⚙️ Technical Info")
    st.markdown("""
    - **Algorithm**: TF-IDF + Cosine Similarity
    - **ML Model**: Logistic Regression
    - **Highlighting**: Python difflib
    - **API**: Flask Backend
    """)
    
    st.markdown("## 🎯 Similarity Guide")
    st.markdown("""
    - **80-100%**: Very High (Likely plagiarized)
    - **50-80%**: Moderate (Possible plagiarism)
    - **0-50%**: Low (Likely original)
    """)

# Footer
st.markdown("---")
st.markdown("*Built with Streamlit, Flask, and scikit-learn • API Assignment - BITS Pilani*")