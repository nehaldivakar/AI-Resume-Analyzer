const apiBase = '/api';
const state = {
  token: localStorage.getItem('resumeToken'),
  user: null,
  authMode: 'login',
  questions: [],
  currentIndex: 0,
  sessionId: null,
  selectedLanguage: 'JavaScript'
};

const toaster = {
  timer: null,
  show(message) {
    const toast = document.getElementById('toastMessage');
    if (!toast) return;
    toast.textContent = message;
    toast.classList.remove('hidden');
    clearTimeout(this.timer);
    this.timer = setTimeout(() => toast.classList.add('hidden'), 3200);
  }
};

function setTheme(theme) {
  document.documentElement.setAttribute('data-theme', theme);
  localStorage.setItem('theme', theme);
  const themeToggle = document.getElementById('themeToggle');
  if (themeToggle) {
    themeToggle.textContent = theme === 'dark' ? '☀️' : '🌙';
  }
}

function initTheme() {
  const saved = localStorage.getItem('theme') || 'light';
  setTheme(saved);
}

function getAuthHeaders() {
  if (!state.token) return {};
  return { Authorization: `Bearer ${state.token}` };
}

async function apiRequest(path, method = 'GET', body = null) {
  const headers = { ...getAuthHeaders() };
  let options = { method, headers };
  if (body && !(body instanceof FormData)) {
    headers['Content-Type'] = 'application/json';
    options.body = JSON.stringify(body);
  } else if (body instanceof FormData) {
    options.body = body;
  }
  const response = await fetch(`${apiBase}${path}`, options);
  return response.json();
}

function openAuthModal() {
  const modal = document.getElementById('authModal');
  const authButton = document.getElementById('authToggleBtn');
  if (modal) modal.classList.remove('hidden');
  if (authButton) authButton.textContent = state.token ? 'Sign Out' : 'Sign In';
}

function closeAuthModal() {
  const modal = document.getElementById('authModal');
  if (modal) modal.classList.add('hidden');
}

function updateAuthButton() {
  const authButton = document.getElementById('authToggleBtn');
  if (!authButton) return;
  authButton.textContent = state.token ? 'Sign Out' : 'Sign In';
}

function initAuthControls() {
  const authButton = document.getElementById('authToggleBtn');
  const closeAuth = document.getElementById('closeAuthModal');
  const tabs = document.querySelectorAll('.modal-tabs .tab');
  const authForm = document.getElementById('authForm');
  const authHelper = document.getElementById('authHelper');
  const authSubmit = document.getElementById('authSubmit');

  if (authButton) {
    authButton.addEventListener('click', () => {
      if (state.token) {
        state.token = null;
        state.user = null;
        localStorage.removeItem('resumeToken');
        updateAuthButton();
        toaster.show('Logged out successfully');
      } else {
        openAuthModal();
      }
    });
  }

  if (closeAuth) {
    closeAuth.addEventListener('click', closeAuthModal);
  }

  tabs.forEach((tab) => {
    tab.addEventListener('click', () => {
      tabs.forEach((item) => item.classList.remove('active'));
      tab.classList.add('active');
      state.authMode = tab.dataset.mode;
      authSubmit.textContent = state.authMode === 'login' ? 'Sign In' : 'Create Account';
      authHelper.textContent = state.authMode === 'login'
        ? 'Need an account? Sign up now.'
        : 'Already have an account? Sign in.';
    });
  });

  if (authForm) {
    authForm.addEventListener('submit', async (event) => {
      event.preventDefault();
      const email = document.getElementById('authEmail').value.trim();
      const password = document.getElementById('authPassword').value.trim();
      if (!email || !password) {
        toaster.show('Enter both email and password');
        return;
      }
      const route = state.authMode === 'login' ? '/user/login' : '/user/signup';
      const result = await apiRequest(route, 'POST', { email, password });
      if (!result.success) {
        toaster.show(result.message || 'Authentication failed');
        return;
      }
      state.token = result.token;
      state.user = result.user;
      localStorage.setItem('resumeToken', result.token);
      closeAuthModal();
      updateAuthButton();
      toaster.show(state.authMode === 'login' ? 'Signed in successfully' : 'Account created');
    });
  }
}

function initResumeUpload() {
  const uploadZone = document.getElementById('uploadZone');
  const browseButton = document.getElementById('browseButton');
  const resumeInput = document.getElementById('resumeInput');
  const startUploadBtn = document.getElementById('startUploadBtn');

  const startFileDialog = () => resumeInput?.click();
  if (browseButton) browseButton.addEventListener('click', startFileDialog);
  if (startUploadBtn) startUploadBtn.addEventListener('click', startFileDialog);

  if (uploadZone) {
    ['dragenter', 'dragover'].forEach((event) => {
      uploadZone.addEventListener(event, (e) => {
        e.preventDefault();
        uploadZone.classList.add('drag-active');
      });
    });
    ['dragleave', 'drop'].forEach((event) => {
      uploadZone.addEventListener(event, (e) => {
        e.preventDefault();
        uploadZone.classList.remove('drag-active');
      });
    });
    uploadZone.addEventListener('drop', (event) => {
      const file = event.dataTransfer.files[0];
      if (file) handleResumeFile(file);
    });
  }

  if (resumeInput) {
    resumeInput.addEventListener('change', (event) => {
      const file = event.target.files[0];
      if (file) handleResumeFile(file);
    });
  }

  const resetButton = document.getElementById('resetButton');
  if (resetButton) {
    resetButton.addEventListener('click', () => {
      document.getElementById('analysisOverview').querySelector('span.status-pill').textContent = 'Awaiting upload';
      document.getElementById('skillsCount').textContent = '0';
      document.getElementById('experienceSummary').textContent = '–';
      document.getElementById('educationSummary').textContent = '–';
      document.getElementById('analysisCards').style.display = 'none';
      document.getElementById('skillsSection').style.display = 'none';
      document.getElementById('textSection').style.display = 'none';
      document.getElementById('resumeText').textContent = 'Your resume text will appear here after upload.';
      clearChart();
    });
  }

  const downloadButton = document.getElementById('downloadReportBtn');
  if (downloadButton) {
    downloadButton.addEventListener('click', () => {
      const skillsText = document.getElementById('skillBadges')?.textContent || '';
      const summary = document.getElementById('resumeText')?.textContent || '';
      const content = `Skills:\n${skillsText}\n\nResume Summary:\n${summary}`;
      const blob = new Blob([content], { type: 'text/plain' });
      const link = document.createElement('a');
      link.href = URL.createObjectURL(blob);
      link.download = 'resume-analysis.txt';
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    });
  }
}

function isFileTypeSupported(file) {
  const supported = ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'application/msword'];
  return supported.includes(file.type) || /\.(pdf|docx|doc)$/i.test(file.name);
}

async function handleResumeFile(file) {
  if (!state.token) {
    openAuthModal();
    toaster.show('Please sign in before uploading a resume.');
    return;
  }

  if (!isFileTypeSupported(file)) {
    toaster.show('Please upload a PDF or DOCX file.');
    return;
  }

  const formData = new FormData();
  formData.append('resume', file);

  const status = document.querySelector('#analysisOverview .status-pill');
  if (status) status.textContent = 'Uploading...';

  try {
    const result = await apiRequest('/resume/upload', 'POST', formData);
    if (!result.success) {
      toaster.show(result.message || 'Upload failed');
      if (status) status.textContent = 'Upload failed';
      return;
    }

    renderResumeAnalysis(result.analysis);
    if (status) status.textContent = 'Completed';
    toaster.show('Resume analyzed successfully');
  } catch (error) {
    console.error(error);
    toaster.show('Unable to upload resume.');
    if (status) status.textContent = 'Upload failed';
  }
}

function renderResumeAnalysis(data) {
  document.getElementById('analysisCards').style.display = 'block';
  document.getElementById('skillsSection').style.display = 'block';
  document.getElementById('textSection').style.display = 'block';
  document.getElementById('skillsCount').textContent = data.skills.length;
  document.getElementById('experienceSummary').textContent = data.experience;
  document.getElementById('educationSummary').textContent = data.education.join(', ') || 'Not detected';
  document.getElementById('resumeText').textContent = data.summary;

  const insights = [
    { title: 'Top Skills', content: data.skills.join(', ') || 'No skills detected' },
    { title: 'Education', content: data.education.join(' | ') || 'Needs education details' },
    { title: 'Recommendations', content: data.suggestions.join(' • ') || 'No suggestions available' }
  ];

  const insightsContainer = document.getElementById('insightsCards');
  insightsContainer.innerHTML = insights.map((item) => `
    <div class="small-card">
      <h4>${item.title}</h4>
      <p>${item.content}</p>
    </div>
  `).join('');

  const badges = document.getElementById('skillBadges');
  badges.innerHTML = data.skills.map((skill) => `<span class="skill-chip">${skill}</span>`).join('');
  renderSkillChart(data.skillFrequency);
}

let skillChart = null;
function renderSkillChart(frequency) {
  const chartTarget = document.getElementById('skillChart');
  if (!chartTarget) return;
  const labels = Object.keys(frequency).slice(0, 10);
  const values = labels.map((label) => frequency[label]);
  if (skillChart) skillChart.destroy();
  skillChart = new Chart(chartTarget, {
    type: 'bar',
    data: {
      labels,
      datasets: [{
        label: 'Mentions',
        data: values,
        backgroundColor: 'rgba(91, 127, 255, 0.88)',
        borderRadius: 14,
        borderSkipped: false
      }]
    },
    options: {
      responsive: true,
      plugins: {
        legend: { display: false },
        tooltip: { mode: 'index', intersect: false }
      },
      scales: {
        x: { grid: { display: false } },
        y: { beginAtZero: true, ticks: { precision: 0 } }
      }
    }
  });
}

function clearChart() {
  if (skillChart) {
    skillChart.destroy();
    skillChart = null;
  }
}

function getCurrentQuestionText() {
  return state.questions[state.currentIndex] || 'No question loaded yet.';
}

async function initInterviewApp() {
  const languageSelect = document.getElementById('languageSelect');
  const newSession = document.getElementById('newSessionBtn');
  const sendAnswerBtn = document.getElementById('sendAnswerBtn');
  const downloadTranscriptBtn = document.getElementById('downloadTranscriptBtn');

  if (!languageSelect || !newSession || !sendAnswerBtn || !downloadTranscriptBtn) return;

  languageSelect.addEventListener('change', async () => {
    state.selectedLanguage = languageSelect.value;
    await loadInterviewQuestions();
  });

  newSession.addEventListener('click', async () => {
    await startInterviewSession();
  });

  sendAnswerBtn.addEventListener('click', async () => {
    await submitAnswer();
  });

  await loadInterviewQuestions();
}

async function loadInterviewQuestions() {
  try {
    const result = await apiRequest(`/interview/questions?language=${encodeURIComponent(state.selectedLanguage)}`);
    if (!result.success) {
      toaster.show(result.message || 'Unable to load questions');
      return;
    }
    state.questions = result.questions;
    state.currentIndex = 0;
    state.sessionId = null;
    document.getElementById('questionCount').textContent = String(result.questions.length);
    updateCurrentQuestionDisplay();
    renderChatMessage('ai', `Your first question is ready. ${getCurrentQuestionText()}`);
  } catch (error) {
    console.error(error);
    toaster.show('Interview service unavailable');
  }
}

async function startInterviewSession() {
  if (!state.token) {
    openAuthModal();
    toaster.show('Please sign in to start an interview session.');
    return;
  }
  state.currentIndex = 0;
  state.sessionId = null;
  document.getElementById('sessionStatus').textContent = 'active';
  updateCurrentQuestionDisplay();
  document.getElementById('chatWindow').innerHTML = '';
  renderChatMessage('ai', `Let's begin. ${getCurrentQuestionText()}`);
}

function updateCurrentQuestionDisplay() {
  const display = document.getElementById('currentQuestionDisplay');
  if (!display) return;
  display.textContent = state.questions[state.currentIndex] ? `Question ${state.currentIndex + 1}/${state.questions.length}` : 'No questions loaded';
}

function buildChatBubble(role, message) {
  const container = document.createElement('div');
  container.className = `chat-bubble ${role}`;
  container.innerHTML = `<p>${message}</p>`;
  return container;
}

function renderChatMessage(role, message) {
  const chatWindow = document.getElementById('chatWindow');
  if (!chatWindow) return;
  const bubble = buildChatBubble(role, message);
  chatWindow.appendChild(bubble);
  chatWindow.scrollTop = chatWindow.scrollHeight;
}

function renderInterviewReport(report) {
  const chatWindow = document.getElementById('chatWindow');
  if (!chatWindow) return;

  const reportContainer = document.createElement('div');
  reportContainer.className = 'interview-report';
  reportContainer.innerHTML = `
    <div class="report-header">
      <h3>🎉 Interview Complete!</h3>
      <div class="total-score">Total Score: ${report.totalScore}/100</div>
    </div>
    <div class="report-section">
      <h4>💪 Strengths</h4>
      <ul>${report.strengths.map(s => `<li>${s}</li>`).join('')}</ul>
    </div>
    <div class="report-section">
      <h4>📈 Areas for Improvement</h4>
      <ul>${report.weakAreas.map(w => `<li>${w}</li>`).join('')}</ul>
    </div>
    <div class="report-section">
      <h4>💡 Suggestions</h4>
      <ul>${report.suggestions.map(s => `<li>${s}</li>`).join('')}</ul>
    </div>
    <div class="report-section">
      <h4>📚 Recommended Topics to Study</h4>
      <ul>${report.recommendedTopics.map(t => `<li>${t}</li>`).join('')}</ul>
    </div>
  `;

  chatWindow.appendChild(reportContainer);
  chatWindow.scrollTop = chatWindow.scrollHeight;
}

function renderTyping() {
  const chatWindow = document.getElementById('chatWindow');
  if (!chatWindow) return;
  const loader = document.createElement('div');
  loader.className = 'chat-bubble ai typing-bubble';
  loader.id = 'typingBubble';
  loader.innerHTML = '<p>AI is typing<span class="dots">...</span></p>';
  chatWindow.appendChild(loader);
  chatWindow.scrollTop = chatWindow.scrollHeight;
}

function removeTyping() {
  const typing = document.getElementById('typingBubble');
  if (typing) typing.remove();
}

async function submitAnswer() {
  if (!state.token) {
    openAuthModal();
    toaster.show('Sign in to submit answers.');
    return;
  }

  const answerInput = document.getElementById('answerInput');
  if (!answerInput) return;
  const answer = answerInput.value.trim();
  if (!answer) {
    toaster.show('Type your answer first.');
    return;
  }

  const currentQuestion = state.questions[state.currentIndex];
  if (!currentQuestion) {
    toaster.show('No interview question available.');
    return;
  }

  renderChatMessage('user', answer);
  answerInput.value = '';
  renderTyping();

  try {
    const result = await apiRequest('/interview/ask', 'POST', {
      question: currentQuestion,
      answer,
      language: state.selectedLanguage,
      sessionId: state.sessionId,
      questions: state.questions
    });

    removeTyping();
    if (!result.success) {
      toaster.show(result.message || 'AI evaluation failed.');
      return;
    }
    state.sessionId = result.sessionId;
    renderChatMessage('ai', result.feedback);
    state.currentIndex += 1;
    if (result.completed && result.report) {
      await new Promise((resolve) => setTimeout(resolve, 500));
      renderInterviewReport(result.report);
      document.getElementById('sessionStatus').textContent = 'finished';
      updateCurrentQuestionDisplay();
    } else if (state.currentIndex < state.questions.length) {
      await new Promise((resolve) => setTimeout(resolve, 500));
      renderChatMessage('ai', getCurrentQuestionText());
      updateCurrentQuestionDisplay();
    } else {
      renderChatMessage('ai', '✅ You have reached the end of the interview. Download your transcript and review your answers.');
      document.getElementById('sessionStatus').textContent = 'finished';
      updateCurrentQuestionDisplay();
    }
  } catch (error) {
    removeTyping();
    console.error(error);
    toaster.show('Unable to process your answer.');
  }
}

function downloadTranscript() {
  const chatWindow = document.getElementById('chatWindow');
  if (!chatWindow) return;
  const lines = [...chatWindow.querySelectorAll('.chat-bubble')].map((bubble) => {
    const role = bubble.classList.contains('user') ? 'You' : 'AI';
    const text = bubble.innerText.replace(/\n/g, ' ');
    return `${role}: ${text}`;
  });
  const blob = new Blob([lines.join('\n\n')], { type: 'text/plain' });
  const link = document.createElement('a');
  link.href = URL.createObjectURL(blob);
  link.download = 'interview-transcript.txt';
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  toaster.show('Transcript downloaded');
}

function bindInterviewControls() {
  const downloadTranscriptBtn = document.getElementById('downloadTranscriptBtn');
  if (downloadTranscriptBtn) downloadTranscriptBtn.addEventListener('click', downloadTranscript);
}

function detectPage() {
  return window.location.pathname.includes('interview.html') ? 'interview' : 'dashboard';
}

function initPage() {
  initTheme();
  initAuthControls();
  updateAuthButton();
  initResumeUpload();
  bindInterviewControls();
  const page = detectPage();
  if (page === 'interview') {
    initInterviewApp();
  }
}

window.addEventListener('DOMContentLoaded', initPage);
