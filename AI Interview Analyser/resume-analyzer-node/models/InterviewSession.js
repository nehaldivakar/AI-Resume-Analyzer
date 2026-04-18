const mongoose = require('mongoose');

const messageSchema = new mongoose.Schema({
  role: {
    type: String,
    enum: ['user', 'ai', 'system'],
    required: true
  },
  text: {
    type: String,
    required: true
  },
  questionIndex: {
    type: Number,
    default: null
  },
  score: {
    type: Number,
    min: 0,
    max: 5,
    default: null
  },
  feedback: {
    type: String,
    default: ''
  },
  createdAt: {
    type: Date,
    default: Date.now
  }
});

const interviewSessionSchema = new mongoose.Schema({
  userId: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User',
    required: true
  },
  language: {
    type: String,
    required: true
  },
  questions: {
    type: [String],
    default: []
  },
  messages: {
    type: [messageSchema],
    default: []
  },
  completed: {
    type: Boolean,
    default: false
  },
  totalScore: {
    type: Number,
    default: 0
  },
  report: {
    strengths: [String],
    weakAreas: [String],
    suggestions: [String],
    recommendedTopics: [String]
  },
  createdAt: {
    type: Date,
    default: Date.now
  },
  updatedAt: {
    type: Date,
    default: Date.now
  }
});

interviewSessionSchema.pre('save', function (next) {
  this.updatedAt = Date.now();
  next();
});

module.exports = mongoose.model('InterviewSession', interviewSessionSchema);

