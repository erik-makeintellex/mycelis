import React from 'react';
import { ClipboardList } from 'lucide-react';

export const GuidelinesStep: React.FC = () => {
  return (
    <div className="h-full flex flex-col items-center justify-center space-y-4 text-center px-12">
      <ClipboardList className="w-12 h-12 text-teal-400" />
      <h2 className="text-2xl font-bold text-text-primary">Guidelines & Guardrails</h2>
      <p className="text-text-secondary max-w-2xl">
        User-defined guardrails and operating principles will be captured here. Integration with platform safety policies is upcoming.
      </p>
    </div>
  );
};

