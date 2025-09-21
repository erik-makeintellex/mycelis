/**
 * VerticalFilterSidebar - Explicit vertical layout for filter checkboxes
 * Forces vertical stacking to resolve horizontal layout issues
 */

import React from 'react';

interface VerticalFilterSidebarProps {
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

export const VerticalFilterSidebar: React.FC<VerticalFilterSidebarProps> = ({
  selectedCategories,
  onCategoryToggle
}) => {
  const isAllSelected = selectedCategories.includes('all');

  return (
    <div style={{ height: '100%', padding: '24px', display: 'flex', flexDirection: 'column' }}>
      {/* Header */}
      <h2 style={{
        fontSize: '18px',
        fontWeight: '600',
        color: '#FFFFFF',
        marginBottom: '24px',
        margin: 0
      }}>
        Filter by Category
      </h2>

      {/* Checkbox Container */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>

        {/* All Categories */}
        <div style={{ width: '100%' }}>
          <label style={{
            display: 'flex',
            alignItems: 'center',
            gap: '12px',
            padding: '12px',
            borderRadius: '8px',
            cursor: 'pointer',
            backgroundColor: 'transparent',
            transition: 'background-color 0.2s'
          }}
          onMouseEnter={(e) => e.currentTarget.style.backgroundColor = 'rgba(11, 20, 38, 0.5)'}
          onMouseLeave={(e) => e.currentTarget.style.backgroundColor = 'transparent'}
          >
            <input
              type="checkbox"
              checked={isAllSelected}
              onChange={() => onCategoryToggle('all')}
              style={{
                width: '16px',
                height: '16px',
                accentColor: '#00BFFF',
                cursor: 'pointer'
              }}
            />
            <span style={{
              color: '#FFFFFF',
              fontWeight: '500',
              fontSize: '14px'
            }}>
              All Categories
            </span>
          </label>
        </div>

        {/* Individual Categories */}
        {CATEGORIES.map((category) => {
          const isChecked = isAllSelected || selectedCategories.includes(category);

          return (
            <div key={category} style={{ width: '100%' }}>
              <label style={{
                display: 'flex',
                alignItems: 'center',
                gap: '12px',
                padding: '12px',
                borderRadius: '8px',
                cursor: 'pointer',
                backgroundColor: 'transparent',
                transition: 'background-color 0.2s'
              }}
              onMouseEnter={(e) => e.currentTarget.style.backgroundColor = 'rgba(11, 20, 38, 0.5)'}
              onMouseLeave={(e) => e.currentTarget.style.backgroundColor = 'transparent'}
              >
                <input
                  type="checkbox"
                  checked={isChecked}
                  onChange={() => onCategoryToggle(category)}
                  disabled={isAllSelected}
                  style={{
                    width: '16px',
                    height: '16px',
                    accentColor: '#00BFFF',
                    cursor: isAllSelected ? 'not-allowed' : 'pointer',
                    opacity: isAllSelected ? 0.5 : 1
                  }}
                />
                <span style={{
                  color: isAllSelected ? '#8FA8CC' : '#FFFFFF',
                  fontWeight: '500',
                  fontSize: '14px'
                }}>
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