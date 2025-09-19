import { Button } from '../ui/Button';
import { Badge } from '../ui/Badge';

interface Persona {
  id: string;
  name: string;
  category: string;
  description: string;
  capabilities: string[];
  tools: string[];
  status: string;
  lastUpdated: string;
}

interface PersonaDetailProps {
  persona: Persona;
}

export const PersonaDetailPanel = ({ persona }: PersonaDetailProps) => {
  return (
    <div className="space-y-6">
      <div className="flex justify-between items-start">
        <div className="flex-1 mr-6">
          <h2 className="text-3xl font-bold text-text-primary mb-2">{persona.name}</h2>
          <p className="text-text-secondary text-lg leading-relaxed">{persona.description}</p>
        </div>
        <div className="flex space-x-3">
          <Button variant="secondary" size="md">Edit Agent</Button>
          <Button size="md">Deploy</Button>
        </div>
      </div>

      <div className="bg-navy-medium p-6 rounded-lg border border-gray-700 shadow-sm">
        <h3 className="text-lg font-semibold mb-3 text-text-primary">Capabilities</h3>
        <ul className="list-disc list-inside text-text-secondary space-y-2">
          {persona.capabilities.map(cap => (
            <li key={cap} className="text-sm leading-relaxed">{cap}</li>
          ))}
        </ul>
      </div>

      <div className="bg-navy-medium p-6 rounded-lg border border-gray-700 shadow-sm">
        <h3 className="text-lg font-semibold mb-3 text-text-primary">Tools</h3>
        <div className="flex flex-wrap gap-2">
          {persona.tools.map(tool => (
            <Badge key={tool} variant="secondary" className="text-sm">{tool}</Badge>
          ))}
        </div>
      </div>
    </div>
  );
};