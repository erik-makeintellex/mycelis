/**
 * Task Results Component
 * Display and manage completed executive brief results
 */

import React from 'react';
import { Download, Eye, Calendar, Clock } from 'lucide-react';
import { useTaskResult } from '../hooks/useApi';
import type { TaskStatusInfo } from '../services/types';

interface TaskResultsProps {
  tasks: TaskStatusInfo[];
  selectedTask: TaskStatusInfo | null;
  onSelectTask: (task: TaskStatusInfo) => void;
}

export const TaskResults: React.FC<TaskResultsProps> = ({
  tasks,
  selectedTask,
  onSelectTask
}) => {
  const { data: resultData, isLoading: isLoadingResult } = useTaskResult(
    selectedTask?.task_id || ''
  );

  const formatDate = (timestamp: number) => {
    return new Date(timestamp * 1000).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const downloadResult = (task: TaskStatusInfo, format: 'json' | 'pdf' | 'csv') => {
    // In a real implementation, this would call the API to generate and download the file
    console.log(`Downloading ${task.title} as ${format}`);
    
    // Mock download
    const data = JSON.stringify(task.result || {}, null, 2);
    const blob = new Blob([data], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${task.title.replace(/\s+/g, '_').toLowerCase()}.${format}`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
      {/* Results List */}
      <div className="lg:col-span-1 space-y-4">
        <h3 className="text-lg font-semibold text-primary">Completed Briefs</h3>
        <div className="space-y-3">
          {tasks.map((task) => (
            <div
              key={task.task_id}
              className={`card cursor-pointer transition-all ${
                selectedTask?.task_id === task.task_id
                  ? 'border-blue-electric shadow-glow'
                  : 'hover:border-blue-electric/40'
              }`}
              onClick={() => onSelectTask(task)}
            >
              <div className="space-y-2">
                <h4 className="font-semibold text-primary text-sm">{task.title}</h4>
                <div className="flex items-center space-x-2 text-xs text-secondary">
                  <Calendar size={12} />
                  <span>{formatDate(task.completed_at!)}</span>
                </div>
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2 text-xs text-secondary">
                    <Clock size={12} />
                    <span>
                      {Math.round(((task.completed_at! - task.started_at!) / 60))} min
                    </span>
                  </div>
                  <div className={`text-xs px-2 py-1 rounded-full ${
                    task.priority === 'urgent' ? 'bg-red-500/20 text-red-400' :
                    task.priority === 'high' ? 'bg-yellow-500/20 text-yellow-400' :
                    'bg-blue-500/20 text-blue-400'
                  }`}>
                    {task.priority}
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Result Details */}
      <div className="lg:col-span-2">
        {!selectedTask ? (
          <div className="card text-center py-12">
            <Eye className="w-6 h-6 text-secondary mx-auto mb-4" style={{ width: '24px', height: '24px', minWidth: '24px', minHeight: '24px' }} />
            <h3 className="text-lg font-semibold text-primary mb-2">Select a Brief</h3>
            <p className="text-secondary">
              Choose a completed executive brief from the list to view its results.
            </p>
          </div>
        ) : isLoadingResult ? (
          <div className="card text-center py-12">
            <div className="animate-spin w-8 h-8 border-2 border-blue-electric border-t-transparent rounded-full mx-auto mb-4" />
            <p className="text-secondary">Loading brief results...</p>
          </div>
        ) : (
          <div className="space-y-6">
            {/* Header */}
            <div className="card">
              <div className="flex items-start justify-between mb-4">
                <div>
                  <h2 className="text-xl font-bold text-primary">{selectedTask.title}</h2>
                  <p className="text-secondary mt-1">{selectedTask.description}</p>
                </div>
                <div className="flex space-x-2">
                  <button
                    onClick={() => downloadResult(selectedTask, 'json')}
                    className="btn btn-secondary text-xs px-3 py-1"
                  >
                    <Download size={12} />
                    JSON
                  </button>
                  <button
                    onClick={() => downloadResult(selectedTask, 'pdf')}
                    className="btn btn-secondary text-xs px-3 py-1"
                  >
                    <Download size={12} />
                    PDF
                  </button>
                </div>
              </div>

              <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                <div>
                  <span className="text-secondary">Company:</span>
                  <div className="font-semibold text-primary">
                    {selectedTask.parameters.company_name || 'N/A'}
                  </div>
                </div>
                <div>
                  <span className="text-secondary">Period:</span>
                  <div className="font-semibold text-primary">
                    {selectedTask.parameters.analysis_period || 'N/A'}
                  </div>
                </div>
                <div>
                  <span className="text-secondary">Team:</span>
                  <div className="font-semibold text-primary">
                    {selectedTask.assigned_team_name || 'N/A'}
                  </div>
                </div>
                <div>
                  <span className="text-secondary">Completed:</span>
                  <div className="font-semibold text-primary">
                    {formatDate(selectedTask.completed_at!)}
                  </div>
                </div>
              </div>
            </div>

            {/* Executive Summary */}
            {resultData?.content && (
              <div className="card">
                <h3 className="text-lg font-semibold text-primary mb-4">Executive Summary</h3>
                
                {resultData.content.summary && (
                  <div className="mb-6">
                    <h4 className="text-md font-semibold text-primary mb-2">Overview</h4>
                    <p className="text-secondary leading-relaxed">
                      {resultData.content.summary}
                    </p>
                  </div>
                )}

                {/* Key Metrics */}
                {resultData.content.key_metrics && (
                  <div className="mb-6">
                    <h4 className="text-md font-semibold text-primary mb-3">Key Performance Metrics</h4>
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                      {Object.entries(resultData.content.key_metrics as Record<string, any>).map(([key, value]) => (
                        <div key={key} className="bg-navy-deep/50 rounded-lg p-4 text-center">
                          <div className="text-2xl font-bold text-blue-electric mb-1">
                            {typeof value === 'number' ? 
                              (key.includes('percentage') || key.includes('margin') || key.includes('growth') 
                                ? `${value}%` 
                                : value.toLocaleString()
                              ) : value
                            }
                          </div>
                          <div className="text-sm text-secondary capitalize">
                            {key.replace(/_/g, ' ')}
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Recommendations */}
                {resultData.content.recommendations && (
                  <div className="mb-6">
                    <h4 className="text-md font-semibold text-primary mb-3">Strategic Recommendations</h4>
                    <div className="space-y-3">
                      {resultData.content.recommendations.map((rec: string, index: number) => (
                        <div key={index} className="flex items-start space-x-3">
                          <div className="bg-blue-electric/20 text-blue-electric rounded-full w-6 h-6 flex items-center justify-center text-xs font-bold mt-0.5">
                            {index + 1}
                          </div>
                          <p className="text-secondary flex-1">{rec}</p>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Risk Analysis */}
                {resultData.content.risks && (
                  <div className="mb-6">
                    <h4 className="text-md font-semibold text-primary mb-3">Risk Assessment</h4>
                    <div className="space-y-2">
                      {resultData.content.risks.map((risk: string, index: number) => (
                        <div key={index} className="flex items-start space-x-3">
                          <div className="bg-yellow-500/20 text-yellow-400 rounded-full w-6 h-6 flex items-center justify-center text-xs font-bold mt-0.5">
                            !
                          </div>
                          <p className="text-secondary flex-1">{risk}</p>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}

            {/* Artifacts */}
            {resultData?.artifacts && resultData.artifacts.length > 0 && (
              <div className="card">
                <h3 className="text-lg font-semibold text-primary mb-4">Generated Artifacts</h3>
                <div className="space-y-3">
                  {resultData.artifacts.map((artifact, index) => (
                    <div key={index} className="flex items-center space-x-3 p-3 bg-navy-deep/50 rounded-lg">
                      <Download className="w-5 h-5 text-blue-electric" />
                      <div className="flex-1">
                        <p className="text-primary font-medium">
                          {artifact.split('/').pop() || `Artifact ${index + 1}`}
                        </p>
                        <p className="text-xs text-secondary">{artifact}</p>
                      </div>
                      <button className="btn btn-primary text-xs px-3 py-1">
                        Download
                      </button>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Performance Metrics */}
            {resultData?.metrics && (
              <div className="card">
                <h3 className="text-lg font-semibold text-primary mb-4">Performance Metrics</h3>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                  {Object.entries(resultData.metrics).map(([key, value]) => (
                    <div key={key} className="text-center">
                      <div className="text-lg font-bold text-blue-electric">
                        {typeof value === 'number' ? 
                          (key.includes('time') ? `${Math.round(value)}s` : 
                           key.includes('score') ? `${(value * 100).toFixed(1)}%` :
                           value.toLocaleString()
                          ) : value
                        }
                      </div>
                      <div className="text-xs text-secondary capitalize">
                        {key.replace(/_/g, ' ')}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};