const mongoose = require('mongoose');

const paperSchema = new mongoose.Schema({
  title:          { type: String, required: true },
  subject:        { type: mongoose.Schema.Types.ObjectId, ref: 'Subject', required: true },
  subjectCode:    { type: String },
  examType:       { type: String, enum: ['MID_TERM', 'END_TERM', 'UNIT_TEST', 'QUIZ', 'ASSIGNMENT', 'CUSTOM'], default: 'END_TERM' },
  duration:       { type: Number, required: true, comment: 'in minutes' },
  totalMarks:     { type: Number, required: true },
  passingMarks:   { type: Number },
  semester:       { type: Number },
  year:           { type: Number, default: () => new Date().getFullYear() },
  instructions:   [String],
  sections: [{
    sectionName:  { type: String, required: true },
    description:  { type: String },
    totalMarks:   { type: Number },
    questions: [{
      question:       { type: mongoose.Schema.Types.ObjectId, ref: 'Question' },
      questionNumber: { type: Number },
      marks:          { type: Number },
      isCompulsory:   { type: Boolean, default: true }
    }]
  }],
  marksDistribution: {
    easy:   { count: Number, marks: Number },
    medium: { count: Number, marks: Number },
    hard:   { count: Number, marks: Number }
  },
  bloomsDistribution: {
    REMEMBER:  Number,
    UNDERSTAND: Number,
    APPLY:     Number,
    ANALYZE:   Number,
    EVALUATE:  Number,
    CREATE:    Number
  },
  generationCriteria: { type: mongoose.Schema.Types.Mixed },
  status:         { type: String, enum: ['DRAFT', 'REVIEW', 'APPROVED', 'PUBLISHED'], default: 'DRAFT' },
  createdBy:      { type: mongoose.Schema.Types.ObjectId, ref: 'User' },
  approvedBy:     { type: mongoose.Schema.Types.ObjectId, ref: 'User' },
  exportUrls:     { pdf: String, word: String },
  isAIGenerated:  { type: Boolean, default: false }
}, { timestamps: true });

module.exports = mongoose.model('Paper', paperSchema);
