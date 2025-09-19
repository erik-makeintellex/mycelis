import { PlusCircle } from 'lucide-react';
import { Button } from '../ui/Button';
import { Input } from '../ui/Input';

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

interface PersonaListProps {
  personas: Persona[];
  selectedPersonaId: string;
  onSelectPersona: (id: string) => void;
}

export const PersonaList = ({ personas, selectedPersonaId, onSelectPersona }: PersonaListProps) => {
  return (
    <div className="flex flex-col h-full">
      <div className="p-2">
        <h1 className="text-2xl font-bold">Agent Persona Library</h1>
        <p className="text-sm text-text-secondary mt-1">Browse and manage personas.</p>
      </div>
      <div className="p-2">
        <Button className="w-full">
          <PlusCircle className="mr-2 h-4 w-4" /> Create New Agent
        </Button>
      </div>
      <div className="p-2">
        <Input placeholder="Search personas..." />
      </div>
      <div className="flex-grow overflow-y-auto mt-4 space-y-2">
        {personas.map(persona => (
          <div
            key={persona.id}
            onClick={() => onSelectPersona(persona.id)}
            className={`p-3 rounded-md cursor-pointer transition-colors ${
              selectedPersonaId === persona.id ? 'bg-navy-medium' : 'hover:bg-gray-800/50'
            }`}
          >
            <div className="font-semibold">{persona.name}</div>
            <div className="text-xs text-text-secondary">{persona.category}</div>
          </div>
        ))}
      </div>
    </div>
  );
};