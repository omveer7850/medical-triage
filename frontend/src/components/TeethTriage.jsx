import React, { useState, useEffect } from 'react';
import { getPatients, performTriageScan } from '../utils/api';
import { Upload, FileText, CheckCircle, ShieldAlert, Image as ImageIcon } from 'lucide-react';

const TEETH_CLASSES = [
  "Dental Calculus",
  "Dental Caries (Tooth Decay)",
  "Gingivitis (Gum Inflammation)",
  "Mouth Ulcer",
  "Tooth Discoloration",
  "Hypodontia (Missing Teeth)"
];

export default function TeethTriage({ onScanComplete }) {
  const [patients, setPatients] = useState([]);
  const [selectedPatientId, setSelectedPatientId] = useState('');
  const [file, setFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [targetClassIdx, setTargetClassIdx] = useState('');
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
      if (targetClassIdx !== '') {
        formData.append('targetClassIdx', targetClassIdx);
      }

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

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
      <h1 className="page-title">Dental Image Analysis & Triage Module</h1>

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
                  className="form-control"
                >
                  {patients.map(p => (
                    <option key={p.patientId} value={p.patientId}>
                      {p.name} ({p.patientId}, Age {p.age})
                    </option>
                  ))}
                </select>
              )}
            </div>

            {/* Target Class (Grad-CAM) */}
            <div className="form-group">
              <label>Focus Dental Condition for Grad-CAM (Optional)</label>
              <select 
                value={targetClassIdx} 
                onChange={(e) => setTargetClassIdx(e.target.value)} 
                className="form-control"
              >
                <option value="">Auto (Visualize Highest Probability Pathology)</option>
                {TEETH_CLASSES.map((name, idx) => (
                  <option key={idx} value={idx}>{name}</option>
                ))}
              </select>
            </div>

            {/* File Drag & Drop Box */}
            <div className="form-group" style={{ marginTop: '16px' }}>
              <label>Oral Scan Image File</label>
              <div 
                className="upload-container" 
                onDragOver={handleDragOver}
                onDrop={handleDrop}
                onClick={() => document.getElementById('teeth-file-input').click()}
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
                background: 'linear-gradient(135deg, #fbbf24 0%, #d97706 100%)', 
                boxShadow: '0 4px 14px 0 rgba(245, 158, 11, 0.3)' 
              }}
              disabled={loading || !file || patients.length === 0}
            >
              {loading ? "Running Dental AI Inference..." : "Submit for Dental Triage"}
            </button>
          </form>
        </div>

        {/* Right Card: Result Display */}
        <div>
          {result ? (
            <div className="glass-card" style={{ border: `1px solid ${result.severity === 'High' ? 'rgba(239, 68, 68, 0.3)' : result.severity === 'Medium' ? 'rgba(245, 158, 11, 0.3)' : 'rgba(255, 255, 255, 0.08)'}` }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
                <h3>Inference Results</h3>
                <span className={`badge ${result.severity.toLowerCase()}`}>
                  {result.severity} Risk
                </span>
              </div>

              {/* Image Split - Mask2Former Instance Mask (No Grad-CAM) */}
              <div className="image-display-grid">
                <div className="image-box">
                  {previewUrl && <img src={previewUrl} alt="Original input" />}
                  <div className="image-label">Original Input</div>
                </div>
                <div className="image-box">
                  {result.visualExplainability ? (
                    <img src={result.visualExplainability} alt="Mask2Former segmentation mask" />
                  ) : (
                    <div style={{ padding: '20px', textAlign: 'center', color: 'var(--color-text-muted)', fontSize: '13px' }}>Generating segmentation mask...</div>
                  )}
                  <div className="image-label">Mask2Former ResNet-50: {result.visualizedClass || result.topPrediction?.disease}</div>
                </div>
              </div>

              {/* Major Tooth Identification Systems (Lecture 3 - Dental Anatomy) */}
              {(result.affected_tooth || result.affectedTooth) && (() => {
                const tooth = result.affected_tooth || result.affectedTooth;
                return (
                  <div style={{ 
                    marginTop: '20px', 
                    padding: '16px', 
                    borderRadius: '10px', 
                    background: 'rgba(245, 158, 11, 0.08)', 
                    border: '1px solid rgba(245, 158, 11, 0.3)' 
                  }}>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '10px' }}>
                      <h4 style={{ color: '#fbbf24', margin: 0, display: 'flex', alignItems: 'center', gap: '8px' }}>
                        <span>🦷</span> Tooth Identification & Numbering Systems
                      </h4>
                      <span style={{ 
                        fontSize: '11px', 
                        fontWeight: '600', 
                        padding: '2px 8px', 
                        borderRadius: '6px', 
                        background: 'rgba(245, 158, 11, 0.2)', 
                        color: '#fbbf24' 
                      }}>
                        Lecture 3: Dental Anatomy
                      </span>
                    </div>

                    {/* Three Major Tooth Numbering Systems Comparison Cards */}
                    <div style={{ 
                      display: 'grid', 
                      gridTemplateColumns: 'repeat(3, 1fr)', 
                      gap: '8px', 
                      marginBottom: '12px' 
                    }}>
                      <div style={{ background: 'rgba(0,0,0,0.3)', padding: '8px 10px', borderRadius: '8px', border: '1px solid rgba(255,255,255,0.06)' }}>
                        <div style={{ fontSize: '10px', color: '#94a3b8', textTransform: 'uppercase', letterSpacing: '0.5px' }}>1. Universal (UTNS)</div>
                        <div style={{ fontSize: '18px', fontWeight: '700', color: '#fbbf24', marginTop: '2px' }}>
                          #{tooth.universal_number}
                        </div>
                        <div style={{ fontSize: '10px', color: '#cbd5e1' }}>ADA System (1–32)</div>
                      </div>

                      <div style={{ background: 'rgba(0,0,0,0.3)', padding: '8px 10px', borderRadius: '8px', border: '1px solid rgba(255,255,255,0.06)' }}>
                        <div style={{ fontSize: '10px', color: '#94a3b8', textTransform: 'uppercase', letterSpacing: '0.5px' }}>2. Zsigmondy-Palmer</div>
                        <div style={{ fontSize: '18px', fontWeight: '700', color: '#38bdf8', marginTop: '2px' }}>
                          {tooth.palmer_notation || `${tooth.position_from_midline || 1}${tooth.palmer_symbol || '┘'}`}
                        </div>
                        <div style={{ fontSize: '10px', color: '#cbd5e1' }}>Symbolic Quadrant</div>
                      </div>

                      <div style={{ background: 'rgba(0,0,0,0.3)', padding: '8px 10px', borderRadius: '8px', border: '1px solid rgba(255,255,255,0.06)' }}>
                        <div style={{ fontSize: '10px', color: '#94a3b8', textTransform: 'uppercase', letterSpacing: '0.5px' }}>3. FDI Two-Digit</div>
                        <div style={{ fontSize: '18px', fontWeight: '700', color: '#4ade80', marginTop: '2px' }}>
                          {tooth.fdi_number}
                        </div>
                        <div style={{ fontSize: '10px', color: '#cbd5e1' }}>ISO 3950 / WHO</div>
                      </div>
                    </div>

                    <div style={{ fontSize: '15px', fontWeight: '600', color: '#fff', marginBottom: '6px' }}>
                      <span style={{ 
                        display: 'inline-block',
                        background: 'rgba(56, 189, 248, 0.2)',
                        color: '#38bdf8',
                        padding: '1px 6px',
                        borderRadius: '4px',
                        fontSize: '11px',
                        fontWeight: '700',
                        marginRight: '6px'
                      }}>
                        Formula: {tooth.formula_letter || (tooth.name?.includes('Incisor') ? 'I' : tooth.name?.includes('Canine') ? 'C' : tooth.name?.includes('Premolar') ? 'P' : 'M')}
                      </span>
                      {tooth.name}
                    </div>

                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px', fontSize: '12px', color: 'var(--color-text-secondary)', marginTop: '8px' }}>
                      <div><strong style={{ color: '#e2e8f0' }}>Arch:</strong> {tooth.arch}</div>
                      <div><strong style={{ color: '#e2e8f0' }}>Quadrant:</strong> {tooth.quadrant}</div>
                      <div style={{ gridColumn: 'span 2' }}>
                        <strong style={{ color: '#e2e8f0' }}>Affected Anatomical Surface:</strong> {tooth.surface}
                      </div>
                    </div>

                    <div style={{ 
                      marginTop: '10px', 
                      padding: '8px 10px', 
                      borderRadius: '6px', 
                      background: 'rgba(0,0,0,0.25)', 
                      fontSize: '12px', 
                      color: '#fef3c7' 
                    }}>
                      📍 <strong>Mask2Former Clinical Diagnosis:</strong> {tooth.clinical_diagnosis_location}
                    </div>
                  </div>
                );
              })()}

              {/* Predictions Summary */}
              <div style={{ marginTop: '24px' }}>
                <h4 style={{ marginBottom: '12px' }}>Diagnostic Probabilities</h4>
                <div className="prediction-list">
                  {result.predictions
                    .slice()
                    .sort((a, b) => b.probability - a.probability)
                    .map((pred, i) => (
                      <div key={i} className="prediction-row">
                        <div className="prediction-label">
                          <span>{pred.disease}</span>
                          <span style={{ fontWeight: '600' }}>{(pred.probability * 100).toFixed(2)}%</span>
                        </div>
                        <div className="prediction-bar-bg">
                          <div 
                            className="prediction-bar-fill" 
                            style={{ 
                              width: `${pred.probability * 100}%`,
                              background: 'linear-gradient(90deg, #d97706, #fbbf24)' 
                            }} 
                          />
                        </div>
                      </div>
                    ))}
                </div>
              </div>
            </div>
          ) : (
            <div className="glass-card" style={{ textAlign: 'center', padding: '120px 20px', color: 'var(--color-text-muted)', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: '12px' }}>
              <ImageIcon size={40} strokeWidth={1.5} color="var(--color-text-muted)" />
              <div>
                <h3>Analysis Results Pending</h3>
                <p style={{ fontSize: '13px', marginTop: '6px' }}>Select patient details, upload a dental scan/photo, and run the classifier to generate diagnostic probabilities, Mask2Former instance segmentation masks, and full tooth nomenclature.</p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
