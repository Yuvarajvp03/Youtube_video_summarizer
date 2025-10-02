document.addEventListener('DOMContentLoaded', function() {
    const summarizeBtn = document.getElementById('summarize-btn');
    const videoUrlInput = document.getElementById('video-url');
    const loadingDiv = document.getElementById('loading');
    const resultsDiv = document.getElementById('results');
    const summaryDiv = document.getElementById('summary');
    const chaptersDiv = document.getElementById('chapters');
    const transcriptDiv = document.getElementById('transcript');
    const toggleTranscriptBtn = document.getElementById('toggle-transcript');
    const errorDiv = document.getElementById('error');
    const lengthSelect = document.getElementById('length-select');
    const languageSelect = document.getElementById('language-select');
    const historyContainer = document.getElementById('history-container');
    
    let showTranscript = false;
    
    // Load history items
    function loadHistory() {
        fetch('/history')
            .then(response => response.json())
            .then(history => {
                historyContainer.innerHTML = history.map(item => {
                    const date = new Date(item.date);
                    return `
                        <div class="history-item">
                            <a href="${item.url}" target="_blank" class="history-url">
                                ${item.url.substring(0, 50)}${item.url.length > 50 ? '...' : ''}
                            </a>
                            <div class="history-meta">
                                <span class="history-date">
                                    ${date.toLocaleDateString()} ${date.toLocaleTimeString()}
                                </span>
                                <span class="history-language">${item.language.toUpperCase()}</span>
                                <span class="history-length">
                                    ${item.length.charAt(0).toUpperCase() + item.length.slice(1)}
                                </span>
                            </div>
                            <button class="load-history" data-url="${item.url}">Load</button>
                        </div>
                    `;
                }).join('');
                
                // Add event listeners to load buttons
                document.querySelectorAll('.load-history').forEach(button => {
                    button.addEventListener('click', function() {
                        videoUrlInput.value = this.getAttribute('data-url');
                        summarizeVideo();
                    });
                });
            })
            .catch(error => {
                console.error('Error loading history:', error);
            });
    }
    
    // Format time (seconds to MM:SS)
    function formatTime(seconds) {
        const mins = Math.floor(seconds / 60);
        const secs = Math.floor(seconds % 60);
        return `${mins}:${secs < 10 ? '0' : ''}${secs}`;
    }
    
    // Display chapter summaries
    function displayChapterSummaries(chapters) {
        if (!chapters || chapters.length === 0) return;
        
        chaptersDiv.innerHTML = '<h2>Chapter Summaries</h2>';
        
        chapters.forEach(chapter => {
            const chapterDiv = document.createElement('div');
            chapterDiv.className = 'chapter';
            chapterDiv.innerHTML = `
                <h3>${chapter.title}</h3>
                <div class="chapter-time">Starts at ${formatTime(chapter.start_time)}</div>
                <p>${chapter.summary}</p>
            `;
            chaptersDiv.appendChild(chapterDiv);
        });
    }
    
    // Toggle transcript visibility
    function toggleTranscript() {
        showTranscript = !showTranscript;
        transcriptDiv.style.display = showTranscript ? 'block' : 'none';
        toggleTranscriptBtn.textContent = showTranscript ? 'Hide Transcript' : 'Show Full Transcript';
    }
    
    // Show error message
    function showError(message) {
        errorDiv.textContent = message;
        errorDiv.style.display = 'block';
        setTimeout(() => {
            errorDiv.style.display = 'none';
        }, 5000);
    }
    
    // Main summarize function
    function summarizeVideo() {
        const videoUrl = videoUrlInput.value.trim();
        const length = lengthSelect.value;
        const language = languageSelect.value;
        
        if (!videoUrl) {
            showError('Please enter a YouTube video URL');
            return;
        }
        
        // Reset UI
        errorDiv.style.display = 'none';
        resultsDiv.style.display = 'none';
        chaptersDiv.innerHTML = '';
        loadingDiv.style.display = 'block';
        
        fetch('/summarize', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ 
                url: videoUrl,
                length: length,
                language: language
            }),
        })
        .then(response => {
            if (!response.ok) {
                return response.json().then(err => { throw err; });
            }
            return response.json();
        })
        .then(data => {
            loadingDiv.style.display = 'none';
            
            if (data.error) {
                showError(data.error);
                return;
            }
            
            summaryDiv.textContent = data.summary;
            transcriptDiv.textContent = data.transcript;
            
            if (data.chapters && data.chapters.length > 0) {
                displayChapterSummaries(data.chapters);
            }
            
            resultsDiv.style.display = 'block';
            loadHistory(); // Refresh history after new summary
        })
        .catch(error => {
            loadingDiv.style.display = 'none';
            const errorMsg = error.error || 'An error occurred while summarizing the video';
            showError(errorMsg);
            console.error('Error:', error);
        });
    }
    
    // Event listeners
    summarizeBtn.addEventListener('click', summarizeVideo);
    toggleTranscriptBtn.addEventListener('click', toggleTranscript);
    
    // Load initial history
    loadHistory();
    
    // Allow pressing Enter in input field
    videoUrlInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            summarizeVideo();
        }
    });
});