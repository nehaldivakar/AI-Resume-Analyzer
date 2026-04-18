const mongoose = require('mongoose');

const resumeAnalysisSchema = new mongoose.Schema({
  userId: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User',
    required: true
  },
  fileName: {
    type: String,
    required: true
  },
  text: {
    type: String,
    required: true
  },
  skills: {
    type: [String],
    default: []
  },
  skillFrequency: {
    type: Map,
    of: Number,
    default: {}
  },
  experience: {
    type: String,
    default: ''
  },
  education: {
    type: [String],
    default: []
  },
  summary: {
    type: String,
    default: ''
  },
  suggestions: {
    type: [String],
    default: []
  },
  createdAt: {
    type: Date,
    default: Date.now
  }
});

module.exports = mongoose.model('ResumeAnalysis', resumeAnalysisSchema);
