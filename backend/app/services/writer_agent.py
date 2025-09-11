"""
Writer Agent Service - NATS Event-Driven Implementation.

This agent service handles content generation by consuming research data
from the context and producing executive briefs, reports, and other
business documents.
"""

import asyncio
from datetime import datetime
from typing import Any, Dict

from app.services.base_agent import BaseAgent
from app.core.logging import get_logger

logger = get_logger(__name__)


class WriterAgent(BaseAgent):
    """
    Writer Agent for content generation and document creation.
    
    Takes research data from context and generates professional
    business documents like executive briefs, reports, summaries, etc.
    """
    
    def __init__(self):
        super().__init__(agent_type="writer")
    
    async def process_context(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process research data and generate content.
        
        Args:
            context: Current context state with research data
            
        Returns:
            Updated context with generated content
        """
        try:
            # Extract data for content generation
            user_request = context.get("task_metadata", {}).get("user_request", "")
            research_data = context.get("tool_outputs", {}).get("research_results", {})
            task_type = context.get("task_metadata", {}).get("task_type", "executive_brief")
            
            logger.info(
                "content_generation_started",
                user_request=user_request,
                task_type=task_type,
                has_research_data=bool(research_data)
            )
            
            # Simulate content generation processing time
            await asyncio.sleep(3)
            
            # Generate content based on task type
            generated_content = await self._generate_content(
                user_request, 
                research_data, 
                task_type
            )
            
            # Update context with generated content
            context["outputs"] = context.get("outputs", {})
            context["outputs"].update(generated_content)
            
            context["intermediate_results"] = context.get("intermediate_results", {})
            context["intermediate_results"]["content_generated"] = f"{task_type} created successfully"
            context["intermediate_results"]["content_generated_at"] = datetime.utcnow().isoformat()
            context["intermediate_results"]["word_count"] = generated_content.get("word_count", 0)
            
            # Update execution state
            context["execution_state"]["current_step"] = "content_generated"
            context["execution_state"]["next_agent"] = "formatter"
            
            logger.info(
                "content_generation_completed",
                task_type=task_type,
                word_count=generated_content.get("word_count", 0)
            )
            
            return context
            
        except Exception as e:
            logger.error(
                "content_generation_error",
                error=str(e),
                error_type=type(e).__name__
            )
            # Add error to context
            context["error_log"] = context.get("error_log", [])
            context["error_log"].append({
                "timestamp": datetime.utcnow().isoformat(),
                "agent": "writer",
                "error": str(e),
                "error_type": type(e).__name__
            })
            context["execution_state"]["completion_status"] = "error"
            return context
    
    async def _generate_content(
        self, 
        user_request: str, 
        research_data: Dict[str, Any],
        task_type: str
    ) -> Dict[str, Any]:
        """
        Generate content based on research data and task type.
        
        In production, this would integrate with AI models for
        actual content generation (GPT, Claude, local models, etc.)
        
        Args:
            user_request: Original user request
            research_data: Research findings from researcher agent
            task_type: Type of content to generate
            
        Returns:
            Generated content dictionary
        """
        if task_type == "executive_brief":
            return await self._generate_executive_brief(user_request, research_data)
        elif task_type == "market_analysis":
            return await self._generate_market_analysis(user_request, research_data)
        else:
            return await self._generate_general_report(user_request, research_data)
    
    async def _generate_executive_brief(
        self, 
        user_request: str, 
        research_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate an executive brief document."""
        
        # Extract key information
        findings = research_data.get("findings", [])
        key_metrics = research_data.get("key_metrics", {})
        sources = research_data.get("sources", [])
        
        # Generate executive brief content
        brief_content = f"""# Executive Brief: {user_request}

## Executive Summary

Based on comprehensive research and analysis, this executive brief provides strategic insights regarding **{user_request}**. Our analysis indicates significant opportunities for strategic decision-making and operational optimization.

## Key Findings

{chr(10).join([f"• **{finding}**" for finding in findings[:5]])}

## Strategic Metrics

{chr(10).join([f"• **{key}**: {value}" for key, value in key_metrics.items()])}

## Research Methodology

Our analysis employed a multi-faceted approach including:
• Market data analysis and trend identification
• Financial performance evaluation  
• Competitive landscape assessment
• Risk factor analysis

## Strategic Recommendations

### Immediate Actions (0-3 months)
• Conduct deeper analysis of identified opportunities
• Develop implementation roadmap for key initiatives
• Establish monitoring frameworks for critical metrics

### Medium-term Initiatives (3-12 months)  
• Execute strategic initiatives based on research findings
• Monitor market developments and competitive responses
• Optimize operations based on performance indicators

### Long-term Considerations (12+ months)
• Evaluate market position and strategic alignment
• Consider expansion opportunities in emerging areas
• Maintain competitive advantage through continuous innovation

## Risk Assessment

**Confidence Level**: {research_data.get('confidence_score', 85)}%

Primary risk factors include market volatility, competitive dynamics, and regulatory changes. Recommended mitigation strategies focus on diversification and adaptive planning.

## Data Sources

{chr(10).join([f"• {source}" for source in sources[:4]])}

---

*This executive brief was generated by the MYCELIS AI Workforce Platform on {datetime.utcnow().strftime('%B %d, %Y at %H:%M UTC')}*

*For questions or additional analysis, please contact the AI team coordinator.*
"""
        
        word_count = len(brief_content.split())
        
        return {
            "executive_brief": brief_content,
            "document_type": "executive_brief",
            "format": "markdown",
            "word_count": word_count,
            "sections": [
                "Executive Summary",
                "Key Findings", 
                "Strategic Metrics",
                "Research Methodology",
                "Strategic Recommendations",
                "Risk Assessment",
                "Data Sources"
            ],
            "generated_at": datetime.utcnow().isoformat(),
            "confidence_score": research_data.get("confidence_score", 85)
        }
    
    async def _generate_market_analysis(
        self, 
        user_request: str, 
        research_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate a market analysis report."""
        
        key_metrics = research_data.get("key_metrics", {})
        findings = research_data.get("findings", [])
        
        analysis_content = f"""# Market Analysis Report: {user_request}

## Market Overview

{key_metrics.get('market_size', 'Market size data not available')}
Growth Rate: {key_metrics.get('growth_rate', 'Growth data not available')}

## Key Market Insights

{chr(10).join([f"• {finding}" for finding in findings])}

## Competitive Position

{key_metrics.get('competitive_position', 'Competitive analysis pending')}

## Market Recommendations

Based on our analysis, we recommend continued monitoring of market trends and competitive developments.

---

*Generated by MYCELIS AI Team on {datetime.utcnow().strftime('%Y-%m-%d %H:%M')}*
"""
        
        return {
            "market_analysis": analysis_content,
            "document_type": "market_analysis",
            "format": "markdown",
            "word_count": len(analysis_content.split()),
            "generated_at": datetime.utcnow().isoformat()
        }
    
    async def _generate_general_report(
        self, 
        user_request: str, 
        research_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate a general research report."""
        
        findings = research_data.get("findings", [])
        
        report_content = f"""# Research Report: {user_request}

## Summary

This report provides an analysis of {user_request} based on available research data.

## Research Findings

{chr(10).join([f"• {finding}" for finding in findings])}

## Conclusion

Further analysis is recommended to develop actionable insights.

---

*Generated by MYCELIS AI Team on {datetime.utcnow().strftime('%Y-%m-%d %H:%M')}*
"""
        
        return {
            "research_report": report_content,
            "document_type": "research_report", 
            "format": "markdown",
            "word_count": len(report_content.split()),
            "generated_at": datetime.utcnow().isoformat()
        }


# Standalone service entry point
async def main():
    """Run the Writer Agent service."""
    agent = WriterAgent()
    try:
        await agent.start()
    except KeyboardInterrupt:
        logger.info("writer_agent_shutdown_requested")
    finally:
        await agent.stop()


if __name__ == "__main__":
    asyncio.run(main())