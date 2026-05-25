import React, { useState, useEffect } from 'react';
import axios from 'axios';
import EvaluationBar from '../../components/EvaluationBar';
import StatsCard from '../../components/StatsCard';
import Chessboard from '../../components/Chessboard';
import { FaChessKnight, FaLightbulb, FaSync, FaChartBar } from 'react-icons/fa';

interface Puzzle {
  puzzleId: number;
  rating: number;
  fen: string;
  solution: string[];
  id: number;
}

const PuzzleScreen: React.FC = () => {
  const [puzzle, setPuzzle] = useState<Puzzle | null>(null);
  const [status, setStatus] = useState<string>('Your move');
  const [evaluation, setEvaluation] = useState<number>(0);
  const [filters, setFilters] = useState<{ eco?: string; category?: string }>({});
  const [eco, setEco] = useState('');
  const [category, setCategory] = useState<string | undefined>(undefined);
  const [loading, setLoading] = useState(false);

  const fetchPuzzle = async () => {
    setLoading(true);
    try {
      const res = await axios.get('http://localhost:8000/api/v1/puzzles/recommended/', {
        params: {
          eco: filters.eco,
          category: filters.category,
          count: 1,
        },
      });
      const data = res.data[0];
      setPuzzle(data);
      setStatus('Your move');
      setEvaluation(0);
    } catch (e) {
      setPuzzle(null);
      setStatus('Failed to load puzzle');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchPuzzle();
    // eslint-disable-next-line
  }, [filters]);

  const handleHint = async () => {
    if (!puzzle) return;
    setLoading(true);
    try {
      const res = await axios.post(`http://localhost:8000/api/v1/puzzles/${puzzle.id}/hint/`, { fen: puzzle.fen });
      alert('Hint: ' + (res.data.hint || 'Look for tactics on the open file.'));
    } catch {
      alert('Could not fetch hint');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ maxWidth: 500, margin: '0 auto', padding: 16 }}>
      <h2>Puzzle Trainer</h2>
      {puzzle && (
        <StatsCard
          title={`Puzzle ${puzzle.puzzleId}`}
          value={`Rating ${puzzle.rating}`}
          icon={<FaChessKnight color="purple" size={28} />}
          iconColor="purple"
        />
      )}
      <div style={{ margin: '16px 0' }}>
        <div style={{ display: 'flex', gap: 12 }}>
          <input
            type="text"
            placeholder="ECO (e.g., C42)"
            value={eco}
            onChange={e => setEco(e.target.value)}
            style={{ flex: 1, padding: 8, borderRadius: 4, border: '1px solid #ccc' }}
          />
          <select
            value={category || ''}
            onChange={e => setCategory(e.target.value || undefined)}
            style={{ flex: 1, padding: 8, borderRadius: 4, border: '1px solid #ccc' }}
          >
            <option value="">Any</option>
            <option value="opening">Opening</option>
            <option value="mate">Mate</option>
            <option value="endgame">Endgame</option>
            <option value="tactic">Tactics</option>
          </select>
          <button
            onClick={() => setFilters({ eco: eco || undefined, category })}
            style={{ padding: '8px 12px', borderRadius: 4, background: '#eee', border: 'none', cursor: 'pointer' }}
          >
            <FaSync /> Apply
          </button>
        </div>
      </div>
      <div style={{ margin: '16px 0' }}>
        {puzzle && (
          <Chessboard fen={puzzle.fen} />
        )}
      </div>
      <div style={{ textAlign: 'center', margin: '12px 0' }}>{status}</div>
      <EvaluationBar evaluation={evaluation} />
      <div style={{ display: 'flex', justifyContent: 'center', gap: 12, margin: '12px 0' }}>
        <button onClick={handleHint} disabled={loading} style={{ padding: '8px 12px', borderRadius: 4, background: '#ffe', border: '1px solid #ccc', cursor: 'pointer' }}>
          <FaLightbulb /> Hint
        </button>
        <button onClick={fetchPuzzle} disabled={loading} style={{ padding: '8px 12px', borderRadius: 4, background: '#eef', border: '1px solid #ccc', cursor: 'pointer' }}>
          <FaSync /> New Puzzle
        </button>
      </div>
      <div style={{ textAlign: 'center', margin: '12px 0' }}>
        <button
          onClick={() => alert('AI coach coming soon')}
          style={{ padding: '8px 12px', borderRadius: 4, background: '#eef', border: '1px solid #ccc', cursor: 'pointer' }}
        >
          <FaChartBar /> Explain
        </button>
      </div>
      {loading && <div style={{ textAlign: 'center' }}>Loading...</div>}
    </div>
  );
};

export default PuzzleScreen;
