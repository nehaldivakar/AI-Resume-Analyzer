/* ================================================
   AI RESUME ANALYZER + INTERVIEWER
   Main JavaScript - Consolidated Functionality
   ================================================ */

// Configuration
const API_URL = 'http://localhost:5000';

// ================================================
// THEME MANAGEMENT
// ================================================

const ThemeManager = {
    init() {
        const savedTheme = localStorage.getItem('theme') || 'light';
        this.setTheme(savedTheme);
        this.setupToggle();
    },

    setTheme(theme) {
        document.documentElement.setAttribute('data-theme', theme);
        localStorage.setItem('theme', theme);
    },

    getCurrentTheme() {
        return document.documentElement.getAttribute('data-theme') || 'light';
    },

    setupToggle() {
        const toggleBtn = document.querySelector('.theme-toggle');
        if (toggleBtn) {
            toggleBtn.addEventListener('click', () => {
                const newTheme = this.getCurrentTheme() === 'light' ? 'dark' : 'light';
                this.setTheme(newTheme);
                toggleBtn.textContent = newTheme === 'light' ? '🌙' : '☀️';
            });
        }
    }
};

// ================================================
// TOAST NOTIFICATIONS
// ================================================

const Toast = {
    show(message, type = 'info', duration = 3000) {
        const toastContainer = this.getContainer();
        const toast = document.createElement('div');
        toast.className = `alert alert-${type}`;
        toast.innerHTML = `
            <span>${message}</span>
        `;
        
        toastContainer.appendChild(toast);
        
        setTimeout(() => {
            toast.style.animation = 'slideUp 0.3s ease-out reverse';
            setTimeout(() => toast.remove(), 300);
        }, duration);
    },

    getContainer() {
        let container = document.querySelector('.toast-container');
        if (!container) {
            container = document.createElement('div');
            container.className = 'toast-container';
            container.style.cssText = `
                position: fixed;
                bottom: 2rem;
                right: 2rem;
                z-index: 2000;
                display: flex;
                flex-direction: column;
                gap: 1rem;
            `;
            document.body.appendChild(container);
        }
        return container;
    }
};

// ================================================
// DASHBOARD FUNCTIONALITY
// ================================================

const Dashboard = {
    currentAnalysis: null,
    uploadedFile: null,

    init() {
        this.setupUploadZone();
        this.setupDownloadButton();
    },

    setupUploadZone() {
        const uploadZone = document.querySelector('.upload-zone');
        const fileInput = document.querySelector('.hidden-input');

        if (!uploadZone) return;

        uploadZone.addEventListener('click', () => fileInput?.click());

        // Drag and drop
        uploadZone.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadZone.classList.add('drag-over');
        });

        uploadZone.addEventListener('dragleave', () => {
            uploadZone.classList.remove('drag-over');
        });

        uploadZone.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadZone.classList.remove('drag-over');
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                this.handleFileUpload(files[0]);
            }
        });

        // File input change
        fileInput?.addEventListener('change', (e) => {
            if (e.target.files.length > 0) {
                this.handleFileUpload(e.target.files[0]);
            }
        });
    },

    async handleFileUpload(file) {
        // Validate file
        if (!file.name.endsWith('.pdf')) {
            Toast.show('Please upload a PDF file', 'error');
            return;
        }

        if (file.size > 5 * 1024 * 1024) {
            Toast.show('File size must be less than 5MB', 'error');
            return;
        }

        this.uploadedFile = file;
        Toast.show('Analyzing resume...', 'info');

        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await fetch(`${API_URL}/analyze`, {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                throw new Error('Analysis failed');
            }

            const data = await response.json();
            this.currentAnalysis = data;
            this.displayAnalysisResults(data);
            Toast.show('Resume analyzed successfully!', 'success');
        } catch (error) {
            Toast.show('Error analyzing resume: ' + error.message, 'error');
            console.error('Upload error:', error);
        }
    },

    displayAnalysisResults(data) {
        const resultsSection = document.querySelector('.analysis-results');
        if (!resultsSection) return;

        resultsSection.innerHTML = '';

        // Score Card
        const scoreCard = this.createScoreCard(data);
        resultsSection.appendChild(scoreCard);

        // Skills Analysis
        if (data.skills && data.skills.length > 0) {
            const skillsSection = this.createSkillsSection(data);
            resultsSection.appendChild(skillsSection);
        }

        // Recommendations
        if (data.suggestions && data.suggestions.length > 0) {
            const suggestionsSection = this.createSuggestionsSection(data);
            resultsSection.appendChild(suggestionsSection);
        }

        // Action Buttons
        const actionSection = this.createActionButtons();
        resultsSection.appendChild(actionSection);
    },

    createScoreCard(data) {
        const card = document.createElement('div');
        card.className = 'card elevated';
        card.innerHTML = `
            <h2>Analysis Results</h2>
            <div class="grid grid-3">
                <div class="stat-card">
                    <div class="stat-icon">📊</div>
                    <div class="stat-label">Overall Score</div>
                    <div class="stat-value">${data.score || 0}/100</div>
                </div>
                <div class="stat-card">
                    <div class="stat-icon">⭐</div>
                    <div class="stat-label">Match Level</div>
                    <div class="stat-value">${Math.round((data.score || 0) / 20)}%</div>
                </div>
                <div class="stat-card">
                    <div class="stat-icon">🎯</div>
                    <div class="stat-label">Skills Found</div>
                    <div class="stat-value">${data.skills?.length || 0}</div>
                </div>
            </div>
        `;
        return card;
    },

    createSkillsSection(data) {
        const card = document.createElement('div');
        card.className = 'card';
        card.innerHTML = `
            <h3>Identified Skills</h3>
            <div id="skills-chart" style="margin: 2rem 0; height: 300px;"></div>
            <div>
                ${data.skills.map(skill => `
                    <span class="skill-badge">${skill}</span>
                `).join('')}
            </div>
        `;

        // Use Chart.js if available
        setTimeout(() => {
            try {
                if (typeof Chart !== 'undefined') {
                    this.createSkillsChart(data.skills);
                }
            } catch (error) {
                console.log('Chart.js not available');
            }
        }, 100);

        return card;
    },

    createSkillsChart(skills) {
        const ctx = document.querySelector('#skills-chart');
        if (!ctx) return;

        const skillScores = skills.map((skill, index) => ({
            skill,
            score: Math.floor(Math.random() * 40 + 60) // Random score 60-100
        }));

        new Chart(ctx, {
            type: 'bar',
            data: {
                labels: skillScores.map(s => s.skill),
                datasets: [{
                    label: 'Skill Level (%)',
                    data: skillScores.map(s => s.score),
                    backgroundColor: [
                        '#667eea', '#764ba2', '#f093fb', '#4facfe',
                        '#43e97b', '#fa709a', '#30cfd0', '#a8edea'
                    ],
                    borderRadius: 8,
                    borderSkipped: false
                }]
            },
            options: {
                indexAxis: 'y',
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    x: {
                        max: 100
                    }
                }
            }
        });
    },

    createSuggestionsSection(data) {
        const card = document.createElement('div');
        card.className = 'card';
        card.innerHTML = `
            <h3>Recommendations</h3>
            <div>
                ${data.suggestions.map(suggestion => `
                    <div class="flex gap-2 mb-2">
                        <span style="font-size: 1.2rem;">► </span>
                        <span>${suggestion}</span>
                    </div>
                `).join('')}
            </div>
        `;
        return card;
    },

    createActionButtons() {
        const container = document.createElement('div');
        container.className = 'flex gap-2 mb-4';
        container.innerHTML = `
            <button class="btn btn-primary" onclick="Dashboard.downloadReport()">
                📥 Download Report
            </button>
            <button class="btn btn-secondary" onclick="window.location.href='interview.html'">
                💬 Start Interview
            </button>
            <button class="btn btn-secondary" onclick="Dashboard.resetAnalysis()">
                🔄 New Analysis
            </button>
        `;
        return container;
    },

    setupDownloadButton() {
        const downloadBtn = document.querySelector('[onclick="Dashboard.downloadReport()"]');
        if (downloadBtn) {
            downloadBtn.addEventListener('click', () => this.downloadReport());
        }
    },

    downloadReport() {
        if (!this.currentAnalysis) {
            Toast.show('No analysis to download', 'error');
            return;
        }

        const report = `
AI Resume Analyzer Report
========================

Overall Score: ${this.currentAnalysis.score}/100
Skills Found: ${this.currentAnalysis.skills?.length || 0}

SKILLS:
${this.currentAnalysis.skills?.map(s => `- ${s}`).join('\n') || 'None'}

RECOMMENDATIONS:
${this.currentAnalysis.suggestions?.map((s, i) => `${i + 1}. ${s}`).join('\n') || 'None'}

Generated: ${new Date().toLocaleString()}
        `;

        const blob = new Blob([report], { type: 'text/plain' });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `resume-analysis-${Date.now()}.txt`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);

        Toast.show('Report downloaded!', 'success');
    },

    resetAnalysis() {
        this.currentAnalysis = null;
        this.uploadedFile = null;
        const resultsSection = document.querySelector('.analysis-results');
        if (resultsSection) {
            resultsSection.innerHTML = '';
        }
        Toast.show('Ready for new analysis', 'info');
    }
};

// ================================================
// INTERVIEW CHAT FUNCTIONALITY
// ================================================

const Interview = {
    conversationHistory: [],
    sessionStarted: false,
    isWaitingForResponse: false,
    currentQuestion: null,

    init() {
        this.setupMessageInput();
        this.setupChatContainer();
        this.startSession();
    },

    setupChatContainer() {
        const messagesArea = document.querySelector('.messages-area');
        if (messagesArea) {
            messagesArea.scrollTop = messagesArea.scrollHeight;
        }
    },

    setupMessageInput() {
        const inputBtn = document.querySelector('[onclick="Interview.sendMessage()"]');
        const inputField = document.querySelector('.message-input');

        if (inputField) {
            inputField.addEventListener('keypress', (e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    this.sendMessage();
                }
            });
        }

        if (inputBtn) {
            inputBtn.addEventListener('click', () => this.sendMessage());
        }
    },

    async startSession() {
        try {
            const response = await fetch(`${API_URL}/question`);
            if (!response.ok) throw new Error('Failed to load question');

            const data = await response.json();
            this.currentQuestion = data;

            this.addAIMessage(data.question || 'Hello! Let\'s start the interview. Tell me about yourself.');
            this.sessionStarted = true;
        } catch (error) {
            console.error('Error starting session:', error);
            this.addAIMessage('Hello! I\'m ready for your interview. What would you like to discuss?');
        }
    },

    async sendMessage() {
        const inputField = document.querySelector('.message-input');
        if (!inputField) return;

        const message = inputField.value.trim();
        if (!message || this.isWaitingForResponse) return;

        this.addUserMessage(message);
        inputField.value = '';
        inputField.style.height = 'auto';

        this.isWaitingForResponse = true;
        this.showTypingIndicator();

        try {
            const response = await fetch(`${API_URL}/evaluate`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    user_answer: message,
                    question: this.currentQuestion?.question || ''
                })
            });

            if (!response.ok) throw new Error('Evaluation failed');

            const data = await response.json();
            this.conversationHistory.push({
                type: 'user',
                message: message,
                timestamp: new Date()
            });

            // Get next question
            const nextResponse = await fetch(`${API_URL}/question`);
            if (nextResponse.ok) {
                const nextData = await nextResponse.json();
                this.currentQuestion = nextData;
                this.addAIMessage(nextData.question || 'Great! Next question...');
            } else {
                this.addAIMessage('Thank you for your responses! That concludes our interview.');
            }
        } catch (error) {
            console.error('Error:', error);
            this.addAIMessage('Sorry, I had trouble processing that. Could you try again?');
        } finally {
            this.isWaitingForResponse = false;
            this.removeTypingIndicator();
        }
    },

    addUserMessage(text) {
        const messagesArea = document.querySelector('.messages-area');
        if (!messagesArea) return;

        const messageEl = document.createElement('div');
        messageEl.className = 'message user';
        messageEl.innerHTML = `
            <div class="message-content">
                <p class="message-text">${this.escapeHtml(text)}</p>
                <small class="message-time">${new Date().toLocaleTimeString()}</small>
            </div>
            <div class="message-avatar">👤</div>
        `;

        messagesArea.appendChild(messageEl);
        messagesArea.scrollTop = messagesArea.scrollHeight;
    },

    addAIMessage(text) {
        const messagesArea = document.querySelector('.messages-area');
        if (!messagesArea) return;

        const messageEl = document.createElement('div');
        messageEl.className = 'message ai';
        messageEl.innerHTML = `
            <div class="message-avatar">🤖</div>
            <div class="message-content">
                <p class="message-text">${this.escapeHtml(text)}</p>
                <small class="message-time">${new Date().toLocaleTimeString()}</small>
            </div>
        `;

        messagesArea.appendChild(messageEl);
        messagesArea.scrollTop = messagesArea.scrollHeight;
    },

    showTypingIndicator() {
        const messagesArea = document.querySelector('.messages-area');
        if (!messagesArea) return;

        const indicatorEl = document.createElement('div');
        indicatorEl.className = 'message ai';
        indicatorEl.id = 'typing-indicator';
        indicatorEl.innerHTML = `
            <div class="message-avatar">🤖</div>
            <div class="message-content">
                <div class="typing-indicator">
                    <span></span>
                    <span></span>
                    <span></span>
                </div>
            </div>
        `;

        messagesArea.appendChild(indicatorEl);
        messagesArea.scrollTop = messagesArea.scrollHeight;
    },

    removeTypingIndicator() {
        const indicator = document.querySelector('#typing-indicator');
        if (indicator) {
            indicator.remove();
        }
    },

    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    },

    downloadTranscript() {
        const transcript = `
Interview Transcript
===================

${this.conversationHistory.map(msg => `
[${msg.timestamp.toLocaleTimeString()}] ${msg.type === 'user' ? 'You' : 'AI'}:
${msg.message}
`).join('\n')}

Generated: ${new Date().toLocaleString()}
        `;

        const blob = new Blob([transcript], { type: 'text/plain' });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `interview-transcript-${Date.now()}.txt`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);

        Toast.show('Transcript downloaded!', 'success');
    },

    endSession() {
        if (confirm('Are you sure you want to end the interview?')) {
            this.downloadTranscript();
            window.location.href = 'index.html';
        }
    }
};

// ================================================
// INITIALIZATION
// ================================================

document.addEventListener('DOMContentLoaded', () => {
    // Initialize theme
    ThemeManager.init();

    // Determine which page we're on and initialize accordingly
    const isInterviewPage = window.location.pathname.includes('interview.html');
    const isDashboardPage = !isInterviewPage;

    if (isDashboardPage) {
        Dashboard.init();
    }

    if (isInterviewPage) {
        Interview.init();
    }

    // Common functionality for all pages
    setupCommonFeatures();
});

function setupCommonFeatures() {
    // Auto-adjust textarea height
    const textarea = document.querySelector('.message-input');
    if (textarea) {
        textarea.addEventListener('input', function() {
            this.style.height = 'auto';
            this.style.height = Math.min(this.scrollHeight, 100) + 'px';
        });
    }

    // Smooth scrolling
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            const href = this.getAttribute('href');
            if (href !== '#') {
                e.preventDefault();
                const target = document.querySelector(href);
                if (target) {
                    target.scrollIntoView({ behavior: 'smooth' });
                }
            }
        });
    });
}

// ================================================
// GLOBAL FUNCTIONS (for onclick handlers)
// ================================================

function openPage(pageName) {
    window.location.href = pageName;
}

function toggleTheme() {
    const newTheme = ThemeManager.getCurrentTheme() === 'light' ? 'dark' : 'light';
    ThemeManager.setTheme(newTheme);
    const btn = document.querySelector('.theme-toggle');
    if (btn) {
        btn.textContent = newTheme === 'light' ? '🌙' : '☀️';
    }
}

// Export for global access
window.Dashboard = Dashboard;
window.Interview = Interview;
window.Toast = Toast;
window.ThemeManager = ThemeManager;
