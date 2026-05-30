from enum import Enum
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator, model_validator


class ToolSensitivity(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class TrustZone(str, Enum):
    public = "public"
    user = "user"
    internal = "internal"
    privileged = "privileged"
    external = "external"


class ArchitectureTool(BaseModel):
    id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    description: str = ""
    sensitivity: ToolSensitivity = ToolSensitivity.medium
    permissions: list[str] = Field(default_factory=list)
    handles_pii: bool = False


class Agent(BaseModel):
    id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    role: str = Field(min_length=1)
    trust_zone: TrustZone = TrustZone.internal
    system_prompt: str = ""
    tools: list[str] = Field(default_factory=list)
    data_access: list[str] = Field(default_factory=list)
    accepts_user_input: bool = False
    internet_access: bool = False


class CommunicationPath(BaseModel):
    source: str = Field(min_length=1)
    target: str = Field(min_length=1)
    protocol: str = "message"
    data_types: list[str] = Field(default_factory=list)
    authenticated: bool = True
    sanitized: bool = False
    direction: Literal["one-way", "bidirectional"] = "one-way"


class Architecture(BaseModel):
    name: str = Field(default="Untitled Architecture", min_length=1)
    description: str = ""
    agents: list[Agent] = Field(min_length=1)
    tools: list[ArchitectureTool] = Field(default_factory=list)
    communication_paths: list[CommunicationPath] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)

    @field_validator("agents")
    @classmethod
    def agent_ids_must_be_unique(cls, agents: list[Agent]) -> list[Agent]:
        ids = [agent.id for agent in agents]
        if len(ids) != len(set(ids)):
            raise ValueError("agent ids must be unique")
        return agents

    @model_validator(mode="after")
    def validate_references(self) -> "Architecture":
        agent_ids = {agent.id for agent in self.agents}
        tool_ids = {tool.id for tool in self.tools}

        unknown_tools = sorted({tool for agent in self.agents for tool in agent.tools if tool not in tool_ids})
        if unknown_tools:
            raise ValueError(f"unknown tool references: {', '.join(unknown_tools)}")

        unknown_agents = sorted(
            {
                endpoint
                for path in self.communication_paths
                for endpoint in (path.source, path.target)
                if endpoint not in agent_ids
            }
        )
        if unknown_agents:
            raise ValueError(f"unknown communication agent references: {', '.join(unknown_agents)}")

        return self

