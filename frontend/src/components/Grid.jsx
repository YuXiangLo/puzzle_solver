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
      className={`grid-container ${focusedCell ? 'focused' : ''}`}
      style={{
        gridTemplateColumns: `repeat(${cols}, auto)`,
      }}
    >
      {grid.map((row, r) => 
        row.map((cell, c) => {
          let cellClass = cell ? 'active' : 'inactive';
          const isFocused = focusedCell && focusedCell.r === r && focusedCell.c === c;

          if (highlightPlacement) {
            const { piece, row: pr, col: pc } = highlightPlacement;
            const ph = piece.length;
            const pw = piece[0].length;
            if (r >= pr && r < pr + ph && c >= pc && c < pc + pw && piece[r-pr][c-pc]) {
              cellClass = 'highlight';
            }
          }

          return (
            <div
              key={`${r}-${c}`}
              onClick={() => isEditable && onToggle && onToggle(r, c)}
              className={`grid-cell ${cellClass} ${isFocused ? 'focused-cell' : ''}`}
              style={{
                cursor: isEditable ? 'pointer' : 'default',
              }}
            />
          );
        })
      )}
    </div>
  );
};

export default Grid;
