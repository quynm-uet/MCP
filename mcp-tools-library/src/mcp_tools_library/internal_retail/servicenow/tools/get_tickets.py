"""Tool for retrieving tickets by ID or search criteria."""

from typing import List, Optional, Type, Union

from mcp_core import InMemoryDatabase, Tool
from pydantic import BaseModel, ConfigDict, Field

from ..models import Case, Incident, TicketIdentifier, TicketSearchCriteria


class GetTicketsInput(BaseModel):
    """Input model for GetTickets tool."""

    model_config = ConfigDict(extra="forbid")

    type: str = Field(
        ...,
        description="Ticket type: 'incident' or 'case'.",
        examples=["incident", "case"]
    )
    id: Optional[TicketIdentifier] = Field(
        None,
        description="Specific ticket identifier. Provide either number or sys_id. If provided, criteria is ignored.",
        examples=[{"number": "INC0001001"}, {"sys_id": "46f09e8a2ff72110dcbcf13c2799b694"}]
    )
    criteria: Optional[TicketSearchCriteria] = Field(
        None,
        description="Search filters. For incidents: caller_id. For cases: contact, account. Common: state (array), exclude_state (array), assignment_group, assigned_to, opened_at_from, opened_at_to, limit (default 20).",
        examples=[{
            "caller_id": "a8f98bb0eb32010045e1a5115206fecb",
            "state": [1, 2, 6],
            "exclude_state": [7, 8],
            "limit": 20
        }]
    )


class GetTicketsOutput(BaseModel):
    """Output model for GetTickets tool."""

    model_config = ConfigDict(extra="forbid")

    tickets: List[Union[Incident, Case]] = Field(
        description="Array of matching tickets (even for single ID lookup, returns array).",
        examples=[[{
            "sys_id": "46f09e8a2ff72110dcbcf13c2799b694",
            "number": "INC0001001",
            "short_description": "VPN connection failure",
            "state": 2,
            "priority": 3
        }]]
    )


class GetTickets(Tool):
    """Tool for retrieving tickets."""

    @property
    def name(self) -> str:
        return "get_tickets"

    @property
    def description(self) -> str:
        return "Retrieve tickets by ID or search with criteria."

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetTicketsInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetTicketsOutput

    def _matches_criteria(self, ticket: Union[Incident, Case], criteria: TicketSearchCriteria, ticket_type: str) -> bool:
        """Check if ticket matches search criteria."""
        # Check caller_id/contact
        if ticket_type == "incident" and criteria.caller_id:
            if ticket.caller_id != criteria.caller_id:
                return False
        elif ticket_type == "case":
            if criteria.contact and ticket.contact != criteria.contact:
                return False
            if criteria.account and ticket.account != criteria.account:
                return False
        
        # Check state filters
        if criteria.state:
            if ticket.state not in criteria.state:
                return False
        
        if criteria.exclude_state:
            if ticket.state in criteria.exclude_state:
                return False
        
        # Check assignment filters
        if criteria.assignment_group and ticket.assignment_group != criteria.assignment_group:
            return False
        
        if criteria.assigned_to and ticket.assigned_to != criteria.assigned_to:
            return False
        
        # Check date range filters
        if criteria.opened_at_from:
            if ticket.opened_at < criteria.opened_at_from:
                return False
        
        if criteria.opened_at_to:
            if ticket.opened_at > criteria.opened_at_to:
                return False
        
        return True

    async def run(self, db: InMemoryDatabase, request: GetTicketsInput) -> GetTicketsOutput:
        """Execute the tool to retrieve tickets."""
        try:
            ticket_type = request.type.lower()
            
            if ticket_type not in ["incident", "case"]:
                raise Tool.ExecutionError(f"Invalid ticket type '{ticket_type}'. Must be 'incident' or 'case'.")
            
            # Get all tickets of the specified type
            if ticket_type == "incident":
                all_tickets = db.get_all(Incident)
            else:
                all_tickets = db.get_all(Case)
            
            # If ID is provided, find specific ticket
            if request.id:
                if not request.id.number and not request.id.sys_id:
                    raise Tool.ExecutionError("Ticket identifier must contain either 'number' or 'sys_id'.")
                
                if request.id.number and request.id.sys_id:
                    raise Tool.ExecutionError("Ticket identifier must contain exactly one field: 'number' or 'sys_id'.")
                
                id_key = "number" if request.id.number else "sys_id"
                id_value = request.id.number if request.id.number else request.id.sys_id
                
                # Find the specific ticket
                matched_tickets = []
                for ticket in all_tickets:
                    if id_key == "number" and ticket.number == id_value:
                        matched_tickets.append(ticket)
                        break
                    elif id_key == "sys_id" and ticket.sys_id == id_value:
                        matched_tickets.append(ticket)
                        break
                
                return GetTicketsOutput(tickets=matched_tickets)
            
            # Otherwise, apply search criteria
            criteria = request.criteria or TicketSearchCriteria()
            limit = criteria.limit or 20
            
            matched_tickets = []
            for ticket in all_tickets:
                if self._matches_criteria(ticket, criteria, ticket_type):
                    matched_tickets.append(ticket)
                    if len(matched_tickets) >= limit:
                        break
            
            return GetTicketsOutput(tickets=matched_tickets)
        
        except Tool.ExecutionError:
            raise
        except Exception as e:
            raise Tool.ExecutionError(f"Failed to retrieve tickets: {str(e)}")
