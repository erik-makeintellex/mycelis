"""
Researcher Agent Service - NATS Event-Driven Implementation.

This agent service handles research tasks by subscribing to NATS events,
processing research requests, and publishing updated contexts back to NATS.
"""

import asyncio
from datetime import datetime
from typing import Any, Dict

from app.services.base_agent import BaseAgent
from app.core.logging import get_logger

logger = get_logger(__name__)


class ResearcherAgent(BaseAgent):
    """
    Researcher Agent for gathering information and data.
    
    Processes research requests and adds findings to the context.
    In production, this would integrate with real research tools,
    web search APIs, document analysis, etc.
    """
    
    def __init__(self):
        super().__init__(agent_type="researcher")
    
    async def process_context(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process research request and update context with findings.
        
        Args:
            context: Current context state
            
        Returns:
            Updated context with research results
        """
        try:
            # Extract research parameters
            user_request = context.get("task_metadata", {}).get("user_request", "")
            research_params = context.get("task_metadata", {}).get("parameters", {})
            
            logger.info(
                "research_processing_started",
                user_request=user_request,
                params=research_params
            )
            
            # Simulate research processing time
            await asyncio.sleep(2)
            
            # Perform mock research (in production, integrate with real tools)
            research_results = await self._perform_research(user_request, research_params)
            
            # Update context with research findings
            context["tool_outputs"] = context.get("tool_outputs", {})
            context["tool_outputs"]["research_results"] = research_results
            
            context["intermediate_results"] = context.get("intermediate_results", {})
            context["intermediate_results"]["research_summary"] = f"Completed research on: {user_request}"
            context["intermediate_results"]["research_completed_at"] = datetime.utcnow().isoformat()
            
            # Update execution state
            context["execution_state"]["current_step"] = "research_completed"
            context["execution_state"]["next_agent"] = "writer"
            
            logger.info(
                "research_processing_completed",
                findings_count=len(research_results.get("findings", [])),
                sources_count=len(research_results.get("sources", []))
            )
            
            return context
            
        except Exception as e:
            logger.error(
                "research_processing_error",
                error=str(e),
                error_type=type(e).__name__
            )
            # Add error to context
            context["error_log"] = context.get("error_log", [])
            context["error_log"].append({
                "timestamp": datetime.utcnow().isoformat(),
                "agent": "researcher",
                "error": str(e),
                "error_type": type(e).__name__
            })
            context["execution_state"]["completion_status"] = "error"
            return context
    
    async def _perform_research(
        self, 
        user_request: str, 
        params: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Perform the actual research work.
        
        This is a mock implementation. In production, this would:
        - Use web search APIs
        - Query databases
        - Analyze documents
        - Extract structured data
        
        Args:
            user_request: The research topic/question
            params: Additional research parameters
            
        Returns:
            Research results dictionary
        """
        # Extract company name or topic for research
        topic = user_request.strip()
        
        # Mock research data generation
        research_data = {
            "search_queries": [
                f"market analysis {topic}",
                f"financial performance {topic}",
                f"industry trends {topic}",
                f"competitive landscape {topic}"
            ],
            "findings": [
                f"Market Position: {topic} operates in a competitive sector with strong growth potential",
                f"Financial Health: Recent performance indicators show stable revenue trends for {topic}",
                f"Industry Analysis: The sector shows emerging opportunities in digital transformation",
                f"Competitive Landscape: Key competitors are adapting to market changes",
                f"Risk Assessment: Primary risks include market volatility and regulatory changes"
            ],
            "key_metrics": {
                "market_size": "Estimated $2.5B market opportunity",
                "growth_rate": "12% annual growth projected",
                "competitive_position": "Strong market presence",
                "risk_level": "Moderate"
            },
            "sources": [
                f"https://example.com/market-research/{topic.lower().replace(' ', '-')}",
                f"https://example.com/financial-analysis/{topic.lower().replace(' ', '-')}",
                f"https://example.com/industry-report/{topic.lower().replace(' ', '-')}",
                "https://example.com/competitive-intelligence-report"
            ],
            "research_methodology": [
                "Market data analysis",
                "Financial statement review",
                "Industry trend analysis", 
                "Competitive benchmarking"
            ],
            "confidence_score": 85,
            "research_duration": "2.1 seconds (simulated)",
            "data_freshness": datetime.utcnow().isoformat()
        }
        
        return research_data


# Standalone service entry point
async def main():
    """Run the Researcher Agent service."""
    agent = ResearcherAgent()
    try:
        await agent.start()
    except KeyboardInterrupt:
        logger.info("researcher_agent_shutdown_requested")
    finally:
        await agent.stop()


if __name__ == "__main__":
    asyncio.run(main())