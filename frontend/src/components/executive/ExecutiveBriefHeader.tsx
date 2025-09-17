/**
 * Header component for Executive Brief workflow page.
 *
 * Displays the main title, description, and introduction for the Executive
 * Brief workflow interface. Provides clear branding and user guidance for
 * the executive briefing team deployment and task management process.
 *
 * @returns {JSX.Element} Header section with title and description
 */

import React from 'react';
import { FileText } from 'lucide-react';

export const ExecutiveBriefHeader: React.FC = () => {
  return (
    <div className="text-center space-y-4">
      <div className="flex items-center justify-center space-x-3">
        <FileText className="w-8 h-8 text-blue-electric" />
        <h1 className="text-3xl font-bold text-primary">Executive Brief Workflow</h1>
      </div>
      <p className="text-lg text-secondary max-w-2xl mx-auto">
        Deploy specialized AI teams to generate comprehensive executive briefings.
        Monitor progress and access results in real-time.
      </p>
    </div>
  );
};