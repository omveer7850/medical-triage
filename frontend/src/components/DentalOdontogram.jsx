import React from 'react';

// Tooth type mapping by FDI number
const getToothType = (fdi) => {
  const lastDigit = fdi % 10;
  if (lastDigit === 1 || lastDigit === 2) return 'incisor';
  if (lastDigit === 3) return 'canine';
  if (lastDigit === 4 || lastDigit === 5) return 'premolar';
  return 'molar';
};

// SVG Tooth Path Renderers
const renderToothShape = (fdi, isUpper, isAffected, severity) => {
  const type = getToothType(fdi);

  let fillColor = '#ffffff';
  let strokeColor = '#94a3b8';
  let barsCount = 0;

  if (isAffected) {
    if (severity === 'Severe') {
      fillColor = '#dc2626';
      strokeColor = '#991b1b';
      barsCount = 3;
    } else if (severity === 'Moderate') {
      fillColor = '#ea580c';
      strokeColor = '#c2410c';
      barsCount = 2;
    } else {
      fillColor = '#ca8a04';
      strokeColor = '#a16207';
      barsCount = 1;
    }
  }

  // Dimension: viewBox 0 0 32 44
  return (
    <svg width="28" height="38" viewBox="0 0 32 44" fill="none" xmlns="http://www.w3.org/2000/svg">
      {type === 'molar' && (
        <path
          d={isUpper
            ? "M4 14C4 8 8 3 16 3C24 3 28 8 28 14C28 22 25 32 23 41C21 41 18 30 16 30C14 30 11 41 9 41C7 32 4 22 4 14Z"
            : "M9 3C11 14 14 14 16 14C18 14 21 3 23 3C25 12 28 22 28 30C28 36 24 41 16 41C8 41 4 36 4 30C4 22 7 12 9 3Z"
          }
          fill={fillColor}
          stroke={strokeColor}
          strokeWidth="1.8"
          strokeLinejoin="round"
        />
      )}

      {type === 'premolar' && (
        <path
          d={isUpper
            ? "M7 13C7 7 10 3 16 3C22 3 25 7 25 13C25 21 21 33 19 41C17 41 16 28 16 28C16 28 15 41 13 41C11 33 7 21 7 13Z"
            : "M13 3C15 16 16 16 16 16C16 16 17 3 19 3C21 11 25 23 25 31C25 37 22 41 16 41C10 41 7 37 7 31C7 23 11 11 13 3Z"
          }
          fill={fillColor}
          stroke={strokeColor}
          strokeWidth="1.8"
          strokeLinejoin="round"
        />
      )}

      {type === 'canine' && (
        <path
          d={isUpper
            ? "M8 14C8 8 12 3 16 3C20 3 24 8 24 14C24 22 19 33 17 41C16 42 16 42 15 41C13 33 8 22 8 14Z"
            : "M15 3C16 2 16 2 17 3C19 11 24 22 24 30C24 36 20 41 16 41C12 41 8 36 8 30C8 22 13 11 15 3Z"
          }
          fill={fillColor}
          stroke={strokeColor}
          strokeWidth="1.8"
          strokeLinejoin="round"
        />
      )}

      {type === 'incisor' && (
        <path
          d={isUpper
            ? "M9 12C9 7 12 3 16 3C20 3 23 7 23 12C23 20 19 32 17 41C16 42 16 42 15 41C13 32 9 20 9 12Z"
            : "M15 3C16 2 16 2 17 3C19 12 23 24 23 32C23 37 20 41 16 41C12 41 9 37 9 32C9 24 13 12 15 3Z"
          }
          fill={fillColor}
          stroke={strokeColor}
          strokeWidth="1.8"
          strokeLinejoin="round"
        />
      )}

      {/* Severity Indicator Horizontal Bars */}
      {barsCount >= 1 && (
        <line x1="11" y1="22" x2="21" y2="22" stroke="#ffffff" strokeWidth="2" strokeLinecap="round" />
      )}
      {barsCount >= 2 && (
        <>
          <line x1="11" y1="18" x2="21" y2="18" stroke="#ffffff" strokeWidth="2" strokeLinecap="round" />
          <line x1="11" y1="26" x2="21" y2="26" stroke="#ffffff" strokeWidth="2" strokeLinecap="round" />
        </>
      )}
      {barsCount === 3 && (
        <line x1="11" y1="22" x2="21" y2="22" stroke="#ffffff" strokeWidth="2" strokeLinecap="round" />
      )}
    </svg>
  );
};

export default function DentalOdontogram({ affectedTeeth = [] }) {
  // Map affected teeth by FDI number
  const affectedMap = {};
  (affectedTeeth || []).forEach((t) => {
    affectedMap[Number(t.tooth_no)] = t;
  });

  const upperRight = [18, 17, 16, 15, 14, 13, 12, 11];
  const upperLeft = [21, 22, 23, 24, 25, 26, 27, 28];
  const lowerRight = [48, 47, 46, 45, 44, 43, 42, 41];
  const lowerLeft = [31, 32, 33, 34, 35, 36, 37, 38];

  return (
    <div style={{ background: '#ffffff', color: '#1e293b', padding: '16px 20px', borderRadius: '8px', border: '1px solid #e2e8f0' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '12px', fontSize: '11px', color: '#64748b' }}>
        <span>Patient's right</span>
        <span style={{ fontWeight: '700', color: '#0f172a', fontSize: '12px' }}>Permanent teeth</span>
        <span>Patient's left</span>
      </div>

      {/* Upper Arch (Maxilla) */}
      <div style={{ display: 'flex', justifyContent: 'center', gap: '4px', marginBottom: '8px' }}>
        {upperRight.map((fdi) => {
          const aff = affectedMap[fdi];
          return (
            <div key={fdi} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', width: '30px' }}>
              {renderToothShape(fdi, true, !!aff, aff?.severity)}
              <span style={{ fontSize: '10px', color: aff ? '#0f172a' : '#64748b', fontWeight: aff ? '700' : '500', marginTop: '2px' }}>
                {fdi}
              </span>
            </div>
          );
        })}
        <div style={{ width: '2px', background: '#cbd5e1', margin: '0 4px', height: '54px' }} />
        {upperLeft.map((fdi) => {
          const aff = affectedMap[fdi];
          return (
            <div key={fdi} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', width: '30px' }}>
              {renderToothShape(fdi, true, !!aff, aff?.severity)}
              <span style={{ fontSize: '10px', color: aff ? '#0f172a' : '#64748b', fontWeight: aff ? '700' : '500', marginTop: '2px' }}>
                {fdi}
              </span>
            </div>
          );
        })}
      </div>

      {/* Lower Arch (Mandible) */}
      <div style={{ display: 'flex', justifyContent: 'center', gap: '4px', marginTop: '8px' }}>
        {lowerRight.map((fdi) => {
          const aff = affectedMap[fdi];
          return (
            <div key={fdi} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', width: '30px' }}>
              <span style={{ fontSize: '10px', color: aff ? '#0f172a' : '#64748b', fontWeight: aff ? '700' : '500', marginBottom: '2px' }}>
                {fdi}
              </span>
              {renderToothShape(fdi, false, !!aff, aff?.severity)}
            </div>
          );
        })}
        <div style={{ width: '2px', background: '#cbd5e1', margin: '0 4px', height: '54px' }} />
        {lowerLeft.map((fdi) => {
          const aff = affectedMap[fdi];
          return (
            <div key={fdi} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', width: '30px' }}>
              <span style={{ fontSize: '10px', color: aff ? '#0f172a' : '#64748b', fontWeight: aff ? '700' : '500', marginBottom: '2px' }}>
                {fdi}
              </span>
              {renderToothShape(fdi, false, !!aff, aff?.severity)}
            </div>
          );
        })}
      </div>

      {/* Legend */}
      <div style={{ display: 'flex', justifyContent: 'flex-start', alignItems: 'center', gap: '16px', marginTop: '16px', fontSize: '11px', color: '#475569' }}>
        <span style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
          <span style={{ width: '10px', height: '10px', background: '#ca8a04', borderRadius: '2px', display: 'inline-block' }} />
          Mild (1 bar)
        </span>
        <span style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
          <span style={{ width: '10px', height: '10px', background: '#ea580c', borderRadius: '2px', display: 'inline-block' }} />
          Moderate (2 bars)
        </span>
        <span style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
          <span style={{ width: '10px', height: '10px', background: '#dc2626', borderRadius: '2px', display: 'inline-block' }} />
          Severe (3 bars)
        </span>
      </div>
    </div>
  );
}
