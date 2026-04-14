import React from 'react';

const Grid = ({ 
  grid, 
  onToggle, 
  isEditable = true, 
  highlightPlacement = null,
  focusedCell = null,
  onFocus = null
}) => {
  if (!grid || !grid.length) return null;

  const rows = grid.length;
  const cols = grid[0].length;

  return (
    <div 
      tabIndex={isEditable ? 0 : -1}
      onFocus={onFocus}
      style={{
        display: 'grid',
        gridTemplateColumns: `repeat(${cols}, 30px)`,
        gap: '2px',
        backgroundColor: '#333',
        padding: '2px',
        borderRadius: '4px',
        width: 'fit-content',
        outline: 'none',
        border: focusedCell ? '2px solid #60a5fa' : '2px solid transparent',
        transition: 'border-color 0.2s'
      }}
    >
      {grid.map((row, r) => 
        row.map((cell, c) => {
          let backgroundColor = cell ? '#4ade80' : '#1f2937';
          const isFocused = focusedCell && focusedCell.r === r && focusedCell.c === c;

          if (highlightPlacement) {
            const { piece, row: pr, col: pc } = highlightPlacement;
            const ph = piece.length;
            const pw = piece[0].length;
            if (r >= pr && r < pr + ph && c >= pc && c < pc + pw && piece[r-pr][c-pc]) {
              backgroundColor = '#f87171'; // Highlight piece being placed
            }
          }

          return (
            <div
              key={`${r}-${c}`}
              onClick={() => isEditable && onToggle && onToggle(r, c)}
              style={{
                width: '30px',
                height: '30px',
                backgroundColor,
                cursor: isEditable ? 'pointer' : 'default',
                transition: 'background-color 0.2s',
                position: 'relative',
                boxShadow: isFocused ? 'inset 0 0 0 2px #60a5fa' : 'none',
                zIndex: isFocused ? 1 : 0
              }}
            >
              {isFocused && (
                <div style={{
                  position: 'absolute',
                  top: 0, left: 0, right: 0, bottom: 0,
                  border: '2px solid #fff',
                  pointerEvents: 'none'
                }} />
              )}
            </div>
          );
        })
      )}
    </div>
  );
};

export default Grid;
