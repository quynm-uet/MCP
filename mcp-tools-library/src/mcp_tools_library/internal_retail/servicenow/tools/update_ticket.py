"""Tool for updating incident or case tickets."""

from datetime import datetime, timezone
from typing import Optional, Type, Union

from mcp_core import InMemoryDatabase, Tool
from pydantic import BaseModel, ConfigDict, Field

from ..models import (
    Case,
    CaseUpdateInput,
    Incident,
    IncidentUpdateInput,
    JournalInput,
    TicketIdentifier,
)

# Fixed time for deterministic behavior (2025-11-25T10:00:00Z)
FIXED_CURRENT_TIME = datetime(2025, 11, 25, 10, 0, 0, tzinfo=timezone.utc)


class UpdateTicketInput(BaseModel):
    """Input model for UpdateTicket tool."""

    model_config = ConfigDict(extra="forbid")

    type: str = Field(
        ...,
        description="Ticket type: 'incident' or 'case'.",
        examples=["incident", "case"]
    )
    id: TicketIdentifier = Field(
        ...,
        description="Ticket identifier. Provide either number or sys_id.",
        examples=[{"number": "INC0001001"}, {"sys_id": "46f09e8a2ff72110dcbcf13c2799b694"}]
    )
    fields: Optional[Union[IncidentUpdateInput, CaseUpdateInput]] = Field(
        None,
        description="Fields to update. Structure depends on ticket type.",
        examples=[{
            "state": 6,
            "close_notes": "VPN credentials reset, connection working",
            "close_code": "Solved (Permanently)",
            "assignment_group": "287ebd7da9fe198100f92cc8d1d2154e"
        }]
    )
    journal: Optional[JournalInput] = Field(
        None,
        description="Journal entries for comments or work notes.",
        examples=[{
            "comment": "Please try connecting again",
            "work_note": "Reset credentials in AD"
        }]
    )


class UpdateTicketOutput(BaseModel):
    """Output model for UpdateTicket tool."""

    model_config = ConfigDict(extra="forbid")

    ticket: Union[Incident, Case] = Field(
        description="Complete updated ticket record.",
        examples=[{
            "sys_id": "46f09e8a2ff72110dcbcf13c2799b694",
            "number": "INC0001001",
            "state": 6,
            "close_notes": "VPN credentials reset, connection working",
            "resolved_at": "2025-11-25T14:20:00Z"
        }]
    )


class UpdateTicket(Tool):
    """Tool for updating incident or case tickets."""

    @property
    def name(self) -> str:
        return "update_ticket"

    @property
    def description(self) -> str:
        return "Update an existing incident or case record."

    @property
    def request_model(self) -> Type[BaseModel]:
        return UpdateTicketInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return UpdateTicketOutput

    def _calculate_priority(self, impact: int, urgency: int) -> int:
        """Calculate priority based on impact and urgency."""
        priority_matrix = {
            (1, 1): 1, (1, 2): 2, (1, 3): 3,
            (2, 1): 2, (2, 2): 3, (2, 3): 4,
            (3, 1): 3, (3, 2): 4, (3, 3): 4,
        }
        return priority_matrix.get((impact, urgency), 4)

    async def run(self, db: InMemoryDatabase, request: UpdateTicketInput) -> UpdateTicketOutput:
        """Execute the tool to update a ticket."""
        try:
            ticket_type = request.type.lower()
            
            if ticket_type not in ["incident", "case"]:
                raise Tool.ExecutionError(f"Invalid ticket type '{ticket_type}'. Must be 'incident' or 'case'.")
            
            # Find the ticket
            if not request.id.number and not request.id.sys_id:
                raise Tool.ExecutionError("Ticket identifier must contain either 'number' or 'sys_id'.")
            
            if request.id.number and request.id.sys_id:
                raise Tool.ExecutionError("Ticket identifier must contain exactly one field: 'number' or 'sys_id'.")
            
            id_key = "number" if request.id.number else "sys_id"
            id_value = request.id.number if request.id.number else request.id.sys_id
            
            # Get all tickets of the specified type
            if ticket_type == "incident":
                all_tickets = db.get_all(Incident)
            else:
                all_tickets = db.get_all(Case)
            
            # Find the specific ticket
            ticket = None
            for t in all_tickets:
                if id_key == "number" and t.number == id_value:
                    ticket = t
                    break
                elif id_key == "sys_id" and t.sys_id == id_value:
                    ticket = t
                    break
            
            if not ticket:
                raise Tool.ExecutionError(f"Ticket with {id_key}='{id_value}' not found.")
            
            # Update fields
            if request.fields:
                ticket_dict = ticket.model_dump()
                fields_dict = request.fields.model_dump(exclude_unset=True)
                
                # Update simple fields
                for key, value in fields_dict.items():
                    if value is not None:
                        ticket_dict[key] = value
                
                # Handle state transitions
                if "state" in fields_dict:
                    new_state = fields_dict["state"]
                    # Resolved or Closed states
                    if new_state in [6, 7]:
                        if "close_notes" not in fields_dict and not ticket_dict.get("close_notes"):
                            raise Tool.ExecutionError("Field 'close_notes' is required when resolving or closing a ticket.")
                        
                        if new_state == 6 and not ticket_dict.get("resolved_at"):
                            ticket_dict["resolved_at"] = FIXED_CURRENT_TIME.isoformat().replace("+00:00", "Z")
                        elif new_state == 7 and not ticket_dict.get("closed_at"):
                            ticket_dict["closed_at"] = FIXED_CURRENT_TIME.isoformat().replace("+00:00", "Z")
                
                # Auto-calculate priority for incidents if impact or urgency changed
                if ticket_type == "incident":
                    if "impact" in fields_dict or "urgency" in fields_dict:
                        impact = ticket_dict.get("impact", 3)
                        urgency = ticket_dict.get("urgency", 3)
                        ticket_dict["priority"] = self._calculate_priority(impact, urgency)
                
                # Recreate the ticket object
                if ticket_type == "incident":
                    ticket = Incident(**ticket_dict)
                else:
                    ticket = Case(**ticket_dict)
            
            # Handle journal entries
            if request.journal:
                current_time = FIXED_CURRENT_TIME.isoformat().replace("+00:00", "Z")
                author_sys_id = "agent_sys_id"  # Default agent ID
                
                ticket_dict = ticket.model_dump()
                
                if request.journal.comment:
                    if not ticket_dict.get("comments"):
                        ticket_dict["comments"] = []
                    ticket_dict["comments"].append({
                        "author_sys_id": author_sys_id,
                        "created_at": current_time,
                        "text": request.journal.comment
                    })
                
                if request.journal.work_note:
                    if not ticket_dict.get("work_notes"):
                        ticket_dict["work_notes"] = []
                    ticket_dict["work_notes"].append({
                        "author_sys_id": author_sys_id,
                        "created_at": current_time,
                        "text": request.journal.work_note
                    })
                
                # Recreate the ticket object with journal entries
                if ticket_type == "incident":
                    ticket = Incident(**ticket_dict)
                else:
                    ticket = Case(**ticket_dict)
            
            # Update in database
            db.update(ticket)
            
            return UpdateTicketOutput(ticket=ticket)
        
        except Tool.ExecutionError:
            raise
        except Exception as e:
            raise Tool.ExecutionError(f"Failed to update ticket: {str(e)}")
