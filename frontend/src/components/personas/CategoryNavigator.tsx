/**
 * CategoryNavigator - Horizontal tab-style header for category-based browsing
 * Modern tab navigation for the Agent Library architecture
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
    <nav className="w-full bg-gradient-to-r from-navy-deep to-navy-light border-b border-grey-600/40 backdrop-blur-sm">
      {/* Header Section with Enhanced Library Title */}
      <div className="px-8 pt-6 pb-4">
        <div className="flex items-center gap-3 mb-2">
          <div className="w-2.5 h-2.5 rounded-full bg-blue-electric animate-pulse shadow-lg"></div>
          <h2 className="text-2xl font-bold text-text-primary tracking-tight leading-tight">Agent Library</h2>
        </div>
        <p className="text-base text-text-secondary/90 font-medium tracking-wide">Browse by function & expertise</p>
      </div>

      {/* Horizontal Tab Navigation with Enhanced Spacing */}
      <div className="flex items-center space-x-6 border-b border-gray-700/50 pb-6 px-8 overflow-x-auto scrollbar-hide">
        {categories.map((category, index) => {
          const IconComponent = category.icon;
          const isSelected = selectedCategory === category.id;

          return (
            <button
              key={category.id}
              onClick={() => onSelectCategory(category.id)}
              className={cn(
                "flex items-center gap-4 p-5 rounded-lg transition-all duration-300 group relative whitespace-nowrap min-w-fit",
                "hover:scale-[1.02] hover:shadow-lg",
                isSelected
                  ? "bg-navy-medium border-b-2 border-blue-electric text-text-primary shadow-lg"
                  : "text-text-secondary hover:bg-navy-medium/50 hover:text-text-primary border-b-2 border-transparent hover:border-blue-electric/30"
              )}
              style={{
                animationDelay: `${index * 100}ms`
              }}
            >
              {/* Enhanced Icon with Professional Styling */}
              <div className={cn(
                "p-3 rounded-lg transition-all duration-300 shadow-sm",
                isSelected
                  ? "bg-blue-electric/20 text-blue-electric shadow-blue-electric/20"
                  : "bg-gray-700/50 text-text-secondary group-hover:bg-blue-electric/10 group-hover:text-blue-electric group-hover:shadow-blue-electric/10"
              )}>
                <IconComponent className="h-6 w-6" />
              </div>

              {/* Enhanced Text Content with Better Typography */}
              <div className="flex flex-col items-start text-left space-y-1">
                <div className={cn(
                  "font-bold text-base tracking-wide transition-colors duration-300 leading-tight",
                  isSelected ? "text-text-primary" : "text-text-primary group-hover:text-white"
                )}>
                  {category.name}
                </div>
                <div className={cn(
                  "text-sm leading-relaxed transition-colors duration-300 font-medium max-w-48",
                  isSelected ? "text-text-secondary" : "text-text-secondary/70 group-hover:text-text-secondary"
                )}>
                  {category.description}
                </div>
              </div>

              {/* Active state indicator */}
              {isSelected && (
                <div className="absolute inset-0 bg-gradient-to-r from-blue-electric/10 to-transparent opacity-50 rounded-lg"></div>
              )}
            </button>
          );
        })}
      </div>
    </nav>
  );
};