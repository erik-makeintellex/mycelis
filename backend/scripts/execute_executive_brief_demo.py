#!/usr/bin/env python3
"""
Script to execute Executive Brief workflow demonstration.
This demonstrates Phase J.1 Live Execution with Web Researcher and Summarizer personas.
"""

import asyncio
import uuid
from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.models.task import Task, TaskContext
from app.models.agent import AgentPersona
from app.schemas.mcp.document import MCPDocument, MCPTurn
from app.services.event_publisher import event_publisher


async def execute_executive_brief_demo():
    """Execute a complete Executive Brief workflow demonstration."""
    
    print("🚀 Starting Phase J.1 Live Execution - Executive Brief Workflow Demonstration")
    print("=" * 80)
    
    async for session in get_session():
        try:
            # Step 1: Verify personas exist
            print("\n📋 Step 1: Verifying Agent Personas...")
            
            # Check Web Researcher
            result = await session.execute(
                select(AgentPersona).where(
                    AgentPersona.name == "Web Researcher",
                    AgentPersona.is_active == True
                )
            )
            web_researcher = result.scalar_one_or_none()
            
            if not web_researcher:
                raise Exception("Web Researcher persona not found or not active")
            
            print(f"   ✅ Web Researcher persona ready (ID: {web_researcher.persona_id})")
            print(f"      - Tools: {web_researcher.allowed_tools}")
            print(f"      - Category: {web_researcher.category}")
            
            # Check Executive Summarizer
            result = await session.execute(
                select(AgentPersona).where(
                    AgentPersona.name == "Executive Summarizer",
                    AgentPersona.is_active == True
                )
            )
            summarizer = result.scalar_one_or_none()
            
            if not summarizer:
                raise Exception("Executive Summarizer persona not found or not active")
            
            print(f"   ✅ Executive Summarizer persona ready (ID: {summarizer.persona_id})")
            print(f"      - Tools: {summarizer.allowed_tools}")
            print(f"      - Category: {summarizer.category}")
            
            # Step 2: Create Executive Brief Task
            print("\n📋 Step 2: Creating Executive Brief Task...")
            
            task = Task(
                task_id=uuid.uuid4(),
                title="Executive Brief for Tesla Inc",
                description="Research Tesla Inc and provide a concise executive summary",
                task_type="research",  # This will match the Web Researcher category
                status="created"
            )
            
            session.add(task)
            await session.commit()
            
            print(f"   ✅ Task created (ID: {task.task_id})")
            print(f"      - Title: {task.title}")
            print(f"      - Type: {task.task_type}")
            print(f"      - Status: {task.status}")
            
            # Step 3: Initialize MCP Document
            print("\n📋 Step 3: Initializing MCP Document...")
            
            # Create initial user turn
            user_turn = MCPTurn(
                role="user",
                content="Research Tesla Inc for an executive brief. Focus on recent business developments, financial performance, and strategic initiatives.",
                metadata={
                    "task_id": str(task.task_id),
                    "company_name": "Tesla Inc",
                    "request_type": "executive_brief"
                }
            )
            
            mcp_document = MCPDocument(
                document_id=str(uuid.uuid4()),
                task_id=str(task.task_id),
                status="active",
                turns=[user_turn],
                metadata={
                    "workflow_type": "executive_brief", 
                    "agent_sequence": ["Web Researcher", "Executive Summarizer"],
                    "current_step": 1,
                    "total_steps": 2
                }
            )
            
            # Store MCP Document in TaskContext
            task_context = TaskContext(
                task_id=task.task_id,
                context_data=mcp_document.model_dump(mode='json'),
                version=1,
                last_updated_by="demo_script"
            )
            
            session.add(task_context)
            await session.commit()
            
            print(f"   ✅ MCP Document initialized (ID: {mcp_document.document_id})")
            print(f"      - Initial turns: {len(mcp_document.turns)}")
            print(f"      - Status: {mcp_document.status}")
            
            # Step 4: Trigger Agent Factory
            print("\n📋 Step 4: Triggering Agent Factory...")
            
            # Publish task.start event to trigger the Agent Factory
            await event_publisher.publish_task_start(
                task_id=str(task.task_id),
                context={
                    "workflow_type": "executive_brief",
                    "company_name": "Tesla Inc",
                    "research_focus": "recent business developments, financial performance, strategic initiatives"
                }
            )
            
            print(f"   ✅ Published task.start event for task {task.task_id}")
            print(f"      - Agent Factory should pick up this event")
            print(f"      - Expected workflow: Web Researcher → Executive Summarizer")
            
            # Step 5: Monitor Progress
            print("\n📋 Step 5: Executive Brief Workflow Status")
            print("-" * 50)
            print("🎯 SUCCESS CRITERIA:")
            print("   1. Web Researcher agent receives task and uses web_search tool")
            print("   2. MCP Context Viewer shows live turn-by-turn progress")
            print("   3. Summarizer agent processes research and creates executive summary")
            print("   4. Final summary appears as assistant turn in UI")
            print("")
            print("📊 MONITORING:")
            print(f"   • Task ID: {task.task_id}")
            print(f"   • MCP Document ID: {mcp_document.document_id}")
            print(f"   • WebSocket endpoint: /ws/tasks/{task.task_id}")
            print(f"   • Frontend URL: http://localhost:3000/mcp-context-viewer (when frontend running)")
            print("")
            print("🔄 NEXT STEPS:")
            print("   1. Agent Factory should process the task.start event")
            print("   2. Web Researcher persona will be selected and executed")
            print("   3. WebSocket updates will stream to connected frontends")
            print("   4. Final executive summary will be generated")
            
            print("\n" + "=" * 80)
            print("✅ PHASE J.1 LIVE EXECUTION DEMONSTRATION INITIATED SUCCESSFULLY!")
            print("🎪 The Four Pillars Architecture is now executing its first AI-driven workflow!")
            print("=" * 80)
            
        except Exception as e:
            print(f"❌ Error executing demo: {str(e)}")
            await session.rollback()
            raise


if __name__ == "__main__":
    asyncio.run(execute_executive_brief_demo())