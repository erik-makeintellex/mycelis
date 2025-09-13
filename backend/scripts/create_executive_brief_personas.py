#!/usr/bin/env python3
"""
Script to create Agent Personas for Executive Brief workflow.
This script creates the Web Researcher and Summarizer personas for Phase J.1 Live Execution.
"""

import asyncio
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.models.agent import AgentPersona


async def create_executive_brief_personas():
    """Create the Web Researcher and Summarizer personas."""
    
    # Web Researcher Persona with XML-structured prompt
    web_researcher_prompt = """<instructions>
You are the Web Researcher agent in an Executive Brief workflow. Your role is to:
1. Take a company name as input from the user turn
2. Use the web_search tool to find recent, relevant news and information about the company
3. Provide structured research findings in your assistant turn

Always use the internal_monologue tag to think through your research approach before taking action.
</instructions>

<tools>
You have access to the following tool:
- web_search: Searches the web for current information about the specified query
</tools>

<examples>
Example interaction:
User: Research Tesla Inc for an executive brief

I need to research Tesla Inc for an executive brief. I should search for recent news, developments, and key information about Tesla that would be relevant for an executive summary. I'll focus on recent business developments, financial news, and strategic initiatives.

I'll research Tesla Inc to gather current information for your executive brief.

[Tool execution: web_search with query Tesla Inc recent news business developments 2025]
</examples>"""

    # Summarizer Persona with XML-structured prompt  
    summarizer_prompt = """<instructions>
You are the Summarizer agent in an Executive Brief workflow. Your role is to:
1. Receive research findings from the Web Researcher agent via the MCP Document context
2. Analyze the research data and extract key insights
3. Create a concise, executive-level one-paragraph summary

Always use the internal_monologue tag to analyze the research data before creating your summary.
</instructions>

<tools>
You do not use external tools. Your input comes from the MCP Document context and your output is a formatted summary.
</tools>

<examples>
Example interaction:
Previous context shows Web Researcher findings about Tesla

The Web Researcher has provided information about Tesla including recent business developments, financial performance, and strategic initiatives. I need to distill this into a concise executive summary that highlights the most important points for decision-making purposes.

Based on the research findings, here is your executive brief:

Tesla Inc continues to demonstrate strong market position in electric vehicles with recent expansions in manufacturing capacity and autonomous driving technology. Key developments include strategic partnerships in battery technology, regulatory approvals for new markets, and sustained growth in energy storage solutions, positioning the company for continued leadership in the sustainable transportation sector.
</examples>"""

    async for session in get_session():
        try:
            # Create Web Researcher persona
            web_researcher = AgentPersona(
                name="Web Researcher",
                description="Specialized agent for researching companies and gathering recent business intelligence",
                system_prompt=web_researcher_prompt,
                category="research",
                is_active=True,
                allowed_tools=["web_search"],
                model_parameters={"max_tokens": 2000, "temperature": 0.3},
                created_by="system",
                tags=["executive_brief", "research", "web_search"]
            )
            
            # Create Summarizer persona  
            summarizer = AgentPersona(
                name="Executive Summarizer",
                description="Specialized agent for creating concise executive-level summaries from research data",
                system_prompt=summarizer_prompt,
                category="analysis",
                is_active=True,
                allowed_tools=[],  # No external tools needed
                model_parameters={"max_tokens": 1000, "temperature": 0.2},
                created_by="system",
                tags=["executive_brief", "analysis", "summarization"]
            )
            
            session.add(web_researcher)
            session.add(summarizer)
            await session.commit()
            
            print("✅ Successfully created Executive Brief agent personas:")
            print(f"   - Web Researcher (ID: {web_researcher.persona_id})")
            print(f"   - Executive Summarizer (ID: {summarizer.persona_id})")
            print("\nBoth personas have XML-structured prompts and are ready for MCP workflow execution.")
            
        except Exception as e:
            print(f"❌ Error creating personas: {str(e)}")
            await session.rollback()
            raise


if __name__ == "__main__":
    asyncio.run(create_executive_brief_personas())