"""
Team Definition Models for MYCELIS Platform.

Defines the structure and configuration of AI Teams, including individual
agents, workflows, and coordination protocols. Teams are defined declaratively
and can be instantiated for task execution.
"""

from enum import Enum
from typing import Dict, List, Optional, Any, Union
from pydantic import BaseModel, Field
from uuid import UUID, uuid4


class AgentRole(str, Enum):
    """Standard agent roles within teams."""
    COORDINATOR = "coordinator"         # Orchestrates team workflow
    RESEARCHER = "researcher"          # Gathers and analyzes information  
    ANALYST = "analyst"               # Performs data analysis and reasoning
    WRITER = "writer"                 # Creates written content and reports
    REVIEWER = "reviewer"             # Reviews and quality-checks outputs
    SPECIALIST = "specialist"         # Domain-specific expertise
    VALIDATOR = "validator"           # Validates results and assumptions


class WorkflowStepType(str, Enum):
    """Types of workflow steps."""
    SEQUENTIAL = "sequential"         # Steps execute in order
    PARALLEL = "parallel"            # Steps execute concurrently
    CONDITIONAL = "conditional"       # Steps execute based on conditions
    LOOP = "loop"                    # Steps repeat until condition met
    HUMAN_REVIEW = "human_review"    # Requires human intervention


class AgentDefinition(BaseModel):
    """Definition of an individual agent within a team."""
    id: str = Field(..., description="Unique agent identifier")
    name: str = Field(..., description="Human-readable agent name")
    role: AgentRole = Field(..., description="Agent's role in the team")
    description: str = Field(..., description="Agent's purpose and responsibilities")
    
    # AI Configuration
    model_id: str = Field(..., description="AI model to use for this agent")
    system_prompt: str = Field(..., description="System prompt defining agent behavior")
    capabilities: List[str] = Field(default_factory=list, description="Agent capabilities")
    
    # Behavior Configuration
    max_iterations: int = Field(3, description="Maximum iterations for complex tasks")
    temperature: float = Field(0.7, description="AI model temperature")
    max_tokens: Optional[int] = Field(None, description="Maximum tokens per response")
    
    # Integration Configuration
    tools: List[str] = Field(default_factory=list, description="Available tools/functions")
    dependencies: List[str] = Field(default_factory=list, description="Required agent dependencies")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class WorkflowStep(BaseModel):
    """A step in the team's workflow."""
    id: str = Field(..., description="Unique step identifier")
    name: str = Field(..., description="Step name")
    step_type: WorkflowStepType = Field(..., description="Type of workflow step")
    description: str = Field(..., description="Step description")
    
    # Execution Configuration
    assigned_agents: List[str] = Field(..., description="Agents responsible for this step")
    input_requirements: List[str] = Field(default_factory=list, description="Required inputs")
    output_specifications: List[str] = Field(default_factory=list, description="Expected outputs")
    
    # Flow Control
    prerequisites: List[str] = Field(default_factory=list, description="Required preceding steps")
    success_criteria: List[str] = Field(default_factory=list, description="Step completion criteria")
    failure_handling: str = Field("retry", description="How to handle step failures")
    
    # Conditional Logic
    conditions: Dict[str, Any] = Field(default_factory=dict, description="Conditional execution logic")
    loop_config: Optional[Dict[str, Any]] = Field(None, description="Loop configuration if applicable")
    
    # Timing
    timeout_seconds: Optional[int] = Field(None, description="Step timeout")
    max_retries: int = Field(2, description="Maximum retry attempts")
    
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class TeamDefinition(BaseModel):
    """Complete definition of an AI team."""
    id: str = Field(..., description="Unique team identifier")
    name: str = Field(..., description="Human-readable team name")
    description: str = Field(..., description="Team purpose and capabilities")
    version: str = Field("1.0.0", description="Team definition version")
    
    # Team Composition
    agents: List[AgentDefinition] = Field(..., description="Team member agents")
    coordinator_agent: str = Field(..., description="ID of the coordinating agent")
    
    # Workflow Definition
    workflow: List[WorkflowStep] = Field(..., description="Team workflow steps")
    success_criteria: List[str] = Field(default_factory=list, description="Team success criteria")
    
    # Configuration
    max_execution_time: int = Field(3600, description="Maximum execution time in seconds")
    quality_gates: List[Dict[str, Any]] = Field(default_factory=list, description="Quality checkpoints")
    
    # Integration
    required_tools: List[str] = Field(default_factory=list, description="Required external tools")
    output_formats: List[str] = Field(default_factory=list, description="Supported output formats")
    
    # Metadata
    created_by: Optional[str] = Field(None, description="Team definition author")
    tags: List[str] = Field(default_factory=list, description="Team classification tags")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    
    def get_agent(self, agent_id: str) -> Optional[AgentDefinition]:
        """Get an agent by ID."""
        return next((agent for agent in self.agents if agent.id == agent_id), None)
    
    def get_coordinator(self) -> Optional[AgentDefinition]:
        """Get the coordinator agent."""
        return self.get_agent(self.coordinator_agent)
    
    def get_workflow_step(self, step_id: str) -> Optional[WorkflowStep]:
        """Get a workflow step by ID."""
        return next((step for step in self.workflow if step.id == step_id), None)
    
    def validate_definition(self) -> List[str]:
        """Validate the team definition and return any errors."""
        errors = []
        
        # Check coordinator exists
        if not self.get_coordinator():
            errors.append(f"Coordinator agent '{self.coordinator_agent}' not found in team")
        
        # Check agent dependencies
        agent_ids = {agent.id for agent in self.agents}
        for agent in self.agents:
            for dep in agent.dependencies:
                if dep not in agent_ids:
                    errors.append(f"Agent '{agent.id}' depends on unknown agent '{dep}'")
        
        # Check workflow step assignments
        for step in self.workflow:
            for agent_id in step.assigned_agents:
                if agent_id not in agent_ids:
                    errors.append(f"Step '{step.id}' assigned to unknown agent '{agent_id}'")
        
        # Check workflow step prerequisites
        step_ids = {step.id for step in self.workflow}
        for step in self.workflow:
            for prereq in step.prerequisites:
                if prereq not in step_ids:
                    errors.append(f"Step '{step.id}' requires unknown prerequisite '{prereq}'")
        
        return errors


# Pre-defined team templates
EXECUTIVE_BRIEFING_TEAM = TeamDefinition(
    id="executive_briefing",
    name="Executive Briefing Team",
    description="Generates comprehensive executive briefings with market analysis and recommendations",
    agents=[
        AgentDefinition(
            id="research_coordinator",
            name="Research Coordinator", 
            role=AgentRole.COORDINATOR,
            description="Orchestrates research activities and ensures comprehensive coverage",
            model_id="llama2",  # Will be configurable
            system_prompt="""You are a Research Coordinator responsible for orchestrating comprehensive business research.
Your role is to break down complex research requests into manageable tasks, assign work to team members,
and ensure all aspects of the research are covered. You maintain high standards for accuracy and completeness.""",
            capabilities=["task_planning", "team_coordination", "quality_assurance"]
        ),
        AgentDefinition(
            id="business_researcher",
            name="Business Researcher",
            role=AgentRole.RESEARCHER, 
            description="Conducts market research and gathers business intelligence",
            model_id="llama2",
            system_prompt="""You are a Business Researcher specializing in market analysis and competitive intelligence.
You gather comprehensive information about companies, markets, and business trends. You provide factual,
well-sourced research findings that support strategic business decisions.""",
            capabilities=["market_research", "competitive_analysis", "data_gathering"]
        ),
        AgentDefinition(
            id="business_analyst",
            name="Business Analyst",
            role=AgentRole.ANALYST,
            description="Analyzes research data and identifies key insights and trends",
            model_id="llama2",
            system_prompt="""You are a Business Analyst who transforms raw research data into actionable insights.
You identify patterns, trends, and strategic implications from business data. Your analysis helps executives
make informed decisions based on comprehensive data review.""",
            capabilities=["data_analysis", "trend_identification", "strategic_insights"]
        ),
        AgentDefinition(
            id="executive_writer",
            name="Executive Writer",
            role=AgentRole.WRITER,
            description="Creates executive-level content and briefing documents",
            model_id="llama2",
            system_prompt="""You are an Executive Writer who creates high-quality briefing documents for C-level executives.
Your writing is clear, concise, and actionable. You synthesize complex information into executive summaries
that enable quick decision-making while maintaining professional tone and structure.""",
            capabilities=["executive_writing", "document_synthesis", "strategic_communication"]
        ),
        AgentDefinition(
            id="quality_reviewer",
            name="Quality Reviewer",
            role=AgentRole.REVIEWER,
            description="Reviews and validates final deliverables for accuracy and completeness",
            model_id="llama2",
            system_prompt="""You are a Quality Reviewer ensuring all briefing documents meet executive standards.
You check for accuracy, completeness, clarity, and professional presentation. You identify gaps,
inconsistencies, or areas needing improvement before final delivery.""",
            capabilities=["quality_assurance", "document_review", "accuracy_validation"]
        )
    ],
    coordinator_agent="research_coordinator",
    workflow=[
        WorkflowStep(
            id="initialize_research",
            name="Initialize Research",
            step_type=WorkflowStepType.SEQUENTIAL,
            description="Analyze request and create research plan",
            assigned_agents=["research_coordinator"],
            output_specifications=["research_plan", "task_assignments"]
        ),
        WorkflowStep(
            id="gather_information",
            name="Gather Business Information",
            step_type=WorkflowStepType.PARALLEL,
            description="Conduct comprehensive business research",
            assigned_agents=["business_researcher"],
            prerequisites=["initialize_research"],
            output_specifications=["market_data", "competitive_intelligence", "business_metrics"]
        ),
        WorkflowStep(
            id="analyze_data",
            name="Analyze Research Data",
            step_type=WorkflowStepType.SEQUENTIAL,
            description="Analyze gathered data and identify key insights",
            assigned_agents=["business_analyst"],
            prerequisites=["gather_information"],
            input_requirements=["market_data", "competitive_intelligence", "business_metrics"],
            output_specifications=["analysis_results", "key_insights", "recommendations"]
        ),
        WorkflowStep(
            id="create_briefing",
            name="Create Executive Briefing",
            step_type=WorkflowStepType.SEQUENTIAL,
            description="Draft comprehensive executive briefing document",
            assigned_agents=["executive_writer"],
            prerequisites=["analyze_data"],
            input_requirements=["analysis_results", "key_insights", "recommendations"],
            output_specifications=["executive_brief_draft"]
        ),
        WorkflowStep(
            id="quality_review",
            name="Quality Review",
            step_type=WorkflowStepType.SEQUENTIAL,
            description="Review and validate briefing quality",
            assigned_agents=["quality_reviewer"],
            prerequisites=["create_briefing"],
            input_requirements=["executive_brief_draft"],
            output_specifications=["review_feedback", "quality_score"]
        ),
        WorkflowStep(
            id="finalize_deliverable",
            name="Finalize Deliverable",
            step_type=WorkflowStepType.SEQUENTIAL,
            description="Incorporate feedback and finalize briefing",
            assigned_agents=["research_coordinator", "executive_writer"],
            prerequisites=["quality_review"],
            input_requirements=["executive_brief_draft", "review_feedback"],
            output_specifications=["final_executive_briefing"]
        )
    ],
    success_criteria=[
        "Executive briefing contains comprehensive market analysis",
        "Document includes actionable recommendations",
        "Quality score exceeds 90%",
        "All requested topics are covered"
    ],
    max_execution_time=1800,  # 30 minutes
    output_formats=["pdf", "markdown", "json"],
    tags=["executive", "briefing", "analysis", "business_intelligence"]
)