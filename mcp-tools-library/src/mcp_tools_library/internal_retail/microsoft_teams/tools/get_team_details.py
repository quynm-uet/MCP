from typing import Optional, Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from pydantic import BaseModel, ConfigDict, Field


class GetTeamDetailsInput(BaseModel):
    team_id: str = Field(
        ...,
        description="Team ID",
        min_length=1,
        examples=["TEAM-12345"],
    )


class GetTeamDetailsOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    team_id: Optional[str] = Field(None, description="Team ID")
    name: Optional[str] = Field(None, description="Team name")
    members_count: Optional[int] = Field(None, description="Members count", ge=0)
    # The 'error' field is commented out because the project's convention
    # is to raise Tool.ExecutionError for errors, not to return an error field.
    # error: Optional[str] = Field(default=None, description="Error message if failed")


class GetTeamDetails(Tool):
    @property
    def name(self) -> str:
        return "get_team_details"

    @property
    def description(self) -> str:
        return "Gets basic details about a Microsoft Teams team by ID"

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetTeamDetailsInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetTeamDetailsOutput

    async def run(self, db: InMemoryDatabase, request: GetTeamDetailsInput) -> GetTeamDetailsOutput:
        # Placeholder: replace with real model lookup when models and data are added
        return GetTeamDetailsOutput(
            team_id=request.team_id,
            name="Demo Team",
            members_count=3,
        )
