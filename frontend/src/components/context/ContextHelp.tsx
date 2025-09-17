/**
 * Help section component for MCP Context Viewer providing user guidance.
 *
 * Displays contextual help information explaining how to read and understand
 * the MCP conversation timeline. Includes color-coded explanations for different
 * turn types and interactive controls for showing/hiding the help content.
 *
 * @param showExplanation - Whether to display the help section
 * @param onToggle - Callback to show/hide the help section
 * @returns {JSX.Element} Help section with usage instructions
 */

import React from 'react';
import { LightBulbIcon } from '@heroicons/react/24/outline';

interface ContextHelpProps {
  showExplanation: boolean;
  onToggle: (show: boolean) => void;
}

export const ContextHelp: React.FC<ContextHelpProps> = ({ showExplanation, onToggle }) => {
  if (!showExplanation) {
    return null;
  }

  return (
    <div className="bg-blue-electric/5 border border-blue-electric/20 rounded-lg p-4 mb-4">
      <div className="flex items-start gap-3">
        <LightBulbIcon className="w-5 h-5 text-blue-electric mt-0.5" />
        <div className="flex-1">
          <h3 className="font-semibold text-blue-electric mb-2">How to Read This View</h3>
          <div className="text-sm text-secondary space-y-2">
            <p>• <strong className="text-blue-electric">Blue messages:</strong> Your requests and inputs</p>
            <p>• <strong className="text-primary">White messages:</strong> AI agent responses and analysis</p>
            <p>• <strong className="text-blue-electric">Code blocks:</strong> Tools being used (web search, file writing, etc.)</p>
            <p>• <strong className="text-green-400">Green messages:</strong> Results from tools and final outputs</p>
          </div>
          <button
            onClick={() => onToggle(false)}
            className="text-xs text-blue-electric hover:text-blue-electric/80 mt-2 underline"
          >
            Hide this help
          </button>
        </div>
      </div>
    </div>
  );
};