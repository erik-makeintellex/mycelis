/**
 * Button component with MakeIntellex design system styling.
 */

import React from 'react';
import { cn } from '../../utils/cn';

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'ghost' | 'success' | 'warning' | 'danger';
  size?: 'sm' | 'md' | 'lg';
  className?: string;
  children: React.ReactNode;
}

export const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ variant = 'primary', size = 'md', className, children, ...props }, ref) => {
    // Define inline styles for better CSS specificity
    const getInlineStyles = (variant: string, size: string) => {
      const baseStyle = {
        display: 'inline-flex',
        alignItems: 'center',
        justifyContent: 'center',
        borderRadius: '6px',
        fontWeight: '500',
        transition: 'all 0.2s ease',
        cursor: 'pointer',
        border: '1px solid',
        outline: 'none',
        userSelect: 'none' as const,
        margin: '0',
        boxSizing: 'border-box' as const,
        textDecoration: 'none',
        whiteSpace: 'nowrap' as const,
      };

      const sizeStyles = {
        sm: { height: '36px', padding: '0 16px', fontSize: '12px' },
        md: { height: '40px', padding: '0 20px', fontSize: '14px' },
        lg: { height: '48px', padding: '0 24px', fontSize: '16px' },
      };

      const variantStyles = {
        primary: {
          backgroundColor: '#00BFFF',
          color: '#0B1426',
          borderColor: 'rgba(0, 191, 255, 0.3)',
          boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)',
        },
        secondary: {
          backgroundColor: '#374151',
          color: '#FFFFFF',
          borderColor: 'rgba(71, 85, 105, 0.5)',
          boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)',
        },
        success: {
          backgroundColor: '#059669',
          color: '#FFFFFF',
          borderColor: 'rgba(34, 197, 94, 0.5)',
          boxShadow: '0 4px 6px -1px rgba(34, 197, 94, 0.2)',
        },
        warning: {
          backgroundColor: '#F59E0B',
          color: '#0B1426',
          borderColor: 'rgba(245, 158, 11, 0.5)',
          boxShadow: '0 4px 6px -1px rgba(245, 158, 11, 0.2)',
        },
        danger: {
          backgroundColor: '#DC2626',
          color: '#FFFFFF',
          borderColor: 'rgba(220, 38, 38, 0.5)',
          boxShadow: '0 4px 6px -1px rgba(220, 38, 38, 0.2)',
        },
        ghost: {
          backgroundColor: 'transparent',
          color: '#8FA8CC',
          borderColor: 'transparent',
          boxShadow: 'none',
        },
      };

      return {
        ...baseStyle,
        ...sizeStyles[size as keyof typeof sizeStyles],
        ...variantStyles[variant as keyof typeof variantStyles],
      };
    };

    const handleMouseEnter = (e: React.MouseEvent<HTMLButtonElement>) => {
      const button = e.currentTarget;
      button.style.transform = 'scale(1.02)';

      switch (variant) {
        case 'primary':
          button.style.backgroundColor = '#00A3FF';
          break;
        case 'secondary':
          button.style.backgroundColor = '#4B5563';
          break;
        case 'success':
          button.style.backgroundColor = '#10B981';
          break;
        case 'warning':
          button.style.backgroundColor = '#F3A014';
          break;
        case 'danger':
          button.style.backgroundColor = '#EF4444';
          break;
        case 'ghost':
          button.style.backgroundColor = 'rgba(26, 43, 71, 0.6)';
          button.style.color = '#FFFFFF';
          break;
      }
    };

    const handleMouseLeave = (e: React.MouseEvent<HTMLButtonElement>) => {
      const button = e.currentTarget;
      button.style.transform = 'scale(1)';

      const originalStyles = getInlineStyles(variant, size);
      button.style.backgroundColor = originalStyles.backgroundColor as string;
      button.style.color = originalStyles.color as string;
    };

    const inlineStyles = getInlineStyles(variant, size);
    const { style: propStyle, ...otherProps } = props;
    const combinedStyles = {
      ...inlineStyles,
      ...(propStyle || {})
    };

    return (
      <button
        style={combinedStyles}
        className={className}
        onMouseEnter={handleMouseEnter}
        onMouseLeave={handleMouseLeave}
        ref={ref}
        {...otherProps}
      >
        {children}
      </button>
    );
  }
);

Button.displayName = "Button";