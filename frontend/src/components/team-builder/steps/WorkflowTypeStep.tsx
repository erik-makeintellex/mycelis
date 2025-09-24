import React from 'react';

export const WorkflowTypeStep: React.FC = () => {
  return (
    <div className="h-full flex flex-col items-center justify-center space-y-4 text-center px-12">
      <h2 className="text-2xl font-bold text-text-primary">Legacy Workflow Step</h2>
      <p className="text-text-secondary max-w-2xl">
        Workflow selection is being rebuilt inside the Operating Rhythm step. This legacy component is kept
        as a stub so existing imports do not break while the new flow ships.
      </p>
    </div>
  );
};

