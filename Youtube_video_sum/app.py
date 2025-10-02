from flask import Flask, render_template, request, jsonify
from summarizer import YouTubeSummarizer
import json
from datetime import datetime
import os
from datetime import datetime

app = Flask(__name__)
summarizer = YouTubeSummarizer()

def datetimeformat(value, format='%Y-%m-%d %H:%M'):
    if isinstance(value, str):
        try:
            value = datetime.fromisoformat(value)
        except ValueError:
            return value
    return value.strftime(format)

# Then create your app
app = Flask(__name__)
app.jinja_env.filters['datetimeformat'] = datetimeformat

# Simple file-based history storage
HISTORY_FILE = 'summary_history.json'

def save_to_history(entry):
    history = []
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, 'r') as f:
            history = json.load(f)
    history.insert(0, entry)
    with open(HISTORY_FILE, 'w') as f:
        json.dump(history[:50], f)  # Keep last 50 entries

def get_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, 'r') as f:
            return json.load(f)
    return []

@app.route('/')
def index():
    return render_template('index.html', history=get_history())

@app.route('/summarize', methods=['POST'])
def summarize():
    data = request.get_json()
    video_url = data['url']
    length = data.get('length', 'medium')
    language = data.get('language', 'en')
    
    video_id = summarizer.get_video_id(video_url)
    if not video_id:
        return jsonify({'error': 'Invalid YouTube URL'}), 400
    
    transcript_with_time, full_transcript = summarizer.get_transcript(video_id)
    if not full_transcript:
        return jsonify({'error': 'Could not fetch transcript or captions disabled'}), 400
    
    # Get main summary
    summary = summarizer.summarize(full_transcript, length)
    if language != 'en':
        summary = summarizer.translate_text(summary, language)
    
    # Get chapter summaries
    chapters = summarizer.extract_chapters(video_id)
    chapter_summaries = summarizer.chapter_summaries(
        transcript_with_time, chapters, length, language
    ) if chapters else []
    
    # Save to history
    history_entry = {
        'url': video_url,
        'summary': summary,
        'date': datetime.now().isoformat(),
        'language': language,
        'length': length
    }
    save_to_history(history_entry)
    
    return jsonify({
        'summary': summary,
        'chapters': chapter_summaries,
        'transcript': full_transcript,
        'language': language,
        'length': length
    })

@app.route('/history', methods=['GET'])
def history():
    return jsonify(get_history())

if __name__ == '__main__':
    app.run(debug=True)