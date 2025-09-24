import React from 'react';
import { Network } from 'lucide-react';

export const OperatingRhythmStep: React.FC = () => {
  return (
    <div className="h-full flex flex-col items-center justify-center space-y-4 text-center px-12">
      <Network className="w-12 h-12 text-purple-400" />
      <h2 className="text-2xl font-bold text-text-primary">Operating Rhythm</h2>
      <p className="text-text-secondary max-w-2xl">
        Workflow templates and trigger selection will live here. The UI is being refactored as part of the ongoing revamp.
      </p>
    </div>
  );
};

