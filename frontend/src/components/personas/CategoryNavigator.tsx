/**
 * CategoryNavigator - Fixed-width left sidebar for category-based browsing
 * Panel 1 of the 2-panel Agent Library architecture
 */

import React from 'react';
import { cn } from '../../utils/cn';
import {
  Search,
  FileText,
  Users,
  User,
  Grid3X3
} from 'lucide-react';

interface CategoryNavigatorProps {
  selectedCategory: string;
  onSelectCategory: (category: string) => void;
}

interface Category {
  id: string;
  name: string;
  description: string;
  icon: React.ComponentType<{ className?: string }>;
}

const categories: Category[] = [
  {
    id: 'all',
    name: 'All Personas',
    description: 'Browse all available agent personas',
    icon: Grid3X3
  },
  {
    id: 'research',
    name: 'Research & Analysis',
    description: 'Agents that gather and process information',
    icon: Search
  },
  {
    id: 'content',
    name: 'Content & Documentation',
    description: 'Agents that produce written outputs',
    icon: FileText
  },
  {
    id: 'orchestration',
    name: 'Team Orchestration',
    description: 'Agents that manage workflows and coordinate teams',
    icon: Users
  },
  {
    id: 'custom',
    name: 'Custom Agents',
    description: 'User-generated agent personas',
    icon: User
  }
];

export const CategoryNavigator = ({ selectedCategory, onSelectCategory }: CategoryNavigatorProps) => {
  return (
    <nav className="h-full flex flex-col bg-gradient-to-b from-navy-deep to-navy-light border-r border-grey-600/40 backdrop-blur-sm">
      {/* Enhanced Header with gradient overlay */}
      <div className="p-6 border-b border-grey-600/30 bg-gradient-to-r from-navy-deep/90 to-navy-medium/90">
        <div className="flex items-center gap-2 mb-2">
          <div className="w-2 h-2 rounded-full bg-blue-electric animate-pulse"></div>
          <h2 className="text-xl font-bold text-text-primary tracking-tight">Agent Library</h2>
        </div>
        <p className="text-sm text-text-secondary/90 font-medium">Browse by function & expertise</p>
      </div>

      {/* Enhanced Category List with better spacing and animations */}
      <div className="flex-1 p-4 space-y-2 overflow-y-auto">
        {categories.map((category, index) => {
          const IconComponent = category.icon;
          const isSelected = selectedCategory === category.id;

          return (
            <button
              key={category.id}
              onClick={() => onSelectCategory(category.id)}
              className={cn(
                "w-full flex items-start p-4 rounded-xl text-left transition-all duration-300 group relative overflow-hidden",
                "hover:scale-[1.02] hover:shadow-lg hover:shadow-electric",
                isSelected
                  ? "bg-gradient-electric text-navy-deep shadow-electric-lg scale-[1.02]"
                  : "text-text-secondary hover:bg-gradient-to-r hover:from-navy-medium/70 hover:to-navy-light/50 hover:text-text-primary border border-grey-700/30 hover:border-grey-600/50"
              )}
              style={{
                animationDelay: `${index * 100}ms`
              }}
            >
              {/* Background glow effect for selected state */}
              {isSelected && (
                <div className="absolute inset-0 bg-gradient-to-r from-blue-electric/20 to-transparent opacity-50 animate-pulse"></div>
              )}

              {/* Enhanced Icon with better styling */}
              <div className={cn(
                "p-2.5 rounded-lg mr-4 transition-all duration-300 relative z-10",
                isSelected
                  ? "bg-navy-deep/20 text-navy-deep shadow-inner"
                  : "bg-gray-700/50 text-text-secondary group-hover:bg-blue-electric/20 group-hover:text-blue-electric"
              )}>
                <IconComponent className="h-5 w-5" />
              </div>

              {/* Enhanced Text Content */}
              <div className="flex-1 min-w-0 relative z-10">
                <div className={cn(
                  "font-semibold text-sm tracking-wide mb-1 transition-colors duration-300",
                  isSelected ? "text-navy-deep" : "text-text-primary group-hover:text-white"
                )}>
                  {category.name}
                </div>
                <div className={cn(
                  "text-xs leading-relaxed transition-colors duration-300",
                  isSelected ? "text-navy-deep/70" : "text-text-secondary/80 group-hover:text-text-secondary"
                )}>
                  {category.description}
                </div>
              </div>

              {/* Selection indicator */}
              {isSelected && (
                <div className="absolute right-2 top-1/2 transform -translate-y-1/2 w-1 h-8 bg-navy-deep/30 rounded-full"></div>
              )}
            </button>
          );
        })}
      </div>

      {/* Enhanced Footer */}
      <div className="p-4 border-t border-grey-600/30 bg-gradient-to-r from-navy-medium/50 to-navy-light/30">
        <div className="text-xs text-text-secondary/70 text-center space-y-1">
          <div className="flex items-center justify-center gap-2">
            <div className="w-1 h-1 rounded-full bg-blue-electric/60"></div>
            <p className="font-medium">Select a category to explore</p>
            <div className="w-1 h-1 rounded-full bg-blue-electric/60"></div>
          </div>
          <p className="text-text-secondary/50">Specialized AI agents for every task</p>
        </div>
      </div>
    </nav>
  );
};