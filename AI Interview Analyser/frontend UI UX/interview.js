/* ================================================
   AI INTERVIEW - INTERVIEW PAGE JAVASCRIPT
   Handles real-time chat with AI interviewer
   ================================================ */

const API_URL = 'http://localhost:5000';
let conversationHistory = [];
let isWaitingForResponse = false;

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    initializeTheme();
    setupEventListeners();
});

// ============================================
// THEME MANAGEMENT
// ============================================

function initializeTheme() {
    const savedTheme = localStorage.getItem('theme') || 'light';
    document.documentElement.setAttribute('data-theme', savedTheme);
    updateThemeIcon();
}

function updateThemeIcon() {
    const theme = document.documentElement.getAttribute('data-theme');
    const icon = document.querySelector('.theme-icon');
    icon.textContent = theme === 'dark' ? '☀️' : '🌙';
}

// ============================================
// EVENT LISTENERS
// ============================================

function setupEventListeners() {
    // Theme toggle
    document.getElementById('themeToggle').addEventListener('click', toggleTheme);

    // Message sending
    const sendBtn = document.getElementById('sendBtn');
    const messageInput = document.getElementById('messageInput');

    sendBtn.addEventListener('click', sendMessage);
    messageInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    // Action buttons
    document.getElementById('downloadTranscriptBtn').addEventListener('click', downloadTranscript);
    document.getElementById('endSessionBtn').addEventListener('click', endSession);
}

// ============================================
// THEME TOGGLE
// ============================================

function toggleTheme() {
    const currentTheme = document.documentElement.getAttribute('data-theme');
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', newTheme);
    localStorage.setItem('theme', newTheme);
    updateThemeIcon();
}

// ============================================
// MESSAGE HANDLING
// ============================================

function sendMessage() {
    const messageInput = document.getElementById('messageInput');
    const message = messageInput.value.trim();

    if (!message || isWaitingForResponse) return;

    // Add user message to display
    addMessageToChat(message, 'user');

    // Store in history
    conversationHistory.push({
        role: 'user',
        content: message
    });

    // Clear input
    messageInput.value = '';
    messageInput.focus();

    // Get response from AI
    getAIResponse(message);
}

function addMessageToChat(content, sender) {
    const messagesContainer = document.getElementById('messagesContainer');
    
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender === 'user' ? 'user-message' : 'bot-message'}`;

    const avatar = sender === 'user' ? '👤' : '🤖';
    const timestamp = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

    messageDiv.innerHTML = `
        <div class="message-avatar">${avatar}</div>
        <div class="message-content">
            <p>${escapeHtml(content)}</p>
            <span class="message-time">${timestamp}</span>
        </div>
    `;

    messagesContainer.appendChild(messageDiv);

    // Scroll to bottom
    setTimeout(() => {
        messagesContainer.parentElement.scrollTop = messagesContainer.parentElement.scrollHeight;
    }, 100);
}

function addTypingIndicator() {
    const messagesContainer = document.getElementById('messagesContainer');
    
    const typingDiv = document.createElement('div');
    typingDiv.className = 'message bot-message';
    typingDiv.id = 'typingIndicator';

    typingDiv.innerHTML = `
        <div class="message-avatar">🤖</div>
        <div class="message-content">
            <div class="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
            </div>
        </div>
    `;

    messagesContainer.appendChild(typingDiv);

    // Scroll to bottom
    messagesContainer.parentElement.scrollTop = messagesContainer.parentElement.scrollHeight;
}

function removeTypingIndicator() {
    const typingIndicator = document.getElementById('typingIndicator');
    if (typingIndicator) {
        typingIndicator.remove();
    }
}

// ============================================
// AI RESPONSE
// ============================================

async function getAIResponse(userMessage) {
    isWaitingForResponse = true;

    addTypingIndicator();

    try {
        const response = await fetch(`${API_URL}/chat`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: userMessage })
        });

        const data = await response.json();

        removeTypingIndicator();

        if (data.error) {
            addMessageToChat('Sorry, I encountered an error. Please try again.', 'bot');
            showToast('Error: ' + data.error, 'error');
            return;
        }

        // Add AI response with typing animation
        const aiResponse = data.reply || 'No response received';
        
        conversationHistory.push({
            role: 'assistant',
            content: aiResponse
        });

        // Add response with animation
        addMessageToChat(aiResponse, 'bot');

    } catch (error) {
        removeTypingIndicator();
        addMessageToChat('Sorry, I encountered an error. Please try again.', 'bot');
        showToast('Error: ' + error.message, 'error');
    } finally {
        isWaitingForResponse = false;
        document.getElementById('messageInput').focus();
    }
}

// ============================================
// ACTION BUTTONS
// ============================================

function downloadTranscript() {
    if (conversationHistory.length === 0) {
        showToast('No conversation to download yet', 'warning');
        return;
    }

    const transcriptContent = generateTranscript();
    const blob = new Blob([transcriptContent], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `Interview-Transcript-${Date.now()}.txt`;
    a.click();
    URL.revokeObjectURL(url);

    showToast('Transcript downloaded successfully!', 'success');
}

function generateTranscript() {
    const date = new Date().toLocaleString();
    
    let transcript = `AI INTERVIEW SESSION TRANSCRIPT
Generated: ${date}

CONVERSATION
================================================================================

`;

    conversationHistory.forEach((msg, index) => {
        const role = msg.role === 'user' ? 'YOU' : 'AI INTERVIEWER';
        transcript += `[${index + 1}] ${role}:\n${msg.content}\n\n`;
    });

    transcript += `\n================================================================================
End of Interview Transcript
`;

    return transcript;
}

function endSession() {
    if (!confirm('Are you sure you want to end the interview session?')) {
        return;
    }

    // Save transcript to session storage
    sessionStorage.setItem('interviewTranscript', JSON.stringify(conversationHistory));

    // Redirect to dashboard
    window.location.href = 'index.html';
}

// ============================================
// UI UTILITIES
// ============================================

function showToast(message, type = 'info') {
    const toast = document.getElementById('toast');
    const toastMessage = document.getElementById('toastMessage');

    toastMessage.textContent = message;
    toast.className = `toast ${type}`;
    toast.classList.remove('hidden');

    setTimeout(() => {
        toast.classList.add('hidden');
    }, 3000);
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
