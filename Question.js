const mongoose = require('mongoose');

const questionSchema = new mongoose.Schema({
  subject:        { type: mongoose.Schema.Types.ObjectId, ref: 'Subject', required: true },
  subjectCode:    { type: String, required: true },
  unit:           { type: Number, required: true },
  topic:          { type: String, required: true },
  questionText:   { type: String, required: true },
  questionType:   {
    type: String,
    enum: ['MCQ', 'SHORT_ANSWER', 'LONG_ANSWER', 'CASE_STUDY', 'NUMERICAL'],
    required: true
  },
  difficulty:     { type: String, enum: ['EASY', 'MEDIUM', 'HARD'], required: true },
  bloomsLevel:    {
    type: String,
    enum: ['REMEMBER', 'UNDERSTAND', 'APPLY', 'ANALYZE', 'EVALUATE', 'CREATE'],
    required: true
  },
  marks:          { type: Number, required: true, min: 1 },
  options: [{
    label:      { type: String },
    text:       { type: String },
    isCorrect:  { type: Boolean, default: false }
  }],
  answer:         { type: String },
  explanation:    { type: String },
  tags:           [String],
  isAIGenerated:  { type: Boolean, default: false },
  usageCount:     { type: Number, default: 0 },
  lastUsed:       { type: Date },
  paperIds:       [{ type: mongoose.Schema.Types.ObjectId, ref: 'Paper' }],
  createdBy:      { type: mongoose.Schema.Types.ObjectId, ref: 'User' },
  isActive:       { type: Boolean, default: true }
}, { timestamps: true });

questionSchema.index({ subject: 1, unit: 1, difficulty: 1, questionType: 1 });
questionSchema.index({ subjectCode: 1 });
questionSchema.index({ bloomsLevel: 1 });

module.exports = mongoose.model('Question', questionSchema);
