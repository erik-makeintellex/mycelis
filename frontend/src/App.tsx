/**
 * MYCELIS Platform - Main Application Component
 * Executive Brief workflow with MakeIntellex design system
 */


import { Routes, Route } from 'react-router-dom';
import { ProfessionalLayout } from './components/ProfessionalLayout';
import { Dashboard } from './pages/Dashboard';
import { SimpleDashboard } from './pages/SimpleDashboard';
import { ProfessionalDashboard } from './pages/ProfessionalDashboard';
import { ExecutiveBrief } from './pages/ExecutiveBrief';
import { ProfessionalExecutiveBrief } from './pages/ProfessionalExecutiveBrief';
import { ProfessionalHealthMonitor } from './pages/ProfessionalHealthMonitor';
import { AgentPersonas } from './pages/AgentPersonas';
import { McpContextViewer } from './pages/McpContextViewer';
import { AgentValidation } from './pages/AgentValidation';
import './App.css';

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
          <Route path="/agent-personas" element={<AgentPersonas />} />
          <Route path="/mcp-context" element={<McpContextViewer />} />
          <Route path="/validation" element={<AgentValidation />} />
          <Route path="/health" element={<ProfessionalHealthMonitor />} />
        </Routes>
      </ProfessionalLayout>
    </div>
  );
}

export default App;