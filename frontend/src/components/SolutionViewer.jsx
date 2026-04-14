import React, { useState } from 'react';
import Grid from './Grid';
import { ChevronLeft, ChevronRight, Check } from 'lucide-react';

const SolutionViewer = ({ steps, score, onUseAsBase }) => {
  const [currentStep, setCurrentStep] = useState(0);

  if (!steps || steps.length === 0) return null;

  const step = steps[currentStep];

  return (
    <div style={{ marginTop: '30px', padding: '20px', backgroundColor: '#111', borderRadius: '8px', border: '1px solid #444' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
        <h3 style={{ color: '#fff', margin: 0 }}>Solution Steps ({currentStep + 1} / {steps.length})</h3>
        
        <div style={{ display: 'flex', gap: '10px', alignItems: 'center' }}>
          <button
            onClick={() => onUseAsBase(step.grid_after_clearing || step.grid_after_placement)}
            style={{
              backgroundColor: '#4ade80',
              color: '#111',
              border: 'none',
              padding: '6px 12px',
              borderRadius: '4px',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: '5px',
              fontSize: '14px',
              fontWeight: 'bold',
              marginRight: '10px'
            }}
          >
            <Check size={16} /> Use this grid as base
          </button>
          
          <button
            onClick={() => setCurrentStep(Math.max(0, currentStep - 1))}
            disabled={currentStep === 0}
            style={{
              backgroundColor: '#333',
              color: '#fff',
              border: 'none',
              padding: '6px 12px',
              borderRadius: '4px',
              cursor: currentStep === 0 ? 'not-allowed' : 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: '5px',
              fontSize: '14px'
            }}
          >
            <ChevronLeft size={16} /> Prev
          </button>
          <button
            onClick={() => setCurrentStep(Math.min(steps.length - 1, currentStep + 1))}
            disabled={currentStep === steps.length - 1}
            style={{
              backgroundColor: '#333',
              color: '#fff',
              border: 'none',
              padding: '6px 12px',
              borderRadius: '4px',
              cursor: currentStep === steps.length - 1 ? 'not-allowed' : 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: '5px',
              fontSize: '14px'
            }}
          >
            Next <ChevronRight size={16} />
          </button>
        </div>
      </div>

      <p style={{ color: '#4ade80', fontWeight: 'bold', marginTop: 0, marginBottom: '20px' }}>
        Optimized Score: {score}
      </p>
      
      <div style={{ display: 'flex', gap: '40px', alignItems: 'flex-start' }}>
        <div style={{ display: 'flex', gap: '20px' }}>
          <div>
            <p style={{ color: '#aaa', fontSize: '14px', marginBottom: '10px' }}>Step Result:</p>
            <Grid 
              grid={step.grid_after_placement} 
              isEditable={false} 
              highlightPlacement={{ piece: step.piece, row: step.row, col: step.col }}
            />
          </div>
          <div>
            <p style={{ color: '#aaa', fontSize: '14px', marginBottom: '10px' }}>After Clearing Lines:</p>
            <Grid grid={step.grid_after_clearing || step.grid_after_placement} isEditable={false} />
          </div>
        </div>

        <div style={{ flex: 1 }}>
          <div style={{ color: '#fff', marginBottom: '20px' }}>
            <p><strong>Piece:</strong></p>
            <div style={{ marginTop: '5px' }}>
              <Grid grid={step.piece} isEditable={false} />
            </div>
            <p style={{ marginTop: '10px' }}>Placed at: ({step.row}, {step.col})</p>
            <p style={{ marginTop: '8px' }}>
              Cleared line this step: {step.cleared_lines ? 'Yes' : 'No'}
            </p>
            <p style={{ marginTop: '8px', color: '#4ade80' }}>
              Step score: {step.step_score}
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default SolutionViewer;
