"""
Pre-built team definition templates for testing.

Mock team configurations for various AI Team Engine workflows.
"""

from typing import Dict, Any, List
from dataclasses import dataclass
import uuid


@dataclass
class TeamDefinitionTemplate:
    """Template for team definitions."""
    name: str
    description: str
    team_type: str
    agents: List[Dict[str, Any]]
    capabilities: List[str]
    expected_output_format: str
    max_execution_time_minutes: int = 30
    metadata: Dict[str, Any] = None


# Executive Briefing Team Template
EXECUTIVE_BRIEFING_TEAM = TeamDefinitionTemplate(
    name="Executive Briefing Team",
    description="AI team specialized in creating comprehensive executive briefings and strategic analysis reports",
    team_type="executive_briefing",
    agents=[
        {
            "name": "Research Analyst",
            "role": "researcher",
            "capabilities": ["market_research", "competitor_analysis", "data_gathering", "trend_analysis"],
            "model": "llama2:7b",
            "instructions": "Focus on gathering comprehensive market data, competitor information, and industry trends. Provide factual, well-sourced research findings."
        },
        {
            "name": "Business Analyst", 
            "role": "analyst",
            "capabilities": ["strategic_analysis", "financial_modeling", "risk_assessment", "swot_analysis"],
            "model": "codellama:13b",
            "instructions": "Analyze research findings to identify strategic insights, opportunities, and risks. Focus on actionable business intelligence."
        },
        {
            "name": "Executive Writer",
            "role": "writer",
            "capabilities": ["executive_summary", "report_writing", "presentation_creation", "professional_formatting"],
            "model": "mixtral:8x7b", 
            "instructions": "Create polished executive briefings using clear, professional language appropriate for C-level executives. Structure content logically with actionable recommendations."
        },
        {
            "name": "Quality Assurance",
            "role": "qa",
            "capabilities": ["content_review", "fact_checking", "formatting", "consistency_check"],
            "model": "llama2:7b",
            "instructions": "Review final output for accuracy, consistency, and professional quality. Ensure all claims are supported and formatting is consistent."
        }
    ],
    capabilities=[
        "market_analysis",
        "competitive_intelligence", 
        "strategic_planning",
        "executive_reporting",
        "risk_assessment",
        "opportunity_identification"
    ],
    expected_output_format="professional_executive_brief",
    max_execution_time_minutes=30,
    metadata={
        "target_audience": "C-level executives",
        "output_length": "2-4 pages",
        "required_sections": ["executive_summary", "key_findings", "recommendations", "risk_analysis"],
        "quality_threshold": 0.9
    }
)


# Market Research Team Template  
MARKET_RESEARCH_TEAM = TeamDefinitionTemplate(
    name="Market Research Team",
    description="Specialized team for comprehensive market analysis and consumer insights",
    team_type="market_research",
    agents=[
        {
            "name": "Market Researcher",
            "role": "researcher",
            "capabilities": ["market_sizing", "consumer_behavior", "trend_identification", "survey_analysis"],
            "model": "llama2:7b",
            "instructions": "Conduct thorough market research including size, growth, segmentation, and consumer behavior patterns."
        },
        {
            "name": "Data Analyst",
            "role": "analyst", 
            "capabilities": ["statistical_analysis", "data_visualization", "correlation_analysis", "predictive_modeling"],
            "model": "codellama:13b",
            "instructions": "Analyze market data to identify patterns, correlations, and predictive insights. Create clear visualizations and statistical summaries."
        },
        {
            "name": "Industry Expert",
            "role": "domain_expert",
            "capabilities": ["industry_knowledge", "regulatory_analysis", "competitive_dynamics", "market_validation"],
            "model": "mixtral:8x7b",
            "instructions": "Provide deep industry context and validate findings against industry knowledge and regulatory considerations."
        }
    ],
    capabilities=[
        "market_sizing",
        "consumer_insights", 
        "competitive_analysis",
        "trend_forecasting",
        "market_segmentation"
    ],
    expected_output_format="market_research_report",
    max_execution_time_minutes=45
)


# Product Development Team Template
PRODUCT_DEVELOPMENT_TEAM = TeamDefinitionTemplate(
    name="Product Development Team", 
    description="AI team for product strategy, feature planning, and development roadmaps",
    team_type="product_development",
    agents=[
        {
            "name": "Product Manager",
            "role": "product_manager",
            "capabilities": ["product_strategy", "roadmap_planning", "feature_prioritization", "user_stories"],
            "model": "mixtral:8x7b",
            "instructions": "Define product strategy, create development roadmaps, and prioritize features based on user needs and business objectives."
        },
        {
            "name": "UX Researcher",
            "role": "ux_researcher", 
            "capabilities": ["user_research", "usability_analysis", "persona_development", "journey_mapping"],
            "model": "llama2:7b",
            "instructions": "Research user needs, behaviors, and pain points. Create user personas and journey maps to inform product decisions."
        },
        {
            "name": "Technical Architect",
            "role": "technical_lead",
            "capabilities": ["system_design", "technology_assessment", "scalability_analysis", "integration_planning"],
            "model": "codellama:13b", 
            "instructions": "Design technical architecture, assess technology options, and ensure scalability and integration requirements are met."
        }
    ],
    capabilities=[
        "product_strategy",
        "user_experience_design",
        "technical_architecture",
        "development_planning",
        "feature_specification"
    ],
    expected_output_format="product_development_plan",
    max_execution_time_minutes=60
)


# Content Creation Team Template
CONTENT_CREATION_TEAM = TeamDefinitionTemplate(
    name="Content Creation Team",
    description="AI team for creating marketing content, documentation, and communications",
    team_type="content_creation", 
    agents=[
        {
            "name": "Content Strategist",
            "role": "strategist",
            "capabilities": ["content_strategy", "audience_analysis", "brand_alignment", "channel_planning"],
            "model": "mixtral:8x7b",
            "instructions": "Develop content strategy aligned with brand voice and target audience across multiple channels."
        },
        {
            "name": "Copywriter",
            "role": "writer",
            "capabilities": ["copywriting", "creative_writing", "technical_writing", "seo_optimization"],
            "model": "llama2:7b", 
            "instructions": "Create engaging, on-brand copy for various formats and channels while maintaining consistent voice and style."
        },
        {
            "name": "Editor",
            "role": "editor",
            "capabilities": ["content_editing", "proofreading", "style_guide_enforcement", "quality_assurance"],
            "model": "llama2:7b",
            "instructions": "Edit and refine content for clarity, accuracy, and brand consistency. Ensure all content meets quality standards."
        }
    ],
    capabilities=[
        "content_strategy",
        "copywriting", 
        "brand_messaging",
        "multi_channel_content",
        "seo_optimization"
    ],
    expected_output_format="content_package",
    max_execution_time_minutes=25
)


# Financial Analysis Team Template
FINANCIAL_ANALYSIS_TEAM = TeamDefinitionTemplate(
    name="Financial Analysis Team",
    description="Specialized team for financial modeling, analysis, and reporting",
    team_type="financial_analysis",
    agents=[
        {
            "name": "Financial Analyst",
            "role": "analyst",
            "capabilities": ["financial_modeling", "ratio_analysis", "cash_flow_analysis", "valuation"],
            "model": "codellama:13b",
            "instructions": "Perform comprehensive financial analysis including modeling, ratios, cash flows, and valuations using industry best practices."
        },
        {
            "name": "Risk Analyst", 
            "role": "risk_specialist",
            "capabilities": ["risk_assessment", "scenario_analysis", "stress_testing", "compliance_review"],
            "model": "mixtral:8x7b",
            "instructions": "Assess financial risks, conduct scenario analysis, and ensure compliance with regulatory requirements."
        },
        {
            "name": "Investment Advisor",
            "role": "advisor",
            "capabilities": ["investment_analysis", "portfolio_optimization", "market_timing", "performance_evaluation"],
            "model": "llama2:7b",
            "instructions": "Provide investment recommendations based on financial analysis and market conditions."
        }
    ],
    capabilities=[
        "financial_modeling",
        "investment_analysis",
        "risk_management", 
        "performance_evaluation",
        "regulatory_compliance"
    ],
    expected_output_format="financial_analysis_report",
    max_execution_time_minutes=40
)


# All available team templates
TEAM_TEMPLATES = {
    "executive_briefing": EXECUTIVE_BRIEFING_TEAM,
    "market_research": MARKET_RESEARCH_TEAM,
    "product_development": PRODUCT_DEVELOPMENT_TEAM,
    "content_creation": CONTENT_CREATION_TEAM,
    "financial_analysis": FINANCIAL_ANALYSIS_TEAM
}


def get_team_template(team_type: str) -> TeamDefinitionTemplate:
    """Get team template by type."""
    template = TEAM_TEMPLATES.get(team_type)
    if not template:
        raise ValueError(f"Unknown team type: {team_type}. Available types: {list(TEAM_TEMPLATES.keys())}")
    return template


def create_custom_team_template(
    name: str,
    team_type: str,
    agents: List[Dict[str, Any]],
    capabilities: List[str],
    **kwargs
) -> TeamDefinitionTemplate:
    """Create a custom team template."""
    return TeamDefinitionTemplate(
        name=name,
        description=kwargs.get("description", f"Custom {team_type} team"),
        team_type=team_type,
        agents=agents,
        capabilities=capabilities,
        expected_output_format=kwargs.get("expected_output_format", "structured_report"),
        max_execution_time_minutes=kwargs.get("max_execution_time_minutes", 30),
        metadata=kwargs.get("metadata", {})
    )


def get_team_deployment_payload(team_type: str, company_name: str = None) -> Dict[str, Any]:
    """Get team deployment payload for API testing."""
    template = get_team_template(team_type)
    
    return {
        "team_name": template.name,
        "team_type": template.team_type,
        "description": template.description,
        "agents": template.agents,
        "capabilities": template.capabilities,
        "configuration": {
            "max_execution_time_minutes": template.max_execution_time_minutes,
            "expected_output_format": template.expected_output_format,
            "company_context": company_name or "TestCorp"
        },
        "metadata": template.metadata or {}
    }


def get_task_assignment_payload(
    team_type: str,
    task_title: str = None,
    task_description: str = None,
    company_name: str = "TestCorp"
) -> Dict[str, Any]:
    """Get task assignment payload for API testing."""
    template = get_team_template(team_type)
    
    default_titles = {
        "executive_briefing": f"Executive Briefing for {company_name}",
        "market_research": f"Market Analysis for {company_name}",
        "product_development": f"Product Strategy for {company_name}",
        "content_creation": f"Content Strategy for {company_name}",
        "financial_analysis": f"Financial Analysis for {company_name}"
    }
    
    default_descriptions = {
        "executive_briefing": f"Create a comprehensive executive briefing analyzing {company_name}'s market position, competitive advantages, and strategic opportunities.",
        "market_research": f"Conduct thorough market research and analysis for {company_name}'s industry and competitive landscape.",
        "product_development": f"Develop product strategy and roadmap recommendations for {company_name}'s product portfolio.",
        "content_creation": f"Create comprehensive content strategy and marketing materials for {company_name}.",
        "financial_analysis": f"Perform detailed financial analysis and investment recommendations for {company_name}."
    }
    
    return {
        "title": task_title or default_titles.get(team_type, f"{template.name} Task"),
        "description": task_description or default_descriptions.get(team_type, f"Execute {template.name.lower()} workflow for {company_name}"),
        "priority": "normal",
        "deadline": None,  # No deadline for testing
        "requirements": template.capabilities,
        "context": {
            "company_name": company_name,
            "expected_format": template.expected_output_format,
            "max_duration_minutes": template.max_execution_time_minutes
        }
    }