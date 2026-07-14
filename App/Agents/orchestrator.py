"""
Klar Compliance Platform - CCO Orchestrator Agent
The Chief Compliance Officer agent that orchestrates all other agents.
"""
from typing import Optional
from datetime import datetime

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from Shared.models import ComplianceContext, AgentStatus
from Agents.base_agent import BaseComplianceAgent


AGENT_ORDER = [
    "due_diligence_agent",
    "compliance_assessment_agent",
    "risk_matrix_agent",
    "policy_generator_agent",
    "code_of_ethics_agent",
    "procedure_generator_agent",
    "training_generator_agent",
    "evidence_manager_agent",
    "monitoring_agent",
    "regulatory_intelligence_agent",
]


class CCOOrchestrator(BaseComplianceAgent):
    """
    Chief Compliance Officer Agent.
    
    Does NOT generate content.
    Coordinates, orchestrates, and manages the flow of all agents.
    Decides which agents to run and in what order.
    """
    
    AGENT_NAME = "cco_orchestrator"
    AGENT_DESCRIPTION = "Orquestador Principal - Coordina todos los agentes de compliance"
    REQUIRED_DEPENDENCIES = ["company"]
    
    def __init__(self):
        super().__init__()
        self._agent_registry: dict = {}
        self._execution_plan: list = []
    
    def register_agent(self, agent_name: str, agent_instance: BaseComplianceAgent):
        """Register an agent for orchestration."""
        self._agent_registry[agent_name] = agent_instance
    
    def initialize(self):
        self._build_execution_plan()
    
    def _build_execution_plan(self):
        """Build execution plan based on context state."""
        self._execution_plan = []
        
        for agent_name in AGENT_ORDER:
            if agent_name in self._agent_registry:
                if not self.context.is_agent_completed(agent_name):
                    self._execution_plan.append(agent_name)
    
    def execute(self):
        """Execute all agents in the plan sequentially."""
        for agent_name in self._execution_plan:
            agent = self._agent_registry.get(agent_name)
            if agent:
                self.context = agent.run(self.context)
    
    def execute_agent(self, agent_name: str) -> ComplianceContext:
        """Execute a single specific agent."""
        agent = self._agent_registry.get(agent_name)
        if agent:
            self.context = agent.run(self.context)
        return self.context
    
    def get_status(self) -> dict:
        """Get current orchestration status."""
        return {
            "total_agents": len(AGENT_ORDER),
            "registered": len(self._agent_registry),
            "completed": len(self.context.get_completed_agents()) if self.context else 0,
            "pending": len(self._execution_plan),
            "execution_plan": self._execution_plan,
            "completed_agents": self.context.get_completed_agents() if self.context else [],
        }
    
    def get_next_agent(self) -> Optional[str]:
        """Get the next agent to execute."""
        for agent_name in self._execution_plan:
            if not self.context.is_agent_completed(agent_name):
                return agent_name
        return None
    
    def _get_output_summary(self) -> str:
        completed = self.context.get_completed_agents() if self.context else []
        return f"Orquestador CCO: {len(completed)}/{len(AGENT_ORDER)} agentes completados"
