import React, { useState, useEffect } from 'react';
import { getPatients, performTriageScan } from '../utils/api';
import { Upload, FileText, CheckCircle, ShieldAlert, Image as ImageIcon, FileCheck } from 'lucide-react';
import DentalScreeningReport from './DentalScreeningReport';

const TEETH_CLASSES = [
  "Calculus",
  "Caries",
  "Gingivitis",
  "Hypodontia",
  "Tooth Discoloration",
  "Ulcers"
];

export default function TeethTriage({ onScanComplete }) {
  const [patients, setPatients] = useState([]);
  const [selectedPatientId, setSelectedPatientId] = useState('');
  const [file, setFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchPatients = async () => {
      try {
        const data = await getPatients();
        setPatients(data || []);
        if (data && data.length > 0) {
          setSelectedPatientId(data[0].patientId);
        }
      } catch (err) {
        console.error("Failed to load patients", err);
      }
    };
    fetchPatients();
  }, []);

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile) {
      setFile(selectedFile);
      setPreviewUrl(URL.createObjectURL(selectedFile));
      setResult(null);
      setError('');
    }
  };

  const handleDragOver = (e) => {
    e.preventDefault();
  };

  const handleDrop = (e) => {
    e.preventDefault();
    const droppedFile = e.dataTransfer.files[0];
    if (droppedFile) {
      setFile(droppedFile);
      setPreviewUrl(URL.createObjectURL(droppedFile));
      setResult(null);
      setError('');
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!file || !selectedPatientId) {
      setError("Please select both a patient and an image file.");
      return;
    }

    try {
      setLoading(true);
      setError('');
      
      const formData = new FormData();
      formData.append('image', file);
      formData.append('patientId', selectedPatientId);
      formData.append('scanType', 'teeth');

      const response = await performTriageScan(formData);
      setResult(response.report);
      if (onScanComplete) {
        onScanComplete();
      }
    } catch (err) {
      setError(err.response?.data?.error || err.message || "Triage scan submission failed");
    } finally {
      setLoading(false);
    }
  };

  const handleLoadDemoReport = () => {
    const demoReport = {
      _id: 'rep_demo_2026_000001',
      reportNumber: 'RPT-2026-000001',
      patientId: selectedPatientId || 'PID-2026-000001',
      scanType: 'teeth',
      severity: 'Severe',
      topPrediction: { disease: 'Caries', probability: 0.094 },
      aiHeading: 'Inconclusive',
      aiDescription: 'Closest match is Hypodontia with a low model score of 34.7%. A dentist needs to examine this.',
      isInconclusive: true,
      affectedToothFdi: '16, 26, 36',
      affectedTeeth: [
        { tooth_no: 16, name: 'Upper right first molar', severity: 'Severe', clinical_note: 'Demo note' },
        { tooth_no: 26, name: 'Upper left first molar', severity: 'Moderate', clinical_note: 'No note' },
        { tooth_no: 36, name: 'Lower left first molar', severity: 'Mild', clinical_note: 'No note' }
      ],
      predictions: [
        { disease: 'Hypodontia', probability: 0.347 },
        { disease: 'Gingivitis', probability: 0.205 },
        { disease: 'Tooth Discoloration', probability: 0.133 },
        { disease: 'Calculus', probability: 0.114 },
        { disease: 'Ulcers', probability: 0.108 },
        { disease: 'Caries', probability: 0.094 }
      ],
      visualExplainability: previewUrl || '',
      clean_photo: previewUrl || '',
      modelVersion: 'resnet18-950bf4409f',
      remarksAdvice: 'Demo entry for testing the report layout.',
      dentistName: 'Dr. Demo Dentist',
      dentistReg: 'DEMO-0001',
      reviewTime: '28 Nov 2026, 04:11 pm',
      status: 'Reviewed',
      createdAt: new Date().toISOString()
    };
    setResult(demoReport);
  };

  const currentPatient = patients.find(p => p.patientId === selectedPatientId);

  // If result is generated, show the full Dental Screening Report (DentaScreen)
  if (result) {
    return (
      <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
        <DentalScreeningReport
          report={result}
          patient={currentPatient}
          onBack={() => setResult(null)}
        />
        <div style={{ textAlign: 'center', marginTop: '12px' }} className="no-print">
          <button
            onClick={() => { setResult(null); setFile(null); setPreviewUrl(null); }}
            style={{
              background: '#334155',
              color: '#ffffff',
              border: 'none',
              borderRadius: '6px',
              padding: '8px 20px',
              fontSize: '13px',
              cursor: 'pointer'
            }}
          >
            ← Upload Another Dental Photo
          </button>
        </div>
      </div>
    );
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h1 className="page-title">Dental Image Classification & Screening (ResNet-18)</h1>
        <button
          onClick={handleLoadDemoReport}
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '6px',
            background: '#0d9488',
            color: '#ffffff',
            border: 'none',
            borderRadius: '6px',
            padding: '8px 14px',
            fontSize: '12px',
            fontWeight: '600',
            cursor: 'pointer'
          }}
        >
          <FileCheck size={16} /> View DentaScreen Demo Report (RPT-2026-000001)
        </button>
      </div>

      <div className="triage-grid">
        {/* Left Card: Upload Form */}
        <div className="glass-card">
          <h3 style={{ marginBottom: '20px' }}>Upload Oral / Dental Photo</h3>
          <form onSubmit={handleSubmit}>
            
            {/* Patient Select */}
            <div className="form-group">
              <label>Target Patient Profile</label>
              {patients.length === 0 ? (
                <div style={{ fontSize: '13px', color: 'var(--color-medium)' }}>
                  No patients registered. Please go to the Triage Board first to register a patient.
                </div>
              ) : (
                <select 
                  value={selectedPatientId} 
                  onChange={(e) => setSelectedPatientId(e.target.value)}
                  disabled={loading}
                >
                  {patients.map((p) => (
                    <option key={p.patientId} value={p.patientId}>
                      {p.name} ({p.patientId}) - {p.gender}, Age {p.age}
                    </option>
                  ))}
                </select>
              )}
            </div>

            {/* Drag & Drop File Upload */}
            <div className="form-group" style={{ marginTop: '16px' }}>
              <label>Oral Image File</label>
              <div 
                className={`dropzone ${previewUrl ? 'has-preview' : ''}`}
                onDragOver={handleDragOver}
                onDrop={handleDrop}
                onClick={() => document.getElementById('teeth-file-input').click()}
                style={{ cursor: 'pointer' }}
              >
                <input 
                  type="file" 
                  id="teeth-file-input" 
                  accept="image/*" 
                  onChange={handleFileChange} 
                  style={{ display: 'none' }} 
                />
                
                {previewUrl ? (
                  <img src={previewUrl} alt="Preview" style={{ maxHeight: '180px', borderRadius: '8px', objectFit: 'contain' }} />
                ) : (
                  <>
                    <Upload size={32} className="upload-icon" />
                    <div>
                      <p style={{ fontWeight: '500' }}>Drag & Drop oral photo here</p>
                      <p style={{ fontSize: '12px', color: 'var(--color-text-secondary)', marginTop: '4px' }}>Supports PNG, JPG, JPEG (up to 10MB)</p>
                    </div>
                  </>
                )}
              </div>
            </div>

            {error && (
              <div style={{ color: 'var(--color-high)', fontSize: '13px', margin: '12px 0' }}>
                {error}
              </div>
            )}

            <button 
              type="submit" 
              className="btn-glow" 
              style={{ 
                width: '100%', 
                marginTop: '16px', 
                background: 'linear-gradient(135deg, #0d9488 0%, #0f766e 100%)', 
                boxShadow: '0 4px 14px 0 rgba(13, 148, 136, 0.3)' 
              }}
              disabled={loading || !file || patients.length === 0}
            >
              {loading ? "Classifying Dental Conditions..." : "Generate Dental Screening Report"}
            </button>
          </form>
        </div>

        {/* Right Card: Initial Information Card */}
        <div className="glass-card" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'center', textAlign: 'center', padding: '40px 24px', color: '#cbd5e1' }}>
          <span style={{ fontSize: '48px', marginBottom: '12px' }}>🦷</span>
          <h3 style={{ color: '#ffffff', fontSize: '18px', marginBottom: '8px' }}>DentaScreen Odontogram & Screening</h3>
          <p style={{ fontSize: '13px', color: '#94a3b8', maxWidth: '380px', lineHeight: '1.5' }}>
            Upload an oral photo to classify conditions across <strong>Calculus, Caries, Gingivitis, Hypodontia, Tooth Discoloration, and Ulcers</strong>.
            Generates the complete permanent teeth odontogram chart (FDI 11–48) and clinical report.
          </p>
          <div style={{ marginTop: '20px', padding: '12px 16px', borderRadius: '8px', background: 'rgba(13, 148, 136, 0.1)', border: '1px solid rgba(13, 148, 136, 0.3)', fontSize: '12px', color: '#2dd4bf' }}>
            ✓ Clean oral photo analysis (Grad-CAM removed)<br />
            ✓ Permanent teeth odontogram chart (ISO 3950)<br />
            ✓ Verified ResNet-18 model (93.9% test accuracy)
          </div>
        </div>
      </div>
    </div>
  );
}
