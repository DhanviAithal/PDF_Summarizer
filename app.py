import streamlit as st
from transformers import pipeline
import PyPDF2
import time

# Load model once (cached for speed)
@st.cache_resource
def load_summarizer():
    return pipeline("summarization", model="facebook/bart-large-cnn")

summarizer = load_summarizer()

# Extract text from PDF
def extract_text_from_pdf(file):
    pdf_reader = PyPDF2.PdfReader(file)
    text = ""
    for page in pdf_reader.pages:
        text += page.extract_text() + "\n"
    return text

# Streamlit UI
st.set_page_config(page_title="Alice Summarizer", page_icon="🫖", layout="wide")

# 🫖 Alice in Wonderland CSS
st.markdown("""
    <style>
        body {
            background: linear-gradient(180deg, #f8f6ff, #ffeef6, #e0f7fa);
        }
        .stApp {
            color: #2c2c2c;
            font-family: "Georgia", serif;
        }
        h1, h2, h3, h4 {
            font-family: "Cursive", "Georgia", serif;
            color: #5c3c92 !important;
            text-shadow: 1px 1px #e6b7d2;
        }
        .stTextArea textarea {
            background-color: #fffdf9;
            border: 3px dashed #e6b7d2;
            border-radius: 18px;
            color: #2c2c2c;
            font-family: "Georgia", serif;
        }
        .stButton button {
            background: linear-gradient(90deg, #f06292, #ba68c8);
            color: white;
            font-weight: bold;
            border-radius: 18px;
            padding: 12px 24px;
            border: 2px solid #4a148c;
            font-family: "Cursive", "Georgia", serif;
        }
        .stButton button:hover {
            background: linear-gradient(90deg, #ab47bc, #ec407a);
        }
        .stDownloadButton button {
            background: linear-gradient(90deg, #81d4fa, #9575cd);
            color: white;
            font-weight: bold;
            border-radius: 18px;
            padding: 12px 24px;
            border: 2px solid #283593;
            font-family: "Cursive", "Georgia", serif;
        }
        .stDownloadButton button:hover {
            background: linear-gradient(90deg, #64b5f6, #7e57c2);
        }
        .summary-box {
            background: #fff8e1;
            border: 3px solid #ba68c8;
            padding: 20px;
            border-radius: 18px;
            font-size: 16px;
            box-shadow: 4px 4px #f48fb1;
        }
    </style>
""", unsafe_allow_html=True)

# Title
st.markdown("<h1 style='text-align:center;'>🫖 Alice in Wonderland Summarizer 🐇</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center; color:#6b4c9a;'>Fall down the rabbit hole, upload your PDF, and let the magic create a storybook summary. ✨</p>", unsafe_allow_html=True)

# Upload + word length slider just below
uploaded_file = st.file_uploader("📂 Choose your Wonderland PDF", type=["pdf"])
summary_length = st.slider("🎩 Pick summary length (words):", min_value=50, max_value=500, value=150, step=10)

if uploaded_file is not None:
    text = extract_text_from_pdf(uploaded_file)

    # Tabs for neat organization
    tab1, tab2 = st.tabs(["📖 Transcript Preview", "✨ Wonderland Summary"])

    with tab1:
        st.text_area("Extracted Text (first 2000 chars)", text[:2000] + "...", height=250)

    with tab2:
        if st.button("🎩 Drink Me – Summarize"):
            if len(text.strip()) > 0:
                max_chunk = 1000
                chunks = [text[i:i+max_chunk] for i in range(0, len(text), max_chunk)]

                progress = st.progress(0)
                status_text = st.empty()

                summary = []
                for i, chunk in enumerate(chunks):
                    status_text.text(f"Summarizing page {i+1}/{len(chunks)} down the rabbit hole… 🐇")
                    out = summarizer(
                        chunk,
                        max_length=int(summary_length * 1.2),
                        min_length=int(summary_length * 0.5),
                        do_sample=False
                    )
                    summary.append(out[0]['summary_text'])
                    progress.progress((i+1) / len(chunks))
                    time.sleep(0.1)

                final_summary = " ".join(summary)
                st.success("✨ Your Wonderland summary is here!")

                st.markdown(
                    f"<div class='summary-box'><h4>📜 Final Storybook Summary:</h4><p>{final_summary}</p></div>",
                    unsafe_allow_html=True
                )

                # Download button
                st.download_button(
                    label="🪄 Save the Magic (Download)",
                    data=final_summary,
                    file_name="wonderland_summary.txt",
                    mime="text/plain"
                )

                progress.empty()
                status_text.empty()
            else:
                st.warning("⚠️ No words from Wonderland found in the PDF.")
