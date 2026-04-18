const express = require('express');
const multer = require('multer');
const ResumeAnalysis = require('../models/ResumeAnalysis');
const { parsePdf, parseDocx, analyzeResumeText } = require('../utils/fileParser');

const router = express.Router();
const storage = multer.memoryStorage();
const upload = multer({
  storage,
  limits: { fileSize: 10 * 1024 * 1024 }
});

router.post('/upload', upload.single('resume'), async (req, res) => {
  try {
    if (!req.file) {
      return res.status(400).json({ success: false, message: 'Resume file is required.' });
    }

    const extension = req.file.originalname.split('.').pop().toLowerCase();
    let text = '';

    if (extension === 'pdf') {
      text = await parsePdf(req.file.buffer);
    } else if (extension === 'docx') {
      text = await parseDocx(req.file.buffer);
    } else {
      return res.status(400).json({ success: false, message: 'Unsupported file type. Use PDF or DOCX.' });
    }

    const analysis = analyzeResumeText(text);
    await ResumeAnalysis.create({
      userId: req.user.id,
      fileName: req.file.originalname,
      text,
      skills: analysis.skills,
      skillFrequency: analysis.skillFrequency,
      experience: analysis.experience,
      education: analysis.education,
      summary: analysis.summary,
      suggestions: analysis.suggestions
    });

    res.json({ success: true, fileName: req.file.originalname, analysis });
  } catch (error) {
    console.error('Resume upload error:', error);
    res.status(500).json({ success: false, message: 'Unable to analyze resume.' });
  }
});

module.exports = router;
