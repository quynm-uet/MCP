"""Tool for finding user or contact records in sys_user table."""

from typing import Dict, List, Type

from mcp_core import InMemoryDatabase, Tool
from pydantic import BaseModel, ConfigDict, Field

from ..models import SysUser


class FindUserInput(BaseModel):
    """Input model for FindUser tool."""

    model_config = ConfigDict(extra="forbid")

    by: Dict[str, str] = Field(
        ...,
        description="Search criteria. Provide ONE of: {'sys_id': '...'}, {'email': '...'}, {'user_name': '...'}, or {'name_contains': '...'} for partial name matching.",
        examples=[
            {"email": "john.doe@example.com"},
            {"sys_id": "a8f98bb0eb32010045e1a5115206fecb"},
            {"user_name": "john.doe"},
            {"name_contains": "John"}
        ]
    )


class FindUserOutput(BaseModel):
    """Output model for FindUser tool."""

    model_config = ConfigDict(extra="forbid")

    users: List[SysUser] = Field(
        description="Array of matching users (sys_id, email, user_name lookups return 0-1 results; name_contains may return multiple).",
        examples=[[
            {
                "sys_id": "a8f98bb0eb32010045e1a5115206fecb",
                "user_name": "john.doe",
                "email": "john.doe@example.com",
                "first_name": "John",
                "last_name": "Doe",
                "name": "John Doe",
                "company": "81ffd7d70a0a0b6400a0c1e8272dcb80",
                "active": True
            }
        ]]
    )


class FindUser(Tool):
    """Tool for finding users in sys_user table."""

    @property
    def name(self) -> str:
        return "find_user"

    @property
    def description(self) -> str:
        return "Find user or contact records in sys_user table."

    @property
    def request_model(self) -> Type[BaseModel]:
        return FindUserInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return FindUserOutput

    async def run(self, db: InMemoryDatabase, request: FindUserInput) -> FindUserOutput:
        """Execute the tool to find users."""
        try:
            # Get all users
            all_users = db.get_all(SysUser)
            
            # Determine search type and filter
            search_criteria = request.by
            
            if not search_criteria:
                raise Tool.ExecutionError("Search criteria 'by' must contain at least one field")
            
            if len(search_criteria) > 1:
                raise Tool.ExecutionError("Search criteria 'by' must contain exactly one field")
            
            search_key = list(search_criteria.keys())[0]
            search_value = search_criteria[search_key]
            
            matched_users = []
            
            if search_key == "sys_id":
                # Exact match by sys_id
                for user in all_users:
                    if user.sys_id == search_value:
                        matched_users.append(user)
                        break
            
            elif search_key == "email":
                # Exact match by email
                for user in all_users:
                    if user.email == search_value:
                        matched_users.append(user)
                        break
            
            elif search_key == "user_name":
                # Exact match by user_name
                for user in all_users:
                    if user.user_name == search_value:
                        matched_users.append(user)
                        break
            
            elif search_key == "name_contains":
                # Case-insensitive substring match on name
                search_lower = search_value.lower()
                for user in all_users:
                    if search_lower in user.name.lower():
                        matched_users.append(user)
            
            else:
                raise Tool.ExecutionError(
                    f"Invalid search key '{search_key}'. Must be one of: sys_id, email, user_name, name_contains"
                )
            
            return FindUserOutput(users=matched_users)
        
        except Tool.ExecutionError:
            raise
        except Exception as e:
            raise Tool.ExecutionError(f"Failed to find user: {str(e)}")
