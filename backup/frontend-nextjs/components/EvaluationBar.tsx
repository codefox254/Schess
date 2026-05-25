import React from 'react';

interface EvaluationBarProps {
  evaluation: number; // positive = white better, negative = black better
}

const EvaluationBar: React.FC<EvaluationBarProps> = ({ evaluation }) => {
  // Clamp evaluation to [-10, 10] for display
  const clamped = Math.max(-10, Math.min(10, evaluation));
  const percent = (clamped + 10) / 20; // 0..1

  return (
    <div style={{ height: 14, borderRadius: 8, background: '#eee', overflow: 'hidden', display: 'flex' }}>
      <div style={{ flex: percent, background: '#fff' }} />
      <div style={{ flex: 1 - percent, background: '#222' }} />
    </div>
  );
};

export default EvaluationBar;
