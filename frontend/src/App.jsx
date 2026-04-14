import React, { useState, useRef } from 'react';
import axios from 'axios';
import Grid from './components/Grid';
import PieceEditor from './components/PieceEditor';
import SolutionViewer from './components/SolutionViewer';
import { Play, RotateCcw, Loader2, Camera } from 'lucide-react';
import './App.css';

const API_URL = 'http://192.168.1.113:8000';

function App() {
  const [grid, setGrid] = useState(
    Array(8).fill(0).map(() => Array(8).fill(0))
  );
  const [pieces, setPieces] = useState([]);
  const [solutionSteps, setSolutionSteps] = useState([]);
  const [solutionScore, setSolutionScore] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const [focusedCell, setFocusedCell] = useState(null);
  const fileInputRef = useRef(null);

  const handleScreenshotUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    setLoading(true);
    setError(null);
    
    try {
      const response = await axios.post(`${API_URL}/detect`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      });

      if (response.data.grid && response.data.pieces) {
        setGrid(response.data.grid);
        setPieces(response.data.pieces);
        setSolutionSteps([]);
        setSolutionScore(0);
      }
    } catch (err) {
      setError("Failed to process screenshot. " + (err.response?.data?.detail || err.message));
      console.error(err);
    } finally {
      setLoading(false);
      if (e.target) e.target.value = '';
    }
  };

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
        newR = Math.min(7, r + 1);
        e.preventDefault();
        break;
      case 'ArrowLeft':
        newC = Math.max(0, c - 1);
        e.preventDefault();
        break;
      case 'ArrowRight':
        newC = Math.min(7, c + 1);
        e.preventDefault();
        break;
      case ' ':
        toggleCell(r, c, true);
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
    const newGrid = [...grid.map(row => [...row])];
    newGrid[r][c] = newGrid[r][c] ? 0 : 1;
    setGrid(newGrid);
  };

  const clearGrid = () => {
    setGrid(Array(8).fill(0).map(() => Array(8).fill(0)));
    setSolutionSteps([]);
    setSolutionScore(0);
  };

  const clearPieces = () => {
    setPieces([]);
    setSolutionSteps([]);
    setSolutionScore(0);
  };

  const useSolutionGrid = (newGrid) => {
    setGrid(newGrid.map(row => [...row]));
    setPieces([]);
    setSolutionSteps([]);
    setSolutionScore(0);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const solve = async () => {
    if (pieces.length === 0) {
      setError("Add at least one piece to solve.");
      return;
    }

    setLoading(true);
    setError(null);
    setSolutionSteps([]);
    setSolutionScore(0);

    try {
      const response = await axios.post(`${API_URL}/solve`, {
        grid,
        pieces
      });

      if (response.data.success) {
        setSolutionSteps(response.data.steps);
        setSolutionScore(response.data.score || 0);
      } else {
        setError("No solution found for the given configuration.");
      }
    } catch (err) {
      setError("Failed to connect to the backend. Make sure the FastAPI server is running.");
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app-container">
      <header className="app-header">
        <h1 className="app-title">Puzzle Solver</h1>
      </header>

      <main className="main-layout">
        {/* Main Board Editor */}
        <section onKeyDown={handleKeyDown}>
          <h3 className="section-title">Board Configuration</h3>
          <p className="section-subtitle">
            Click or use arrow keys + space to toggle cells
          </p>
          <Grid 
            grid={grid} 
            onToggle={toggleCell} 
            focusedCell={focusedCell}
            onFocus={() => setFocusedCell({ r: 0, c: 0 })}
          />
          
          <div className="button-group">
            <input
              type="file"
              ref={fileInputRef}
              onChange={handleScreenshotUpload}
              accept="image/*"
              style={{ display: 'none' }}
            />
            <button
              onClick={() => fileInputRef.current.click()}
              disabled={loading}
              className="btn btn-primary"
            >
              <Camera size={20} /> Upload Screenshot
            </button>

            <button
              onClick={solve}
              disabled={loading}
              className="btn btn-success"
            >
              {loading ? <Loader2 className="animate-spin" size={20} /> : <Play size={20} />}
              Solve
            </button>
            
            <button
              onClick={clearGrid}
              className="btn btn-secondary"
            >
              <RotateCcw size={20} /> Clear Board
            </button>
          </div>

          {error && (
            <div className="error-message">
              {error}
            </div>
          )}
        </section>

        {/* Piece Editor */}
        <section>
          <PieceEditor 
            pieces={pieces} 
            onPiecesChange={setPieces} 
            onClearAll={clearPieces}
          />
        </section>
      </main>

      {solutionSteps.length > 0 && (
        <SolutionViewer 
          steps={solutionSteps} 
          score={solutionScore}
          onUseAsBase={useSolutionGrid}
        />
      )}
    </div>
  );
}

export default App;
