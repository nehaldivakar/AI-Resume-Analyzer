const pdfParse = require('pdf-parse');
const mammoth = require('mammoth');

const skillKeywords = [
  'JavaScript', 'TypeScript', 'Python', 'Java', 'C++', 'C#', 'SQL', 'NoSQL',
  'MongoDB', 'PostgreSQL', 'MySQL', 'Docker', 'Kubernetes', 'AWS', 'Azure',
  'GCP', 'React', 'Angular', 'Vue', 'Node.js', 'Express', 'Django', 'Flask',
  'REST', 'GraphQL', 'HTML', 'CSS', 'Sass', 'Tailwind', 'Bootstrap',
  'Git', 'CI/CD', 'Unit Testing', 'Jest', 'Mocha', 'Chai', 'PyTest',
  'Machine Learning', 'TensorFlow', 'PyTorch', 'Data Analysis', 'Pandas',
  'NumPy', 'Linux', 'Microservices'
];

function normalizeText(text) {
  return text.replace(/\s+/g, ' ').trim();
}

async function parsePdf(buffer) {
  const data = await pdfParse(buffer);
  return normalizeText(data.text || '');
}

async function parseDocx(buffer) {
  const result = await mammoth.extractRawText({ buffer });
  return normalizeText(result.value || '');
}

function extractExperience(text) {
  const matches = text.match(/(\d+\+?)\s*(years|yrs|year)/gi);
  if (matches && matches.length > 0) {
    return matches[0];
  }

  const seniorityMatch = text.match(/(Senior|Mid[- ]level|Junior|Lead|Manager)/i);
  return seniorityMatch ? seniorityMatch[0] : 'Experience summary not found';
}

function extractEducation(text) {
  const educationKeywords = [
    'Bachelor', 'Master', 'MBA', 'PhD', 'B.Sc', 'M.Sc', 'Diploma', 'Associate', 'High School', 'University'
  ];
  const results = new Set();

  educationKeywords.forEach((keyword) => {
    const regex = new RegExp(`([A-Za-z0-9\s.,-]{0,60}${keyword}[A-Za-z0-9\s.,-]{0,60})`, 'gi');
    const match = text.match(regex);
    if (match) {
      match.forEach((entry) => results.add(entry.trim()));
    }
  });

  return Array.from(results).slice(0, 5);
}

function computeSkillFrequency(text) {
  const frequency = {};
  const lowerText = text.toLowerCase();

  skillKeywords.forEach((skill) => {
    const normalized = skill.toLowerCase();
    const regex = new RegExp(`\\b${normalized.replace(/[#.+]/g, '\\$&')}\\b`, 'gi');
    const match = lowerText.match(regex);
    if (match) {
      frequency[skill] = match.length;
    }
  });

  return frequency;
}

function analyzeResumeText(text) {
  const cleanedText = normalizeText(text);
  const skillFrequency = computeSkillFrequency(cleanedText);
  const skills = Object.keys(skillFrequency).sort((a, b) => skillFrequency[b] - skillFrequency[a]).slice(0, 15);

  const experience = extractExperience(cleanedText);
  const education = extractEducation(cleanedText);
  const summary = cleanedText.slice(0, 450) + (cleanedText.length > 450 ? '...' : '');
  const suggestions = [];

  if (skills.length < 5) {
    suggestions.push('Add more specific technical skills and keywords to improve visibility.');
  }
  if (!education.length) {
    suggestions.push('Include a clear education section with degree and institution details.');
  }
  if (!/project/i.test(cleanedText)) {
    suggestions.push('Add details about key projects you completed with measurable outcomes.');
  }
  if (!/(resume|cv)/i.test(cleanedText)) {
    suggestions.push('Use professional summary language to highlight your impact and accomplishments.');
  }

  return {
    text: cleanedText,
    skills,
    skillFrequency,
    experience,
    education,
    summary,
    suggestions
  };
}

module.exports = {
  parsePdf,
  parseDocx,
  analyzeResumeText
};
