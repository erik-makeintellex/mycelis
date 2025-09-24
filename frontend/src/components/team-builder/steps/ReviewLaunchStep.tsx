import React from 'react';
import { Rocket } from 'lucide-react';

export const ReviewLaunchStep: React.FC = () => {
  return (
    <div className="h-full flex flex-col items-center justify-center space-y-4 text-center px-12">
      <Rocket className="w-12 h-12 text-orange-400" />
      <h2 className="text-2xl font-bold text-text-primary">Review & Launch</h2>
      <p className="text-text-secondary max-w-2xl">
        A comprehensive Team Playbook summary and launch controls will appear here once the upstream steps are finalized.
      </p>
    </div>
  );
};

