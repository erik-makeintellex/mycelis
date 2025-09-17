"""
Task Listing Utility Functions for MYCELIS Platform.

Helper functions for task filtering, sorting, pagination, and sample
data generation. Used by the main listing functionality to process
task collections according to user preferences.
"""

import time
from typing import List, Optional
from uuid import UUID, uuid4

from .models import TaskStatusInfo, TaskResult, TaskStatus, TaskPriority


def generate_sample_tasks(current_time: float) -> List[TaskStatusInfo]:
    """
    Generate sample tasks for development and testing.

    Creates a diverse set of sample tasks with different statuses, priorities,
    and types to demonstrate the listing and filtering functionality.

    :param current_time: Current timestamp for calculating relative times
    :type current_time: float
    :return: List of sample task status objects
    :rtype: List[TaskStatusInfo]
    """
    return [
        TaskStatusInfo(
            task_id=uuid4(),
            title="Executive Brief - Q4 Performance Analysis",
            description="Generate comprehensive executive briefing on Q4 performance",
            task_type="executive_brief",
            status=TaskStatus.COMPLETED,
            priority=TaskPriority.HIGH,
            team_id=uuid4(),
            assigned_team_name="Executive Briefing Team Alpha",
            created_at=current_time - 3600,
            updated_at=current_time - 300,
            started_at=current_time - 3000,
            completed_at=current_time - 300,
            progress_percentage=100.0,
            current_step="Completed",
            parameters={"company_name": "MYCELIS Corp"},
            metadata={"requester": "CEO"},
            result=TaskResult(
                result_type="executive_summary",
                content={"title": "Q4 Executive Brief"},
                artifacts=[],
                metrics={"confidence_score": 0.95},
                created_at=current_time - 300
            )
        ),
        TaskStatusInfo(
            task_id=uuid4(),
            title="Market Research - AI Tools Landscape",
            description="Analyze competitive landscape in AI tools market",
            task_type="market_research",
            status=TaskStatus.RUNNING,
            priority=TaskPriority.MEDIUM,
            team_id=uuid4(),
            assigned_team_name="Market Research Team Beta",
            created_at=current_time - 1800,
            updated_at=current_time - 30,
            started_at=current_time - 900,
            completed_at=None,
            progress_percentage=45.0,
            current_step="Analyzing competitor pricing strategies",
            parameters={"market_segment": "AI_tools"},
            metadata={"department": "strategy"}
        ),
        TaskStatusInfo(
            task_id=uuid4(),
            title="Technical Review - Security Architecture",
            description="Review system security architecture and identify improvements",
            task_type="technical_review",
            status=TaskStatus.PENDING,
            priority=TaskPriority.URGENT,
            team_id=None,
            assigned_team_name=None,
            created_at=current_time - 300,
            updated_at=current_time - 300,
            started_at=None,
            completed_at=None,
            progress_percentage=0.0,
            current_step="Waiting for team assignment",
            parameters={"scope": "full_system"},
            metadata={"requester": "CTO", "security_level": "high"}
        ),
        TaskStatusInfo(
            task_id=uuid4(),
            title="Customer Survey Analysis",
            description="Analyze quarterly customer satisfaction survey results",
            task_type="data_analysis",
            status=TaskStatus.FAILED,
            priority=TaskPriority.LOW,
            team_id=uuid4(),
            assigned_team_name="Data Analysis Team Gamma",
            created_at=current_time - 7200,
            updated_at=current_time - 3600,
            started_at=current_time - 6000,
            completed_at=current_time - 3600,
            progress_percentage=25.0,
            current_step="Failed during data preprocessing",
            parameters={"survey_period": "Q4_2024"},
            metadata={"department": "customer_success"},
            error_message="Data format validation failed for survey responses"
        )
    ]


def apply_filters(
    tasks: List[TaskStatusInfo],
    status_filter: Optional[TaskStatus],
    priority_filter: Optional[TaskPriority],
    task_type_filter: Optional[str],
    team_id_filter: Optional[UUID]
) -> List[TaskStatusInfo]:
    """
    Apply filtering criteria to task list.

    Filters the task list based on provided criteria, supporting multiple
    simultaneous filters with AND logic.

    :param tasks: Original task list to filter
    :type tasks: List[TaskStatusInfo]
    :param status_filter: Status filter criteria
    :type status_filter: Optional[TaskStatus]
    :param priority_filter: Priority filter criteria
    :type priority_filter: Optional[TaskPriority]
    :param task_type_filter: Task type filter criteria
    :type task_type_filter: Optional[str]
    :param team_id_filter: Team ID filter criteria
    :type team_id_filter: Optional[UUID]
    :return: Filtered task list
    :rtype: List[TaskStatusInfo]
    """
    filtered_tasks = tasks

    if status_filter:
        filtered_tasks = [t for t in filtered_tasks if t.status == status_filter]
    if priority_filter:
        filtered_tasks = [t for t in filtered_tasks if t.priority == priority_filter]
    if task_type_filter:
        filtered_tasks = [t for t in filtered_tasks if t.task_type == task_type_filter]
    if team_id_filter:
        filtered_tasks = [t for t in filtered_tasks if t.team_id == team_id_filter]

    return filtered_tasks


def apply_sorting(
    tasks: List[TaskStatusInfo],
    sort_by: str,
    sort_order: str
) -> List[TaskStatusInfo]:
    """
    Apply sorting to task list.

    Sorts the task list by the specified field and order. Supports sorting
    by timestamps and priority levels.

    :param tasks: Task list to sort
    :type tasks: List[TaskStatusInfo]
    :param sort_by: Field name to sort by
    :type sort_by: str
    :param sort_order: Sort direction (asc or desc)
    :type sort_order: str
    :return: Sorted task list
    :rtype: List[TaskStatusInfo]
    """
    reverse_order = (sort_order == "desc")

    if sort_by == "created_at":
        tasks.sort(key=lambda x: x.created_at, reverse=reverse_order)
    elif sort_by == "updated_at":
        tasks.sort(key=lambda x: x.updated_at, reverse=reverse_order)
    elif sort_by == "priority":
        priority_order = {"low": 1, "medium": 2, "high": 3, "urgent": 4}
        tasks.sort(
            key=lambda x: priority_order.get(x.priority, 2),
            reverse=reverse_order
        )

    return tasks


def apply_pagination(
    tasks: List[TaskStatusInfo],
    page: int,
    page_size: int
) -> List[TaskStatusInfo]:
    """
    Apply pagination to task list.

    Extracts the appropriate page slice from the task list based on
    page number and page size parameters.

    :param tasks: Complete task list to paginate
    :type tasks: List[TaskStatusInfo]
    :param page: Page number (1-based)
    :type page: int
    :param page_size: Number of items per page
    :type page_size: int
    :return: Paginated task slice
    :rtype: List[TaskStatusInfo]
    """
    start_idx = (page - 1) * page_size
    end_idx = start_idx + page_size
    return tasks[start_idx:end_idx]