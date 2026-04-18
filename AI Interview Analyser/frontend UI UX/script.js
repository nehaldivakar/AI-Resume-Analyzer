
/* ================================================
   AI RESUME ANALYZER - DASHBOARD JAVASCRIPT
   Handles file upload, analysis, and interactions
   ================================================ */

const API_URL = 'http://localhost:5000';
let currentAnalysisData = null;
let skillsChart = null;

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

    // File upload
    const dropZone = document.getElementById('dropZone');
    const fileInput = document.getElementById('resumeFile');

    dropZone.addEventListener('dragover', handleDragOver);
    dropZone.addEventListener('dragleave', handleDragLeave);
    dropZone.addEventListener('drop', handleFileDrop);

    fileInput.addEventListener('change', handleFileSelect);

    // Action buttons
    document.getElementById('startInterviewBtn').addEventListener('click', startInterview);
    document.getElementById('downloadBtn').addEventListener('click', downloadReport);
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
// FILE UPLOAD HANDLERS
// ============================================

function handleDragOver(e) {
    e.preventDefault();
    e.stopPropagation();
    document.getElementById('dropZone').classList.add('drag-over');
}

function handleDragLeave(e) {
    e.preventDefault();
    e.stopPropagation();
    document.getElementById('dropZone').classList.remove('drag-over');
}

function handleFileDrop(e) {
    e.preventDefault();
    e.stopPropagation();
    document.getElementById('dropZone').classList.remove('drag-over');
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        handleFileSelect({ target: { files } });
    }
}

function handleFileSelect(e) {
    const file = e.target.files[0];
    
    if (!file) return;

    // Validate file
    const validTypes = ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'];
    const maxSize = 10 * 1024 * 1024; // 10MB

    if (!validTypes.includes(file.type)) {
        showToast('Please upload a PDF or DOCX file', 'error');
        return;
    }

    if (file.size > maxSize) {
        showToast('File size must be less than 10MB', 'error');
        return;
    }

    uploadResume(file);
}

// ============================================
// RESUME UPLOAD & ANALYSIS
// ============================================

async function uploadResume(file) {
    const progressDiv = document.getElementById('uploadProgress');
    const progressFill = progressDiv.querySelector('.progress-fill');
    
    progressDiv.classList.remove('hidden');
    
    // Simulate upload progress
    let progress = 0;
    const progressInterval = setInterval(() => {
        progress += Math.random() * 30;
        if (progress > 90) progress = 90;
        progressFill.style.width = progress + '%';
    }, 300);

    try {
        const formData = new FormData();
        formData.append('file', file);

        showModal('Analyzing your resume...');

        const response = await fetch(`${API_URL}/analyze`, {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        clearInterval(progressInterval);
        progressFill.style.width = '100%';

        if (data.error) {
            hideModal();
            showToast('Error analyzing resume: ' + data.error, 'error');
            return;
        }

        // Store analysis data
        currentAnalysisData = data;

        // Update UI
        displayAnalysisResults(data);
        showToast('Resume analyzed successfully!', 'success');

    } catch (error) {
        clearInterval(progressInterval);
        hideModal();
        showToast('Error: ' + error.message, 'error');
    }
}

function displayAnalysisResults(data) {
    hideModal();
    
    // Hide empty state and show analysis section
    document.getElementById('emptyState').classList.add('hidden');
    document.getElementById('analysisSection').classList.remove('hidden');

    // Update stat cards
    document.getElementById('scoreValue').textContent = data.score + '%';
    document.getElementById('scoreProgress').style.width = data.score + '%';
    document.getElementById('experienceValue').textContent = data.experience;
    document.getElementById('skillsCountValue').textContent = (data.skills || []).length;

    // Display skills
    displaySkills(data.skills || []);

    // Display extracted text
    const textContent = document.getElementById('extractedText');
    if (data.text) {
        textContent.textContent = data.text.substring(0, 500) + '...';
    }

    // Display suggestions
    displaySuggestions(data.suggestions || []);

    // Scroll to results
    setTimeout(() => {
        document.getElementById('analysisSection').scrollIntoView({ behavior: 'smooth', block: 'start' });
    }, 200);
}

function displaySkills(skills) {
    const container = document.getElementById('skillsContainer');
    container.innerHTML = '';

    if (skills.length === 0) {
        container.innerHTML = '<p style="color: var(--text-secondary);">No skills detected</p>';
        return;
    }

    skills.forEach(skill => {
        const badge = document.createElement('span');
        badge.className = 'skill-badge';
        badge.textContent = skill;
        container.appendChild(badge);
    });

    // Create skills chart
    createSkillsChart(skills);
}

function createSkillsChart(skills) {
    const ctx = document.getElementById('skillsChart').getContext('2d');
    
    // Count skill frequency (simulated)
    const skillLabels = skills.slice(0, 8); // Top 8 skills
    const skillData = skillLabels.map(() => Math.floor(Math.random() * 100) + 20);

    if (skillsChart) {
        skillsChart.destroy();
    }

    skillsChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: skillLabels,
            datasets: [{
                label: 'Skill Relevance Score',
                data: skillData,
                backgroundColor: [
                    'rgba(102, 126, 234, 0.8)',
                    'rgba(118, 75, 162, 0.8)',
                    'rgba(240, 147, 251, 0.8)',
                    'rgba(245, 87, 108, 0.8)',
                    'rgba(79, 172, 254, 0.8)',
                    'rgba(67, 233, 123, 0.8)',
                    'rgba(237, 137, 54, 0.8)',
                    'rgba(245, 152, 157, 0.8)'
                ],
                borderRadius: 8,
                borderSkipped: false
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                x: {
                    max: 100,
                    ticks: {
                        callback: function(value) {
                            return value + '%';
                        }
                    }
                }
            }
        }
    });
}

function displaySuggestions(suggestions) {
    const container = document.getElementById('suggestionsList');
    container.innerHTML = '';

    if (suggestions.length === 0) {
        container.innerHTML = '<p style="color: var(--text-secondary);">No suggestions at this time</p>';
        return;
    }

    suggestions.forEach((suggestion, index) => {
        const item = document.createElement('div');
        item.className = 'suggestion-item';
        item.style.animationDelay = (index * 100) + 'ms';
        item.innerHTML = `
            <span class="suggestion-icon">💡</span>
            <span class="suggestion-text">${suggestion}</span>
        `;
        container.appendChild(item);
    });
}

// ============================================
// ACTION BUTTONS
// ============================================

function startInterview() {
    if (!currentAnalysisData) {
        showToast('Please upload a resume first', 'warning');
        return;
    }
    window.location.href = 'interview.html';
}

function downloadReport() {
    if (!currentAnalysisData) {
        showToast('No data to download', 'error');
        return;
    }

    const reportContent = `
AI RESUME ANALYZER - REPORT
Generated: ${new Date().toLocaleString()}

RESUME ANALYSIS RESULTS
=======================

Score: ${currentAnalysisData.score}%
Experience Level: ${currentAnalysisData.experience}
Skills Found: ${currentAnalysisData.skills.length}

SKILLS IDENTIFIED
==================
${currentAnalysisData.skills.join(', ')}

IMPROVEMENT SUGGESTIONS
=======================
${currentAnalysisData.suggestions.map((s, i) => `${i + 1}. ${s}`).join('\n')}

---
This report was generated by AI Resume Analyzer
    `;

    const blob = new Blob([reportContent], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `Resume-Analysis-${Date.now()}.txt`;
    a.click();
    URL.revokeObjectURL(url);

    showToast('Report downloaded successfully!', 'success');
}

// ============================================
// UI UTILITIES
// ============================================

function showModal(message = 'Processing...') {
    document.getElementById('loadingText').textContent = message;
    document.getElementById('loadingModal').classList.remove('hidden');
}

function hideModal() {
    document.getElementById('loadingModal').classList.add('hidden');
}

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
