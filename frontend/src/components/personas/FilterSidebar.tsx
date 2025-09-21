/**
 * FilterSidebar - Prescriptive implementation for Agent Persona Library
 *
 * Fixed-width vertical sidebar (w-72) with category filtering checkboxes.
 * Implements exact specifications from Phase 2 requirements.
 */

import React from 'react';

interface FilterSidebarProps {
  selectedCategories: string[];
  onCategoryToggle: (category: string) => void;
}

const CATEGORIES = [
  'Research & Analysis',
  'Content & Documentation',
  'Financial Analysis',
  'Creative Writing',
  'Technical Support',
  'Data Processing'
];

export const FilterSidebar: React.FC<FilterSidebarProps> = ({
  selectedCategories,
  onCategoryToggle
}) => {
  const isAllSelected = selectedCategories.includes('all');

  const handleAllCategoriesChange = () => {
    if (isAllSelected) {
      // If "All Categories" is checked, uncheck it (which will uncheck all others)
      onCategoryToggle('all');
    } else {
      // If "All Categories" is not checked, check it (which will check all others)
      onCategoryToggle('all');
    }
  };

  const handleCategoryChange = (category: string) => {
    onCategoryToggle(category);
  };

  return (
    <div className="h-full p-6 flex flex-col">
      {/* Header */}
      <h2 className="text-lg font-semibold text-text-primary mb-6">
        Filter by Category
      </h2>

      {/* Checkbox List - Force vertical layout */}
      <div className="flex flex-col gap-3">
        {/* All Categories Checkbox */}
        <div className="w-full">
          <label className="flex items-center space-x-3 p-3 rounded-lg hover:bg-navy-deep/50 cursor-pointer transition-colors">
            <input
              type="checkbox"
              checked={isAllSelected}
              onChange={handleAllCategoriesChange}
              className="w-4 h-4 text-blue-electric bg-navy-deep border-gray-600 rounded focus:ring-blue-electric focus:ring-2 flex-shrink-0 accent-blue-electric"
            />
            <span className="text-text-primary font-medium">All Categories</span>
          </label>
        </div>

        {/* Individual Category Checkboxes */}
        {CATEGORIES.map((category) => {
          const isChecked = isAllSelected || selectedCategories.includes(category);

          return (
            <div key={category} className="w-full">
              <label className="flex items-center space-x-3 p-3 rounded-lg hover:bg-navy-deep/50 cursor-pointer transition-colors">
                <input
                  type="checkbox"
                  checked={isChecked}
                  onChange={() => handleCategoryChange(category)}
                  disabled={isAllSelected}
                  className="w-4 h-4 text-blue-electric bg-navy-deep border-gray-600 rounded focus:ring-blue-electric focus:ring-2 disabled:opacity-50 flex-shrink-0 accent-blue-electric"
                />
                <span className={`font-medium ${isAllSelected ? 'text-text-secondary' : 'text-text-primary'}`}>
                  {category}
                </span>
              </label>
            </div>
          );
        })}
      </div>
    </div>
  );
};