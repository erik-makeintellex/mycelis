/**
 * Reusable loading spinner component.
 *
 * Displays a consistent loading indicator with spinning animation
 * and customizable text. Used across multiple loading states.
 *
 * @param text - Loading text to display next to spinner
 * @returns {JSX.Element} Loading spinner with text
 */

import React from 'react';

interface LoadingSpinnerProps {
  text: string;
}

export const LoadingSpinner: React.FC<LoadingSpinnerProps> = ({ text }) => {
  return (
    <div style={{
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      padding: '3rem 0'
    }}>
      <div style={{
        width: '2rem',
        height: '2rem',
        borderRadius: '50%',
        border: '2px solid transparent',
        borderTop: '2px solid #00BFFF',
        animation: 'spin 1s linear infinite'
      }}></div>
      <span style={{ marginLeft: '0.75rem', color: '#8FA8CC', fontSize: '1.125rem' }}>
        {text}
      </span>
    </div>
  );
};