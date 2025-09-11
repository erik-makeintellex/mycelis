"""
Test fixtures and mock data for MYCELIS Platform.
"""

from .team_definitions import (
    TEAM_TEMPLATES, get_team_template, create_custom_team_template,
    get_team_deployment_payload, get_task_assignment_payload,
    EXECUTIVE_BRIEFING_TEAM, MARKET_RESEARCH_TEAM, PRODUCT_DEVELOPMENT_TEAM,
    CONTENT_CREATION_TEAM, FINANCIAL_ANALYSIS_TEAM
)

__all__ = [
    "TEAM_TEMPLATES",
    "get_team_template",
    "create_custom_team_template", 
    "get_team_deployment_payload",
    "get_task_assignment_payload",
    "EXECUTIVE_BRIEFING_TEAM",
    "MARKET_RESEARCH_TEAM",
    "PRODUCT_DEVELOPMENT_TEAM",
    "CONTENT_CREATION_TEAM",
    "FINANCIAL_ANALYSIS_TEAM"
]