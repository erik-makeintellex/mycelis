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

interface PersonaListPanelProps {
  personas: Persona[];
  selectedPersonaId: string;
  onSelectPersona: (id: string) => void;
}

export const PersonaListPanel = ({ personas, selectedPersonaId, onSelectPersona }: PersonaListPanelProps) => {
  return (
    <>
      <div className="flex justify-between items-center mb-4">
        <h2 className="text-2xl font-bold">Personas</h2>
        <Button size="sm">
          <PlusCircle className="mr-2 h-4 w-4" /> New
        </Button>
      </div>
      <Input placeholder="Filter personas..." className="mb-4" />
      <div className="flex-grow overflow-y-auto mt-4 space-y-2 pr-2">
        {personas.map(persona => (
          <div
            key={persona.id}
            onClick={() => onSelectPersona(persona.id)}
            className={`p-3 rounded-lg cursor-pointer transition-colors ${
              selectedPersonaId === persona.id
                ? 'bg-blue-electric text-navy-deep'
                : 'bg-navy-medium hover:bg-gray-800/50 hover:shadow-md'
            }`}
          >
            <div className="font-semibold">{persona.name}</div>
            <p className="text-xs opacity-80 mt-1 line-clamp-2">{persona.description}</p>
          </div>
        ))}
      </div>
    </>
  );
};