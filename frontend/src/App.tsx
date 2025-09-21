import { Routes, Route } from 'react-router-dom';
import { ProfessionalLayout } from './components/ProfessionalLayout';
import { Dashboard } from './pages/Dashboard';
import { SimpleDashboard } from './pages/SimpleDashboard';
import { ProfessionalDashboard } from './pages/ProfessionalDashboard';
import { ExecutiveBrief } from './pages/ExecutiveBrief';
import { ProfessionalExecutiveBrief } from './pages/ProfessionalExecutiveBrief';
import { ProfessionalHealthMonitor } from './pages/ProfessionalHealthMonitor';
import { AgentPersonasPage } from './pages/AgentPersonas';
import { CreateAgentPersona } from './pages/CreateAgentPersona';
import { TeamComposer } from './pages/TeamComposer';
import { McpContextViewer } from './pages/McpContextViewer';
import { AgentValidation } from './pages/AgentValidation';
import { ConnectedServices } from './pages/ConnectedServices';
import { BackendConnectionsPage } from './pages/BackendConnections';
import './App.css';

/**
 * Main application component providing routing and layout structure.
 *
 * The App component serves as the root component of the Mycelis platform,
 * establishing the primary routing structure and wrapping all pages in the
 * professional layout system. It implements the MakeIntellex design system
 * with a dark navy theme and provides navigation between core platform features.
 *
 * Key Features:
 * - Centralized routing configuration for all platform pages
 * - Professional layout wrapper with sidebar navigation
 * - Support for both legacy and modern page implementations
 * - MakeIntellex design system integration
 *
 * The routing structure supports the four pillars of agentic architecture
 * by providing dedicated pages for MCP context viewing, agent personas
 * management, validation dashboards, and executive briefing workflows.
 *
 * @returns {JSX.Element} Complete application with routing and layout
 */
function App() {
  return (
    <div className="App">
      <ProfessionalLayout>
        <Routes>
          <Route path="/" element={<ProfessionalDashboard />} />
          <Route path="/simple" element={<SimpleDashboard />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/executive-brief" element={<ProfessionalExecutiveBrief />} />
          <Route path="/executive-brief-old" element={<ExecutiveBrief />} />
          <Route path="/agent-personas" element={<AgentPersonasPage />} />
          <Route path="/agent-personas/new" element={<CreateAgentPersona />} />
          <Route path="/backend-connections" element={<BackendConnectionsPage />} />
          <Route path="/team-composer" element={<TeamComposer />} />
          <Route path="/mcp-context" element={<McpContextViewer />} />
          <Route path="/validation" element={<AgentValidation />} />
          <Route path="/health" element={<ProfessionalHealthMonitor />} />
          <Route path="/settings/connected-services" element={<ConnectedServices />} />
        </Routes>
      </ProfessionalLayout>
    </div>
  );
}

export default App;