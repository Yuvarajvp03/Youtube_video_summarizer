
from youtube_transcript_api import YouTubeTranscriptApi
from nltk.tokenize import sent_tokenize
from transformers import pipeline
import nltk
from googletrans import Translator
from pytube import YouTube
from datetime import datetime

nltk.download('punkt')

class YouTubeSummarizer:
    def __init__(self):
        self.summarizer = pipeline("summarization", model="facebook/bart-large-cnn")
        self.translator = Translator()
    
    def get_transcript(self, video_id):
        try:
            transcript = YouTubeTranscriptApi.get_transcript(video_id)
            return [t for t in transcript if t['text'].strip()], " ".join([t['text'] for t in transcript if t['text'].strip()])
        except Exception as e:
            print(f"Error getting transcript: {e}")
            return None, None
    
    def summarize(self, text, length="medium"):
        length_settings = {
            "short": {"max_length": 100, "min_length": 30},
            "medium": {"max_length": 150, "min_length": 50},
            "long": {"max_length": 300, "min_length": 100}
        }
        params = length_settings.get(length, length_settings["medium"])
        
        chunks = [text[i:i+1024] for i in range(0, len(text), 1024)]
        summaries = []
        for chunk in chunks:
            summary = self.summarizer(chunk, max_length=params["max_length"], 
                                    min_length=params["min_length"], do_sample=False)
            summaries.append(summary[0]['summary_text'])
        return " ".join(summaries)
    
    def translate_text(self, text, target_lang="en"):
        try:
            return self.translator.translate(text, dest=target_lang).text
        except:
            return text
    
    def get_video_id(self, url):
        if 'youtube.com' in url:
            if 'v=' in url:
                return url.split('v=')[1].split('&')[0]
        elif 'youtu.be' in url:
            return url.split('/')[-1]
        return None
    
    def extract_chapters(self, video_id):
        try:
            yt = YouTube(f"https://youtu.be/{video_id}")
            chapters = []
            for chapter in yt.vid_info.get('playerOverlays', {}).get('playerOverlayRenderer', {})\
                                   .get('decoratedPlayerBarRenderer', {})\
                                   .get('decoratedPlayerBarRenderer', {})\
                                   .get('playerBar', {})\
                                   .get('chapteredPlayerBarRenderer', {})\
                                   .get('chapters', []):
                title = chapter.get('chapterRenderer', {}).get('title', {}).get('simpleText', '')
                start_time = chapter.get('chapterRenderer', {}).get('timeRangeStartMillis', 0) / 1000
                chapters.append({'title': title, 'start_time': start_time})
            return chapters
        except Exception as e:
            print(f"Error extracting chapters: {e}")
            return []
    
    def chapter_summaries(self, transcript_with_time, chapters, length="medium", target_lang="en"):
        if not chapters:
            return []
        
        # Add end times to chapters
        for i in range(len(chapters)):
            if i < len(chapters) - 1:
                chapters[i]['end_time'] = chapters[i+1]['start_time']
            else:
                chapters[i]['end_time'] = float('inf')
        
        results = []
        for chapter in chapters:
            chapter_text = " ".join(
                [t['text'] for t in transcript_with_time 
                 if chapter['start_time'] <= t['start'] <= chapter['end_time']]
            )
            if chapter_text:
                summary = self.summarize(chapter_text, length)
                if target_lang != 'en':
                    summary = self.translate_text(summary, target_lang)
                results.append({
                    'title': chapter['title'],
                    'summary': summary,
                    'start_time': chapter['start_time']
                })
        return results