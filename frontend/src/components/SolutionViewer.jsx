import React, { useState } from 'react';
import Grid from './Grid';
import { ChevronLeft, ChevronRight, Check } from 'lucide-react';

const SolutionViewer = ({ steps, score, onUseAsBase }) => {
  const [currentStep, setCurrentStep] = useState(0);

  if (!steps || steps.length === 0) return null;

  const step = steps[currentStep];

  return (
    <div className="solution-container">
      <div className="solution-header">
        <h3 className="section-title" style={{ margin: 0 }}>
          Solution Steps ({currentStep + 1} / {steps.length})
        </h3>
        
        <div className="button-group" style={{ marginTop: 0 }}>
          <button
            onClick={() => onUseAsBase(step.grid_after_clearing || step.grid_after_placement)}
            className="btn btn-success"
            style={{ padding: '8px 16px' }}
          >
            <Check size={16} /> Use as base
          </button>
          
          <div style={{ display: 'flex', gap: '8px' }}>
            <button
              onClick={() => setCurrentStep(Math.max(0, currentStep - 1))}
              disabled={currentStep === 0}
              className="btn btn-secondary"
              style={{ padding: '8px 16px' }}
            >
              <ChevronLeft size={16} /> Prev
            </button>
            <button
              onClick={() => setCurrentStep(Math.min(steps.length - 1, currentStep + 1))}
              disabled={currentStep === steps.length - 1}
              className="btn btn-secondary"
              style={{ padding: '8px 16px' }}
            >
              Next <ChevronRight size={16} />
            </button>
          </div>
        </div>
      </div>

      <div className="solution-score" style={{ marginBottom: '20px' }}>
        Total Score: {score}
      </div>
      
      <div className="steps-grid">
        <div className="step-card">
          <div className="step-header">Step Result</div>
          <div className="step-content">
            <Grid 
              grid={step.grid_after_placement} 
              isEditable={false} 
              highlightPlacement={{ piece: step.piece, row: step.row, col: step.col }}
            />
          </div>
        </div>

        <div className="step-card">
          <div className="step-header">After Clearing</div>
          <div className="step-content">
            <Grid grid={step.grid_after_clearing || step.grid_after_placement} isEditable={false} />
          </div>
        </div>

        <div className="step-card">
          <div className="step-header">Placement Details</div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
            <div>
              <p className="section-subtitle" style={{ marginBottom: '5px' }}>Piece:</p>
              <Grid grid={step.piece} isEditable={false} />
            </div>
            <div style={{ fontSize: '14px' }}>
              <p>Placed at: <strong>({step.row}, {step.col})</strong></p>
              <p>Cleared lines: <strong>{step.cleared_lines ? 'Yes' : 'No'}</strong></p>
              <p style={{ color: 'var(--success-color)' }}>Step score: <strong>{step.step_score}</strong></p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default SolutionViewer;
