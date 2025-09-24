import React from 'react';

export const TeamBasicsStep: React.FC = () => {
  return (
    <div className="h-full flex flex-col items-center justify-center space-y-4 text-center px-12">
      <h2 className="text-2xl font-bold text-text-primary">Legacy Team Basics Step</h2>
      <p className="text-text-secondary max-w-2xl">
        The original team basics form has been superseded by the new Mission & Cadence experience.
        This placeholder remains so historical imports continue to compile during the migration.
      </p>
    </div>
  );
};

