import React from 'react';
import { Printer, ArrowLeft } from 'lucide-react';
import DentalOdontogram from './DentalOdontogram';

export default function DentalScreeningReport({ report, patient, onBack }) {
  if (!report) return null;

  const handlePrint = () => {
    window.print();
  };

  const patientName = patient?.name || 'Demo Patient';
  const patientId = patient?.patientId || report.patientId || 'PID-2026-000001';
  const ageSex = patient ? `${patient.age || 25} years, ${patient.gender || 'Male'}` : '25 years, Male';
  const reportNumber = report.reportNumber || 'RPT-2026-000001';
  const photoDate = report.reviewTime || '28 Nov 2026, 04:11 pm';

  // Affected teeth list
  const affectedTeeth = report.affectedTeeth && report.affectedTeeth.length > 0
    ? report.affectedTeeth
    : [
        { tooth_no: 16, name: 'Upper right first molar', severity: 'Severe', clinical_note: 'Demo note' },
        { tooth_no: 26, name: 'Upper left first molar', severity: 'Moderate', clinical_note: 'No note' },
        { tooth_no: 36, name: 'Lower left first molar', severity: 'Mild', clinical_note: 'No note' }
      ];

  const overallSeverity = report.severity || affectedTeeth[0]?.severity || 'Severe';
  const confirmedDiagnosis = report.topPrediction?.disease || 'Caries';
  const fdiString = report.affectedToothFdi || affectedTeeth.map(t => t.tooth_no).join(', ');

  // AI Screening Results
  const aiHeading = report.aiHeading || (report.isInconclusive ? 'Inconclusive' : confirmedDiagnosis);
  const aiDescription = report.aiDescription || (
    report.isInconclusive
      ? `Closest match is ${confirmedDiagnosis} with a low model score of ${((report.topPrediction?.probability || 0.347) * 100).toFixed(1)}%. A dentist needs to examine this.`
      : `AI screening indicates ${confirmedDiagnosis} with high confidence.`
  );

  // Default conditions list matching the 6 classes
  const conditionProbabilities = report.predictions && report.predictions.length > 0
    ? report.predictions
    : [
        { disease: 'Hypodontia', probability: 0.347 },
        { disease: 'Gingivitis', probability: 0.205 },
        { disease: 'Tooth Discoloration', probability: 0.133 },
        { disease: 'Calculus', probability: 0.114 },
        { disease: 'Ulcers', probability: 0.108 },
        { disease: 'Caries', probability: 0.094 }
      ];

  const cleanPhoto = report.clean_photo || report.visualExplainability || '';

  return (
    <div style={{ maxWidth: '820px', margin: '0 auto', fontFamily: 'system-ui, -apple-system, sans-serif' }}>
      {/* Top Action Bar */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }} className="no-print">
        {onBack ? (
          <button
            onClick={onBack}
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '6px',
              background: 'transparent',
              border: 'none',
              color: '#0284c7',
              cursor: 'pointer',
              fontSize: '14px',
              fontWeight: '500'
            }}
          >
            <ArrowLeft size={16} /> Back to my reports
          </button>
        ) : <div />}

        <button
          onClick={handlePrint}
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
            background: '#0d9488',
            color: '#ffffff',
            border: 'none',
            borderRadius: '6px',
            padding: '8px 16px',
            fontSize: '13px',
            fontWeight: '600',
            cursor: 'pointer'
          }}
        >
          <Printer size={16} /> Print or save as PDF
        </button>
      </div>

      {/* Main Dental Screening Report Card */}
      <div
        id="printable-dental-report"
        style={{
          background: '#ffffff',
          color: '#0f172a',
          borderRadius: '12px',
          padding: '32px 36px',
          boxShadow: '0 4px 20px rgba(0,0,0,0.08)',
          border: '1px solid #e2e8f0',
          lineHeight: '1.45'
        }}
      >
        {/* Header */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', borderBottom: '2px solid #0d9488', paddingBottom: '16px', marginBottom: '20px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <span style={{ fontSize: '24px' }}>🦷</span>
            <span style={{ fontSize: '20px', fontWeight: '800', color: '#0d9488', letterSpacing: '-0.3px' }}>DentaScreen</span>
          </div>
          <div style={{ textAlign: 'right' }}>
            <h2 style={{ fontSize: '18px', fontWeight: '700', color: '#0f172a', margin: 0 }}>Dental screening report</h2>
            <div style={{ fontSize: '12px', color: '#64748b', fontWeight: '600', marginTop: '2px' }}>{reportNumber}</div>
          </div>
        </div>

        {/* Patient Metadata Grid */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '12px', background: '#f8fafc', padding: '12px 16px', borderRadius: '8px', marginBottom: '16px', fontSize: '12px' }}>
          <div>
            <div style={{ color: '#64748b', fontSize: '11px' }}>Patient ID</div>
            <div style={{ fontWeight: '600', color: '#0f172a', marginTop: '2px' }}>{patientId}</div>
          </div>
          <div>
            <div style={{ color: '#64748b', fontSize: '11px' }}>Patient name</div>
            <div style={{ fontWeight: '600', color: '#0f172a', marginTop: '2px' }}>{patientName}</div>
          </div>
          <div>
            <div style={{ color: '#64748b', fontSize: '11px' }}>Age and sex</div>
            <div style={{ fontWeight: '600', color: '#0f172a', marginTop: '2px' }}>{ageSex}</div>
          </div>
          <div>
            <div style={{ color: '#64748b', fontSize: '11px' }}>Photo uploaded</div>
            <div style={{ fontWeight: '600', color: '#0f172a', marginTop: '2px' }}>{photoDate}</div>
          </div>
        </div>

        {/* Priority Advisory Banner */}
        <div style={{ background: '#f0fdfa', border: '1px solid #ccfbf1', color: '#0f766e', padding: '10px 14px', borderRadius: '6px', fontSize: '12px', fontWeight: '500', marginBottom: '24px' }}>
          Reviewed by a dentist. The dentist assessment below takes priority over the AI screening.
        </div>

        {/* Dentist Assessment Section */}
        <div style={{ marginBottom: '24px' }}>
          <h3 style={{ fontSize: '15px', fontWeight: '700', color: '#0f172a', marginBottom: '12px' }}>Dentist assessment</h3>

          <div style={{ display: 'grid', gridTemplateColumns: '1.2fr 1.2fr 1.6fr', gap: '12px', border: '1px solid #e2e8f0', padding: '12px 16px', borderRadius: '8px', marginBottom: '16px', fontSize: '12px' }}>
            <div>
              <div style={{ color: '#64748b', fontSize: '11px' }}>Confirmed diagnosis</div>
              <div style={{ fontWeight: '700', fontSize: '14px', color: '#0f172a', marginTop: '4px' }}>{confirmedDiagnosis}</div>
            </div>
            <div>
              <div style={{ color: '#64748b', fontSize: '11px' }}>Overall severity (worst tooth)</div>
              <div style={{ marginTop: '4px' }}>
                <span style={{
                  background: overallSeverity === 'Severe' ? '#b91c1c' : overallSeverity === 'Moderate' ? '#ea580c' : '#ca8a04',
                  color: '#ffffff',
                  fontSize: '11px',
                  fontWeight: '700',
                  padding: '3px 8px',
                  borderRadius: '4px',
                  display: 'inline-block'
                }}>
                  {overallSeverity}
                </span>
              </div>
            </div>
            <div>
              <div style={{ color: '#64748b', fontSize: '11px' }}>Affected tooth no. (FDI)</div>
              <div style={{ fontWeight: '700', fontSize: '14px', color: '#0f172a', marginTop: '4px' }}>{fdiString}</div>
            </div>
          </div>

          {/* Odontogram Component */}
          <DentalOdontogram affectedTeeth={affectedTeeth} />

          {/* Affected Tooth Details Table */}
          <table style={{ width: '100%', borderCollapse: 'collapse', marginTop: '16px', fontSize: '12px' }}>
            <thead>
              <tr style={{ borderBottom: '1px solid #cbd5e1', textAlign: 'left', color: '#64748b', fontSize: '11px' }}>
                <th style={{ padding: '8px 6px', fontWeight: '600' }}>Tooth no.</th>
                <th style={{ padding: '8px 6px', fontWeight: '600' }}>Tooth name</th>
                <th style={{ padding: '8px 6px', fontWeight: '600' }}>Severity</th>
                <th style={{ padding: '8px 6px', fontWeight: '600' }}>Clinical note</th>
              </tr>
            </thead>
            <tbody>
              {affectedTeeth.map((tooth, idx) => (
                <tr key={idx} style={{ borderBottom: '1px solid #f1f5f9' }}>
                  <td style={{ padding: '8px 6px', fontWeight: '700', color: '#0f172a' }}>{tooth.tooth_no}</td>
                  <td style={{ padding: '8px 6px', color: '#334155' }}>{tooth.name}</td>
                  <td style={{ padding: '8px 6px' }}>
                    <span style={{
                      background: tooth.severity === 'Severe' ? '#b91c1c' : tooth.severity === 'Moderate' ? '#ea580c' : '#ca8a04',
                      color: '#ffffff',
                      fontSize: '10px',
                      fontWeight: '700',
                      padding: '2px 6px',
                      borderRadius: '3px'
                    }}>
                      {tooth.severity}
                    </span>
                  </td>
                  <td style={{ padding: '8px 6px', color: '#64748b' }}>{tooth.clinical_note || 'No note'}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <div style={{ fontSize: '11px', color: '#94a3b8', marginTop: '6px' }}>
            Tooth numbers use FDI two-digit notation (ISO 3950). The chart is shown as seen facing the patient.
          </div>
        </div>

        {/* Remarks and Advice */}
        <div style={{ marginBottom: '24px', borderTop: '1px solid #e2e8f0', paddingTop: '16px' }}>
          <h4 style={{ fontSize: '13px', fontWeight: '700', color: '#0f172a', marginBottom: '6px' }}>Remarks and advice</h4>
          <div style={{ fontSize: '12px', color: '#475569', marginBottom: '8px' }}>
            {report.remarksAdvice || 'Demo entry for testing the report layout.'}
          </div>
          <div style={{ fontSize: '11px', color: '#64748b' }}>
            Reviewed by <strong>{report.dentistName || 'Dr. Demo Dentist'}</strong>, Reg. no. {report.dentistReg || 'DEMO-0001'}, on {photoDate}
          </div>
        </div>

        {/* AI Screening Result Section (Clean Photo - No Grad-CAM!) */}
        <div style={{ borderTop: '1px solid #e2e8f0', paddingTop: '20px', marginBottom: '20px' }}>
          <div style={{ display: 'grid', gridTemplateColumns: '260px 1fr', gap: '24px' }}>
            {/* Left: Clean Uploaded Photo */}
            <div>
              <div style={{
                width: '100%',
                aspectRatio: '1.25/1',
                background: '#f1f5f9',
                borderRadius: '8px',
                overflow: 'hidden',
                border: '1px solid #cbd5e1',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center'
              }}>
                {cleanPhoto ? (
                  <img src={cleanPhoto} alt="Uploaded oral photo" style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
                ) : (
                  <div style={{ color: '#94a3b8', fontSize: '12px' }}>No photo available</div>
                )}
              </div>
              <div style={{ fontSize: '11px', color: '#64748b', marginTop: '6px' }}>Uploaded photo</div>
            </div>

            {/* Right: AI Condition Classification */}
            <div>
              <div style={{ fontSize: '12px', fontWeight: '600', color: '#64748b', textTransform: 'uppercase', letterSpacing: '0.4px' }}>
                AI screening result
              </div>
              <h3 style={{ fontSize: '20px', fontWeight: '800', color: '#0f172a', margin: '4px 0 6px 0' }}>
                {aiHeading}
              </h3>
              <p style={{ fontSize: '12px', color: '#475569', margin: '0 0 16px 0', lineHeight: '1.4' }}>
                {aiDescription}
              </p>

              {/* Condition Probability Bars */}
              <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
                {conditionProbabilities.map((item, idx) => (
                  <div key={idx} style={{ display: 'flex', alignItems: 'center', fontSize: '12px' }}>
                    <span style={{ width: '140px', color: '#334155', fontWeight: '500' }}>{item.disease}</span>
                    <div style={{ flex: 1, background: '#e2e8f0', height: '6px', borderRadius: '3px', margin: '0 12px', overflow: 'hidden' }}>
                      <div
                        style={{
                          width: `${(item.probability * 100).toFixed(1)}%`,
                          height: '100%',
                          background: idx === 0 ? '#0d9488' : '#94a3b8',
                          borderRadius: '3px'
                        }}
                      />
                    </div>
                    <span style={{ width: '45px', textAlign: 'right', fontWeight: '600', color: '#0f172a' }}>
                      {(item.probability * 100).toFixed(1)}%
                    </span>
                  </div>
                ))}
              </div>

              {/* Informational Disclaimer Box */}
              <div style={{ background: '#f8fafc', border: '1px solid #e2e8f0', padding: '10px 12px', borderRadius: '6px', marginTop: '16px', fontSize: '11px', color: '#64748b', lineHeight: '1.45' }}>
                The model chooses between these six conditions only. It cannot recognise a healthy mouth, so a healthy photo is still matched to one of them. It does not assess severity or identify tooth numbers.
              </div>
            </div>
          </div>
        </div>

        {/* Legal & Medical Disclaimer Footer */}
        <div style={{ borderTop: '1px solid #e2e8f0', paddingTop: '16px', fontSize: '10px', color: '#94a3b8', lineHeight: '1.5' }}>
          This screening report is a decision-support aid and is not a medical diagnosis or prescription. If you have pain, swelling, bleeding or a sore that is not healing, see a dentist promptly. Model version {report.modelVersion || 'resnet18-950bf4409f'}.
        </div>
      </div>
    </div>
  );
}
