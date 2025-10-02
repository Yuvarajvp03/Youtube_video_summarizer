🎥 YouTube Video Summarizer using NLP

The YouTube Video Summarizer is a web application that extracts and summarizes the content of any YouTube video using Natural Language Processing (NLP). It helps users quickly understand long videos without watching the full content.

🚀 Features

✅ Paste YouTube URL and get summaries
✅ Extracts audio/transcript automatically
✅ Generates short, crisp text summaries
✅ Supports multiple summary lengths
✅ User-friendly UI (HTML, CSS, JavaScript)
✅ Flask backend with NLP pipeline
✅ Option to download or copy summarized text

🛠️ Tech Stack

Frontend:

HTML

CSS

JavaScript

Backend:

Python

Flask

NLP:

Transformers / NLTK

📂 Project Structure
youtube-video-summarizer/
│
├─ app.py                # Flask backend
├─ requirements.txt      # Dependencies
├─ README.md             # Project documentation
│
├─ templates/
│   └─ index.html        # Frontend page
│
├─ static/
│   ├─ css/
│   │   └─ style.css
│   └─ js/
│       └─ script.js
│
└─ summarizer/
    ├─ transcript_extractor.py
    ├─ nlp_model.py
    └─ utils.py
