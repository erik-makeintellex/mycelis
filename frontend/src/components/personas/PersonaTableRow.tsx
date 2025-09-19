import { Edit, Trash2 } from 'lucide-react';
import { Badge } from '../ui/Badge';

// ... your Persona type interface ...

export const PersonaTableRow = ({ persona }: { persona: any }) => {
  return (
    <div className="grid grid-cols-12 gap-4 items-center px-6 py-4 border-b border-gray-700 last:border-b-0 hover:bg-gray-800/50 transition-colors duration-200">
      {/* Persona Name & Desc */}
      <div className="col-span-12 md:col-span-5">
        <div className="font-bold text-text-primary">{persona.name}</div>
        <div className="text-sm text-text-secondary mt-1">{persona.description}</div>
      </div>

      {/* Tools */}
      <div className="col-span-6 md:col-span-2 flex flex-wrap gap-2">
        {persona.tools.map((tool: string) => (
          <Badge key={tool} variant="secondary">{tool}</Badge>
        ))}
      </div>

      {/* Status */}
      <div className="col-span-6 md:col-span-2">
        <Badge variant={persona.status === 'Active' ? 'success' : 'default'}>
          {persona.status}
        </Badge>
      </div>

      {/* Last Updated */}
      <div className="col-span-6 md:col-span-2 text-sm text-text-secondary">
        {new Date(persona.lastUpdated).toLocaleDateString()}
      </div>

      {/* Actions */}
      <div className="col-span-6 md:col-span-1 flex justify-end space-x-2">
        <button className="p-2 rounded-md text-text-secondary hover:bg-gray-700 hover:text-text-primary transition-colors">
          <Edit className="h-4 w-4" />
        </button>
        <button className="p-2 rounded-md text-text-secondary hover:bg-red-900/50 hover:text-red-400 transition-colors">
          <Trash2 className="h-4 w-4" />
        </button>
      </div>
    </div>
  );
};