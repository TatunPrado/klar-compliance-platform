"""
Klar Compliance Platform - Base Agent
Abstract base class for all compliance agents.
All agents share the ComplianceContext and follow the same lifecycle.
"""
from abc import ABC, abstractmethod
from typing import Optional
from datetime import datetime
import traceback

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from Shared.models import ComplianceContext, AgentExecution, AgentStatus


class BaseComplianceAgent(ABC):
    """
    Base class for all compliance agents.
    
    Lifecycle:
    1. initialize() - Set up agent with context
    2. validate_dependencies() - Check required inputs
    3. execute() - Main agent logic
    4. produce_output() - Write results to context
    5. cleanup() - Release resources
    """
    
    AGENT_NAME: str = "base_agent"
    AGENT_DESCRIPTION: str = "Base compliance agent"
    REQUIRED_DEPENDENCIES: list = []
    
    def __init__(self):
        self.context: Optional[ComplianceContext] = None
        self.execution: Optional[AgentExecution] = None
        self._errors: list = []
        self._warnings: list = []
    
    def run(self, context: ComplianceContext) -> ComplianceContext:
        """Execute the full agent lifecycle."""
        self.context = context
        self.execution = AgentExecution(
            agent_name=self.AGENT_NAME,
            status=AgentStatus.RUNNING,
            started_at=datetime.now().isoformat()
        )
        context.agent_executions.append(self.execution)
        
        try:
            self.initialize()
            
            missing = self.validate_dependencies()
            if missing:
                self._warnings.append(f"Dependencias faltantes: {missing}")
            
            self.execute()
            
            self.produce_output()
            
            self.execution.status = AgentStatus.COMPLETED
            self.execution.completed_at = datetime.now().isoformat()
            context.mark_agent_completed(self.AGENT_NAME, self._get_output_summary())
            
        except Exception as e:
            self.execution.status = AgentStatus.FAILED
            self.execution.error_message = str(e)
            self.execution.completed_at = datetime.now().isoformat()
            self._errors.append(str(e))
            traceback.print_exc()
        
        finally:
            self.cleanup()
        
        context.updated_at = datetime.now().isoformat()
        return context
    
    def initialize(self):
        """Set up agent state. Override in subclasses."""
        pass
    
    def validate_dependencies(self) -> list:
        """Check that required context data exists. Returns list of missing deps."""
        missing = []
        for dep in self.REQUIRED_DEPENDENCIES:
            if dep == "due_diligence" and not self.context.due_diligence.dd_id:
                missing.append("Due Diligence results")
            elif dep == "company" and not self.context.company.razon_social:
                missing.append("Company profile")
            elif dep == "risks" and not self.context.risks:
                missing.append("Risk assessment")
            elif dep == "policies" and not self.context.policies:
                missing.append("Generated policies")
        return missing
    
    @abstractmethod
    def execute(self):
        """Main agent logic. Must be implemented by subclasses."""
        pass
    
    def produce_output(self):
        """Write results to context. Override for custom output."""
        pass
    
    def cleanup(self):
        """Release resources. Override if needed."""
        pass
    
    def _get_output_summary(self) -> str:
        """Get summary of what this agent produced."""
        return f"{self.AGENT_NAME} completado"
    
    def add_error(self, error: str):
        self._errors.append(error)
    
    def add_warning(self, warning: str):
        self._warnings.append(warning)
    
    @property
    def has_errors(self) -> bool:
        return len(self._errors) > 0
    
    @property
    def errors(self) -> list:
        return self._errors
    
    @property
    def warnings(self) -> list:
        return self._warnings
