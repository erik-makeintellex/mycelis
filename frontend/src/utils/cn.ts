/**
 * Utility function for combining class names with conditional logic.
 *
 * Simple implementation for merging Tailwind CSS classes.
 */

export function cn(...classes: (string | undefined | null | false)[]): string {
  return classes.filter(Boolean).join(' ');
}