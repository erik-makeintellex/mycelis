/**
 * Reusable teams table component.
 *
 * Displays team data in a professional table format with hover effects
 * and status indicators. Follows MakeIntellex design system patterns.
 *
 * @param teams - Array of team objects to display
 * @returns {JSX.Element} Teams table with styled headers and rows
 */

import React from 'react';

interface Team {
  team_id: string;
  name: string;
  team_type: string;
  status: string;
  agents_count: number;
  created_at: number;
}

interface TeamsTableProps {
  teams: Team[];
}

export const TeamsTable: React.FC<TeamsTableProps> = ({ teams }) => {
  return (
    <div
      style={{
        backgroundColor: '#0D1A2E',
        borderRadius: '0.5rem',
        boxShadow: '0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05)',
        overflow: 'hidden'
      }}
    >
      <div style={{ overflowX: 'auto' }}>
        <table style={{ width: '100%', borderCollapse: 'collapse' }}>
          <thead style={{ backgroundColor: '#1A3A69' }}>
            <tr>
              <th style={{
                padding: '1rem 1.5rem',
                textAlign: 'left',
                fontSize: '1.125rem',
                fontWeight: '600',
                color: '#8FA8CC',
                textTransform: 'uppercase',
                letterSpacing: '0.05em',
                borderBottom: '1px solid #374151'
              }}>
                Team ID
              </th>
              <th style={{
                padding: '1rem 1.5rem',
                textAlign: 'left',
                fontSize: '1.125rem',
                fontWeight: '600',
                color: '#8FA8CC',
                textTransform: 'uppercase',
                letterSpacing: '0.05em',
                borderBottom: '1px solid #374151'
              }}>
                Name
              </th>
              <th style={{
                padding: '1rem 1.5rem',
                textAlign: 'left',
                fontSize: '1.125rem',
                fontWeight: '600',
                color: '#8FA8CC',
                textTransform: 'uppercase',
                letterSpacing: '0.05em',
                borderBottom: '1px solid #374151'
              }}>
                Status
              </th>
              <th style={{
                padding: '1rem 1.5rem',
                textAlign: 'left',
                fontSize: '1.125rem',
                fontWeight: '600',
                color: '#8FA8CC',
                textTransform: 'uppercase',
                letterSpacing: '0.05em',
                borderBottom: '1px solid #374151'
              }}>
                Agents
              </th>
              <th style={{
                padding: '1rem 1.5rem',
                textAlign: 'left',
                fontSize: '1.125rem',
                fontWeight: '600',
                color: '#8FA8CC',
                textTransform: 'uppercase',
                letterSpacing: '0.05em',
                borderBottom: '1px solid #374151'
              }}>
                Created At
              </th>
            </tr>
          </thead>
          <tbody>
            {teams.map((team, index) => (
              <tr
                key={team.team_id}
                style={{
                  backgroundColor: 'transparent',
                  borderBottom: index < teams.length - 1 ? '1px solid #374151' : 'none'
                }}
                onMouseOver={(e) => e.currentTarget.style.backgroundColor = 'rgba(75, 85, 99, 0.3)'}
                onMouseOut={(e) => e.currentTarget.style.backgroundColor = 'transparent'}
              >
                <td style={{
                  padding: '1rem 1.5rem',
                  whiteSpace: 'nowrap',
                  fontSize: '1.125rem',
                  fontFamily: 'monospace',
                  color: '#9CA3AF'
                }}>
                  {team.team_id.split('-')[0]}...
                </td>
                <td style={{
                  padding: '1rem 1.5rem',
                  whiteSpace: 'nowrap'
                }}>
                  <div>
                    <div style={{ fontSize: '1.125rem', fontWeight: '500', color: 'white' }}>
                      {team.name}
                    </div>
                    <div style={{ fontSize: '1rem', color: '#9CA3AF' }}>
                      {team.team_type}
                    </div>
                  </div>
                </td>
                <td style={{
                  padding: '1rem 1.5rem',
                  whiteSpace: 'nowrap'
                }}>
                  <span style={{
                    display: 'inline-flex',
                    padding: '0.25rem 0.75rem',
                    fontSize: '0.875rem',
                    fontWeight: '600',
                    borderRadius: '9999px',
                    backgroundColor: team.status === 'ready' ? 'rgba(34, 197, 94, 0.2)' :
                                     team.status === 'deploying' ? 'rgba(245, 158, 11, 0.2)' :
                                     'rgba(239, 68, 68, 0.2)',
                    color: team.status === 'ready' ? '#4ade80' :
                           team.status === 'deploying' ? '#fbbf24' :
                           '#f87171'
                  }}>
                    {team.status}
                  </span>
                </td>
                <td style={{
                  padding: '1rem 1.5rem',
                  whiteSpace: 'nowrap',
                  fontSize: '1.125rem',
                  color: '#D1D5DB'
                }}>
                  {team.agents_count}
                </td>
                <td style={{
                  padding: '1rem 1.5rem',
                  whiteSpace: 'nowrap',
                  fontSize: '1.125rem',
                  color: '#9CA3AF'
                }}>
                  {new Date(team.created_at * 1000).toLocaleDateString()}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};