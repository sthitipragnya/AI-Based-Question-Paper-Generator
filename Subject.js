const mongoose = require('mongoose');

const subjectSchema = new mongoose.Schema({
  name:        { type: String, required: true, trim: true },
  code:        { type: String, required: true, unique: true, uppercase: true },
  department:  { type: String, required: true },
  semester:    { type: Number, required: true, min: 1, max: 10 },
  credits:     { type: Number, default: 3 },
  description: { type: String },
  units: [{
    unitNumber: { type: Number, required: true },
    title:      { type: String, required: true },
    topics:     [String],
    hours:      { type: Number, default: 10 }
  }],
  createdBy:   { type: mongoose.Schema.Types.ObjectId, ref: 'User' },
  isActive:    { type: Boolean, default: true }
}, { timestamps: true });

module.exports = mongoose.model('Subject', subjectSchema);
