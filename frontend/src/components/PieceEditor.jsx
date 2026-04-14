import React, { useState } from 'react';
import Grid from './Grid';
import { Plus, Trash2 } from 'lucide-react';

const PieceEditor = ({ pieces, onPiecesChange, onClearAll }) => {
  const [currentPiece, setCurrentPiece] = useState(
    Array(5).fill(0).map(() => Array(5).fill(0))
  );
  const [focusedCell, setFocusedCell] = useState(null);

  const handleKeyDown = (e) => {
    if (!focusedCell) return;
    
    const { r, c } = focusedCell;
    let newR = r;
    let newC = c;

    switch (e.key) {
      case 'ArrowUp':
        newR = Math.max(0, r - 1);
        e.preventDefault();
        break;
      case 'ArrowDown':
        newR = Math.min(4, r + 1);
        e.preventDefault();
        break;
      case 'ArrowLeft':
        newC = Math.max(0, c - 1);
        e.preventDefault();
        break;
      case 'ArrowRight':
        newC = Math.min(4, c + 1);
        e.preventDefault();
        break;
      case ' ':
        toggleCell(r, c, true);
        e.preventDefault();
        break;
      case 'Enter':
        addPiece();
        e.preventDefault();
        break;
      default:
        return;
    }
    setFocusedCell({ r: newR, c: newC });
  };

  const toggleCell = (r, c, skipFocusCheck = false) => {
    if (!skipFocusCheck && (!focusedCell || focusedCell.r !== r || focusedCell.c !== c)) {
      setFocusedCell({ r, c });
      return;
    }
    const newPiece = [...currentPiece.map(row => [...row])];
    newPiece[r][c] = newPiece[r][c] ? 0 : 1;
    setCurrentPiece(newPiece);
  };

  const addPiece = () => {
    // Find the bounds of the piece (trim empty rows/cols)
    let minR = 5, maxR = -1, minC = 5, maxC = -1;
    let hasCells = false;
    for (let r = 0; r < 5; r++) {
      for (let c = 0; c < 5; c++) {
        if (currentPiece[r][c]) {
          minR = Math.min(minR, r);
          maxR = Math.max(maxR, r);
          minC = Math.min(minC, c);
          maxC = Math.max(maxC, c);
          hasCells = true;
        }
      }
    }

    if (!hasCells) return;

    // Extract the trimmed piece
    const trimmedPiece = [];
    for (let r = minR; r <= maxR; r++) {
      const row = [];
      for (let c = minC; c <= maxC; c++) {
        row.push(currentPiece[r][c]);
      }
      trimmedPiece.push(row);
    }

    onPiecesChange([...pieces, trimmedPiece]);
    setCurrentPiece(Array(5).fill(0).map(() => Array(5).fill(0)));
  };

  const removePiece = (index) => {
    onPiecesChange(pieces.filter((_, i) => i !== index));
  };

  return (
    <div style={{ padding: '20px', border: '1px solid #444', borderRadius: '8px', backgroundColor: '#111' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '15px' }}>
        <h3 style={{ color: '#fff', margin: 0 }}>Pieces Editor</h3>
        {pieces.length > 0 && (
          <button 
            onClick={onClearAll}
            style={{
              backgroundColor: '#450a0a',
              color: '#f87171',
              border: '1px solid #7f1d1d',
              padding: '4px 12px',
              borderRadius: '4px',
              cursor: 'pointer',
              fontSize: '12px',
              fontWeight: 'bold',
              display: 'flex',
              alignItems: 'center',
              gap: '4px'
            }}
          >
            <Trash2 size={14} /> Clear All
          </button>
        )}
      </div>
      
      <div 
        onKeyDown={handleKeyDown}
        style={{ marginBottom: '20px', border: '1px solid #333', padding: '10px', borderRadius: '4px' }}
      >
        <p style={{ color: '#aaa', fontSize: '14px', marginBottom: '10px' }}>Draw a piece (max 5x5):</p>
        <Grid 
          grid={currentPiece} 
          onToggle={toggleCell} 
          isEditable={true} 
          focusedCell={focusedCell}
          onFocus={() => setFocusedCell({ r: 0, c: 0 })}
        />
        <button 
          onClick={addPiece}
          style={{
            marginTop: '10px',
            backgroundColor: '#4ade80',
            color: '#111',
            border: 'none',
            padding: '8px 16px',
            borderRadius: '4px',
            cursor: 'pointer',
            display: 'flex',
            alignItems: 'center',
            gap: '5px',
            fontWeight: 'bold'
          }}
        >
          <Plus size={18} /> Add Piece
        </button>
      </div>

      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '15px' }}>
        {pieces.map((p, i) => (
          <div key={i} style={{ position: 'relative', padding: '10px', backgroundColor: '#222', borderRadius: '4px' }}>
            <Grid grid={p} isEditable={false} />
            <button
              onClick={() => removePiece(i)}
              style={{
                position: 'absolute',
                top: '-10px',
                right: '-10px',
                backgroundColor: '#f87171',
                color: '#fff',
                border: 'none',
                borderRadius: '50%',
                width: '24px',
                height: '24px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                cursor: 'pointer'
              }}
            >
              <Trash2 size={14} />
            </button>
          </div>
        ))}
      </div>
    </div>
  );
};

export default PieceEditor;
