const mongoose = require('mongoose');

const ReportSchema = new mongoose.Schema({
  patientId: {
    type: String,
    required: true,
    index: true,
  },
  scanType: {
    type: String,
    required: true,
    enum: ['xray', 'skin', 'teeth'],
    index: true,
  },
  severity: {
    type: String,
    required: true,
    enum: ['Low', 'Medium', 'High'],
    index: true,
  },
  predictions: [
    {
      disease: String,
      probability: Number,
      index: Number,
      short_code: String
    }
  ],
  topPrediction: {
    disease: String,
    probability: Number
  },
  visualExplainability: {
    type: String, // Base64 data URI of the Grad-CAM image overlay
  },
  visualizedClass: {
    type: String,
  },
  affectedTooth: {
    universal_number: Number,
    fdi_number: String,
    palmer_notation: String,
    palmer_symbol: String,
    position_from_midline: Number,
    formula_letter: String,
    dentition: String,
    name: String,
    quadrant: String,
    arch: String,
    tooth_type: String,
    surface: String,
    clinical_diagnosis_location: String,
    spatial_coordinates: {
      centroid_x: Number,
      centroid_y: Number,
      relative_x: Number,
      relative_y: Number
    }
  },
  affectedTeeth: [
    {
      tooth_no: Number,
      name: String,
      severity: String,
      clinical_note: String
    }
  ],
  affectedToothFdi: {
    type: String,
    default: ''
  },
  aiHeading: {
    type: String,
    default: ''
  },
  aiDescription: {
    type: String,
    default: ''
  },
  isInconclusive: {
    type: Boolean,
    default: false
  },
  modelVersion: {
    type: String,
    default: 'resnet18-950bf4409f'
  },
  remarksAdvice: {
    type: String,
    default: ''
  },
  isSimulated: {
    type: Boolean,
    default: false,
  },
  clinicalAdvisory: {
    type: String,
    default: '',
  },
  doctorNotes: {
    type: String,
    default: '',
  },
  status: {
    type: String,
    default: 'Pending Review',
    enum: ['Pending Review', 'Reviewed'],
    index: true,
  },
  createdAt: {
    type: Date,
    default: Date.now,
    index: true,
  }
});

// Compound index for chronological querying per patient
ReportSchema.index({ patientId: 1, createdAt: -1 });

module.exports = mongoose.model('Report', ReportSchema);
