/**
 * VerticalFilterSidebar - Explicit vertical layout for filter checkboxes
 * Forces vertical stacking to resolve horizontal layout issues
 */

import React from 'react';

interface VerticalFilterSidebarProps {
  selectedCategories: string[];
  selectedProviders: string[];
  onCategoryToggle: (category: string) => void;
  onProviderToggle: (provider: string) => void;
}

const CATEGORIES = [
  'Research & Analysis',
  'Content & Documentation',
  'Financial Analysis',
  'Creative Writing',
  'Technical Support',
  'Data Processing'
];

const PROVIDERS = [
  { value: 'claude-3.5-sonnet', label: 'Claude 3.5 Sonnet' },
  { value: 'claude-3-haiku', label: 'Claude 3 Haiku' },
  { value: 'gpt-4o', label: 'GPT-4o' },
  { value: 'gpt-4o-mini', label: 'GPT-4o Mini' },
  { value: 'gemini-1.5-pro', label: 'Gemini 1.5 Pro' },
  { value: 'gemini-1.5-flash', label: 'Gemini 1.5 Flash' }
];

export const VerticalFilterSidebar: React.FC<VerticalFilterSidebarProps> = ({
  selectedCategories,
  selectedProviders,
  onCategoryToggle,
  onProviderToggle
}) => {
  const isAllSelected = selectedCategories.includes('all');
  const isAllProvidersSelected = selectedProviders.includes('all');

  return (
    <div style={{ height: '100%', padding: '24px', display: 'flex', flexDirection: 'column', overflowY: 'auto' }}>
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
          const isChecked = selectedCategories.includes(category);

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
                  {category}
                </span>
              </label>
            </div>
          );
        })}
      </div>

      {/* Provider Filter Section */}
      <h2 style={{
        fontSize: '18px',
        fontWeight: '600',
        color: '#FFFFFF',
        marginBottom: '24px',
        marginTop: '32px',
        margin: 0
      }}>
        Filter by AI Provider
      </h2>

      {/* Provider Checkbox Container */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>

        {/* All Providers */}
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
              checked={isAllProvidersSelected}
              onChange={() => onProviderToggle('all')}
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
              All Providers
            </span>
          </label>
        </div>

        {/* Individual Providers */}
        {PROVIDERS.map((provider) => {
          const isChecked = selectedProviders.includes(provider.value);

          return (
            <div key={provider.value} style={{ width: '100%' }}>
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
                  onChange={() => onProviderToggle(provider.value)}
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
                  {provider.label}
                </span>
              </label>
            </div>
          );
        })}
      </div>
    </div>
  );
};