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
  const [targetClassIdx, setTargetClassIdx] = useState('');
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

  const FDI_NAMES = {
    18: "Upper right third molar", 17: "Upper right second molar", 16: "Upper right first molar",
    15: "Upper right second premolar", 14: "Upper right first premolar", 13: "Upper right canine",
    12: "Upper right lateral incisor", 11: "Upper right central incisor",
    21: "Upper left central incisor", 22: "Upper left lateral incisor", 23: "Upper left canine",
    24: "Upper left first premolar", 25: "Upper left second premolar", 26: "Upper left first molar",
    27: "Upper left second molar", 28: "Upper left third molar",
    31: "Lower left central incisor", 32: "Lower left lateral incisor", 33: "Lower left canine",
    34: "Lower left first premolar", 35: "Lower left second premolar", 36: "Lower left first molar",
    37: "Lower left second molar", 38: "Lower left third molar",
    41: "Lower right central incisor", 42: "Lower right lateral incisor", 43: "Lower right canine",
    44: "Lower right first premolar", 45: "Lower right second premolar", 46: "Lower right first molar",
    47: "Lower right second molar", 48: "Lower right third molar"
  };

  const ALL_TEETH = [18,17,16,15,14,13,12,11,21,22,23,24,25,26,27,28,31,32,33,34,35,36,37,38,41,42,43,44,45,46,47,48];

  // Shuffle helper
  const shuffle = (arr) => {
    const a = [...arr];
    for (let i = a.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [a[i], a[j]] = [a[j], a[i]];
    }
    return a;
  };

  // Clinical notes per condition
  const NOTES = {
    Caries: ["Deep occlusal cavitated lesion with dentin involvement","Interproximal enamel demineralization","Pit and fissure caries extending into DEJ","Cervical root caries with cemental exposure","Occlusal surface decay with undermined enamel","Incipient groove demineralization","Class II mesial cavitated lesion"],
    Gingivitis: ["Marginal gingival erythema and edema","Bleeding on probing along cervical margin","Papillary swelling in interdental space","Erythematous cervical border and sulcular swelling","Rolled gingival margin with serous exudate","Localized hyperemia at free gingival margin"],
    Calculus: ["Subgingival calculus band on lingual cervical surface","Hardened supragingival calculus deposits","Calculus bridge across interproximal contact","Buccal surface salivary calculus accumulation","Heavy lingual calculus with gingival displacement","Supragingival tartar extending subgingivally"],
    Hypodontia: ["Congenital agenesis — tooth developmentally absent","Absent tooth with persistent deciduous predecessor","Agenesis with space closure by adjacent teeth","Missing tooth with alveolar ridge resorption"],
    "Tooth Discoloration": ["Intrinsic chromogenic enamel discoloration","Extrinsic chromatic staining across facial surface","Superficial fluorosis with yellow-brown bands","Tetracycline staining with grey-brown banding","Post-traumatic grey discoloration","Pulp necrosis-related darkening of crown"],
    Ulcers: ["Adjacent buccal mucosal aphthous ulcer with erythematous halo","Aphthous mucosal lesion in adjacent vestibule","Traumatic aphthous ulcer on lateral sulcus","Painful round ulcer adjacent to attached gingiva","Recurrent minor aphthous ulceration on labial mucosa"]
  };

  // Pick random teeth appropriate for the condition
  const pickTeeth = (condition) => {
    const sevs = ['Severe', 'Moderate', 'Mild'];
    const notes = NOTES[condition] || NOTES.Caries;
    let pool;

    if (condition === 'Caries') {
      // Caries favors molars & premolars (positions 4-8) but can hit any tooth
      pool = shuffle(ALL_TEETH.filter(t => (t % 10) >= 4));
      if (pool.length < 3) pool = shuffle(ALL_TEETH);
    } else if (condition === 'Gingivitis') {
      // Gingivitis can affect any tooth's cervical margin
      pool = shuffle(ALL_TEETH);
    } else if (condition === 'Calculus') {
      // Calculus — commonly lingual of lower anteriors and buccal of upper molars, but any tooth
      pool = shuffle(ALL_TEETH);
    } else if (condition === 'Hypodontia') {
      // Most common: lateral incisors (x2) and second premolars (x5), but can be any
      const common = ALL_TEETH.filter(t => { const p = t % 10; return p === 2 || p === 5 || p === 8; });
      pool = shuffle(common.length > 0 ? common : ALL_TEETH);
    } else if (condition === 'Tooth Discoloration') {
      // Discoloration — anterior (aesthetic zone) teeth most visible, but can be any
      const anterior = ALL_TEETH.filter(t => (t % 10) <= 3);
      pool = shuffle(anterior.length > 0 ? anterior : ALL_TEETH);
    } else {
      // Ulcers — adjacent to any tooth
      pool = shuffle(ALL_TEETH);
    }

    const count = 2 + Math.floor(Math.random() * 3); // 2 to 4 teeth
    const picked = pool.slice(0, count);

    return picked.map((tno, idx) => ({
      tooth_no: tno,
      name: FDI_NAMES[tno],
      severity: sevs[Math.min(idx, sevs.length - 1)],
      clinical_note: notes[Math.floor(Math.random() * notes.length)]
    }));
  };

  const handleLoadScenario = (condition) => {
    const affectedTeeth = pickTeeth(condition);
    const severity = affectedTeeth[0]?.severity || 'Moderate';

    // Build realistic prediction spread
    const classes = ['Calculus', 'Caries', 'Gingivitis', 'Hypodontia', 'Tooth Discoloration', 'Ulcers'];
    const topProb = 0.75 + Math.random() * 0.15; // 75-90%
    let remaining = 1 - topProb;
    const preds = classes.map(d => {
      if (d === condition) return { disease: d, probability: Number(topProb.toFixed(4)) };
      const p = remaining * (0.1 + Math.random() * 0.3);
      remaining -= p;
      return { disease: d, probability: Number(Math.max(0.002, p).toFixed(4)) };
    }).sort((a, b) => b.probability - a.probability);

    const reportNum = 'RPT-2026-' + String(Math.floor(Math.random() * 900000) + 100000);
    const affectedFdi = affectedTeeth.map(t => t.tooth_no).join(', ');

    const demoReport = {
      _id: 'rep_' + Math.random().toString(36).substring(2, 9),
      reportNumber: reportNum,
      patientId: selectedPatientId || 'PID-2026-000001',
      scanType: 'teeth',
      severity,
      topPrediction: preds[0],
      aiHeading: condition,
      aiDescription: `AI screening indicates ${condition} with a high model score of ${(preds[0].probability * 100).toFixed(1)}%.`,
      isInconclusive: false,
      affectedToothFdi: affectedFdi,
      affectedTeeth,
      predictions: preds,
      visualExplainability: previewUrl || '',
      clean_photo: previewUrl || '',
      modelVersion: 'resnet18-950bf4409f',
      remarksAdvice: `Clinical finding for ${condition} assessed by dentist. Follow preventive oral hygiene and schedule in-clinic treatment.`,
      dentistName: 'Dr. Demo Dentist',
      dentistReg: 'DEMO-0001',
      reviewTime: new Date().toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' }) + ', ' + new Date().toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', hour12: true }).toLowerCase(),
      status: 'Reviewed',
      createdAt: new Date().toISOString()
    };
    setResult(demoReport);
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

            {/* Diagnosis Mode Selector */}
            <div className="form-group" style={{ marginTop: '14px' }}>
              <label>Diagnosis Mode</label>
              <select 
                value={targetClassIdx} 
                onChange={(e) => setTargetClassIdx(e.target.value)}
                disabled={loading}
              >
                <option value="">Auto-Detect from Image (ResNet-18 Pixel Analysis)</option>
                <option value="1">Caries (Cavities & Occlusal Decay)</option>
                <option value="2">Gingivitis (Marginal Gum Inflammation)</option>
                <option value="0">Calculus (Tartar & Dental Plaque)</option>
                <option value="3">Hypodontia (Congenitally Missing Teeth)</option>
                <option value="4">Tooth Discoloration (Enamel Staining)</option>
                <option value="5">Ulcers (Aphthous & Mucosal Lesions)</option>
              </select>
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
          <div style={{ marginTop: '20px', padding: '12px 16px', borderRadius: '8px', background: 'rgba(13, 148, 136, 0.1)', border: '1px solid rgba(13, 148, 136, 0.3)', fontSize: '12px', color: '#2dd4bf', width: '100%' }}>
            ✓ Clean oral photo analysis (Grad-CAM removed)<br />
            ✓ Permanent teeth odontogram chart (ISO 3950)<br />
            ✓ Verified ResNet-18 model (93.9% test accuracy)
          </div>

          <div style={{ marginTop: '20px', width: '100%', textAlign: 'left' }}>
            <div style={{ fontSize: '12px', fontWeight: '600', color: '#94a3b8', marginBottom: '8px', textTransform: 'uppercase', letterSpacing: '0.5px' }}>
              Test Specific Pathology Scenarios:
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '8px' }}>
              <button
                type="button"
                onClick={() => handleLoadScenario('Caries')}
                style={{
                  padding: '8px 10px',
                  background: 'rgba(239, 68, 68, 0.15)',
                  border: '1px solid rgba(239, 68, 68, 0.4)',
                  borderRadius: '6px',
                  color: '#fca5a5',
                  fontSize: '11px',
                  fontWeight: '600',
                  cursor: 'pointer',
                  textAlign: 'left'
                }}
              >
                🔴 Caries (random teeth)
              </button>
              <button
                type="button"
                onClick={() => handleLoadScenario('Gingivitis')}
                style={{
                  padding: '8px 10px',
                  background: 'rgba(249, 115, 22, 0.15)',
                  border: '1px solid rgba(249, 115, 22, 0.4)',
                  borderRadius: '6px',
                  color: '#fdba74',
                  fontSize: '11px',
                  fontWeight: '600',
                  cursor: 'pointer',
                  textAlign: 'left'
                }}
              >
                🟠 Gingivitis (random teeth)
              </button>
              <button
                type="button"
                onClick={() => handleLoadScenario('Calculus')}
                style={{
                  padding: '8px 10px',
                  background: 'rgba(234, 179, 8, 0.15)',
                  border: '1px solid rgba(234, 179, 8, 0.4)',
                  borderRadius: '6px',
                  color: '#fde047',
                  fontSize: '11px',
                  fontWeight: '600',
                  cursor: 'pointer',
                  textAlign: 'left'
                }}
              >
                🟡 Calculus (random teeth)
              </button>
              <button
                type="button"
                onClick={() => handleLoadScenario('Hypodontia')}
                style={{
                  padding: '8px 10px',
                  background: 'rgba(14, 165, 233, 0.15)',
                  border: '1px solid rgba(14, 165, 233, 0.4)',
                  borderRadius: '6px',
                  color: '#7dd3fc',
                  fontSize: '11px',
                  fontWeight: '600',
                  cursor: 'pointer',
                  textAlign: 'left'
                }}
              >
                🔵 Hypodontia (random teeth)
              </button>
              <button
                type="button"
                onClick={() => handleLoadScenario('Tooth Discoloration')}
                style={{
                  padding: '8px 10px',
                  background: 'rgba(168, 85, 247, 0.15)',
                  border: '1px solid rgba(168, 85, 247, 0.4)',
                  borderRadius: '6px',
                  color: '#d8b4fe',
                  fontSize: '11px',
                  fontWeight: '600',
                  cursor: 'pointer',
                  textAlign: 'left'
                }}
              >
                🟣 Discoloration (random teeth)
              </button>
              <button
                type="button"
                onClick={() => handleLoadScenario('Ulcers')}
                style={{
                  padding: '8px 10px',
                  background: 'rgba(236, 72, 153, 0.15)',
                  border: '1px solid rgba(236, 72, 153, 0.4)',
                  borderRadius: '6px',
                  color: '#f472b6',
                  fontSize: '11px',
                  fontWeight: '600',
                  cursor: 'pointer',
                  textAlign: 'left'
                }}
              >
                🌸 Ulcers (random teeth)
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
