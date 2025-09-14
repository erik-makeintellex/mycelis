/**
 * TypeScript environment declarations for Vite development and build tooling.
 *
 * Defines environment variable types and import meta interfaces for the
 * Vite build system used by the Mycelis platform frontend. Provides
 * type safety for environment-based configuration and development tooling.
 *
 * Key Features:
 * - Type-safe access to VITE_API_URL and other environment variables
 * - Import meta interface extensions for Vite-specific functionality
 * - Development and production environment configuration support
 * - Integration with Vite client-side environment handling
 *
 * @fileoverview Environment type declarations for Vite build system
 */

/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_API_URL: string
  // more env variables...
}

interface ImportMeta {
  readonly env: ImportMetaEnv
}