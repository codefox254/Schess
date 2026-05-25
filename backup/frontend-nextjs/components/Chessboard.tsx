import React from 'react';

import dynamic from 'next/dynamic';
// Dynamically import react-chessboard for SSR compatibility
const Chessboard = dynamic(() => import('react-chessboard').then(mod => mod.Chessboard), { ssr: false });

interface ChessboardProps {
  fen: string;
  onMove?: (move: any) => void;
}

const ChessboardWrapper: React.FC<ChessboardProps> = ({ fen, onMove }) => {
  return (
    <div style={{ width: 350, margin: '0 auto' }}>
      <Chessboard position={fen} onPieceDrop={onMove} />
    </div>
  );
};

export default ChessboardWrapper;
