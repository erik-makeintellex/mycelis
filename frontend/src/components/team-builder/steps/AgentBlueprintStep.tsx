import React from 'react';
import { UserCog } from 'lucide-react';

export const AgentBlueprintStep: React.FC = () => {
  return (
    <div className="h-full flex flex-col items-center justify-center space-y-4 text-center px-12">
      <UserCog className="w-12 h-12 text-green-400" />
      <h2 className="text-2xl font-bold text-text-primary">Agent Blueprint</h2>
      <p className="text-text-secondary max-w-2xl">
        Soon you&apos;ll describe role intents and let the meta agent generate detailed personas. This placeholder keeps the wizard flow intact while the feature is in development.
      </p>
    </div>
  );
};
