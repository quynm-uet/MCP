"""Tool for creating incident or case tickets."""

from datetime import datetime, timezone
from typing import Type, Union

from mcp_core import InMemoryDatabase, Tool
from pydantic import BaseModel, ConfigDict, Field

from ..models import (
    Case,
    CaseCreateInput,
    CaseStateEnum,
    Incident,
    IncidentCreateInput,
    IncidentStateEnum,
)


# Fixed time for deterministic behavior (2025-11-25T10:00:00Z)
FIXED_CURRENT_TIME = datetime(2025, 11, 25, 10, 0, 0, tzinfo=timezone.utc)

# Prefix for generating deterministic sys_id values (26 chars)
PREFIX_FOR_NEW_IDS = 'b9f98bb0eb32010045e1a51152'


def generate_sys_id(db: InMemoryDatabase, model_class) -> str:
    """Generate deterministic sys_id for testing repeatability."""
    existing = {obj.sys_id for obj in db.get_all(model_class)}
    count = 0
    while True:
        # Generate 32-char hex: prefix (26) + counter (6 hex digits)
        new_id = f"{PREFIX_FOR_NEW_IDS}{count:06x}"
        if new_id not in existing:
            return new_id
        count += 1


class CreateTicketInput(BaseModel):
    """Input model for CreateTicket tool."""

    model_config = ConfigDict(extra="forbid")

    type: str = Field(
        ...,
        description="Ticket type: 'incident' or 'case'.",
        examples=["incident", "case"]
    )
    fields: Union[IncidentCreateInput, CaseCreateInput] = Field(
        ...,
        description="Field values for the new ticket. Structure depends on ticket type.",
        examples=[{
            "caller_id": "a8f98bb0eb32010045e1a5115206fecb",
            "short_description": "VPN connection failure",
            "description": "Cannot connect to VPN from home office",
            "impact": 2,
            "urgency": 2,
            "category": "network",
            "assignment_group": "287ebd7da9fe198100f92cc8d1d2154e"
        }]
    )


class CreateTicketOutput(BaseModel):
    """Output model for CreateTicket tool."""

    model_config = ConfigDict(extra="forbid")

    ticket: Union[Incident, Case] = Field(
        description="Complete ticket record after creation, including auto-generated fields.",
        examples=[{
            "sys_id": "46f09e8a2ff72110dcbcf13c2799b694",
            "number": "INC0001001",
            "short_description": "VPN connection failure",
            "description": "Cannot connect to VPN from home office",
            "caller_id": "a8f98bb0eb32010045e1a5115206fecb",
            "opened_by": "agent_sys_id",
            "opened_at": "2025-11-25T10:00:00Z",
            "state": 1,
            "impact": 2,
            "urgency": 2,
            "priority": 3,
            "category": "network",
            "assignment_group": "287ebd7da9fe198100f92cc8d1d2154e"
        }]
    )


class CreateTicket(Tool):
    """Tool for creating incident or case tickets."""

    @property
    def name(self) -> str:
        return "create_ticket"

    @property
    def description(self) -> str:
        return "Create a new incident (internal IT) or case (external CSM) record."

    @property
    def request_model(self) -> Type[BaseModel]:
        return CreateTicketInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return CreateTicketOutput

    def _calculate_priority(self, impact: int, urgency: int) -> int:
        """Calculate priority based on impact and urgency using ServiceNow's priority matrix."""
        # Priority matrix: Impact (rows) x Urgency (columns)
        # 1=High, 2=Medium, 3=Low for both impact and urgency
        # Results: 1=Critical, 2=High, 3=Moderate, 4=Low
        priority_matrix = {
            (1, 1): 1,  # High impact, High urgency = Critical
            (1, 2): 2,  # High impact, Medium urgency = High
            (1, 3): 3,  # High impact, Low urgency = Moderate
            (2, 1): 2,  # Medium impact, High urgency = High
            (2, 2): 3,  # Medium impact, Medium urgency = Moderate
            (2, 3): 4,  # Medium impact, Low urgency = Low
            (3, 1): 3,  # Low impact, High urgency = Moderate
            (3, 2): 4,  # Low impact, Medium urgency = Low
            (3, 3): 4,  # Low impact, Low urgency = Low
        }
        return priority_matrix.get((impact, urgency), 4)

    def _get_next_number(self, db: InMemoryDatabase, ticket_type: str) -> str:
        """Generate next ticket number."""
        prefix = "INC" if ticket_type == "incident" else "CS"
        
        # Get all tickets of this type
        if ticket_type == "incident":
            existing_tickets = db.get_all(Incident)
        else:
            existing_tickets = db.get_all(Case)
        
        # Find highest number
        max_num = 0
        for ticket in existing_tickets:
            try:
                num_str = ticket.number.replace(prefix, "")
                num = int(num_str)
                if num > max_num:
                    max_num = num
            except (ValueError, AttributeError):
                continue
        
        # Return next number with zero padding
        return f"{prefix}{(max_num + 1):07d}"

    async def run(self, db: InMemoryDatabase, request: CreateTicketInput) -> CreateTicketOutput:
        """Execute the tool to create a ticket."""
        try:
            ticket_type = request.type.lower()
            
            if ticket_type not in ["incident", "case"]:
                raise Tool.ExecutionError(f"Invalid ticket type '{ticket_type}'. Must be 'incident' or 'case'.")
            
            # Generate auto fields
            number = self._get_next_number(db, ticket_type)
            if ticket_type == "incident":
                sys_id = generate_sys_id(db, Incident)
            else:
                sys_id = generate_sys_id(db, Case)
            opened_at = FIXED_CURRENT_TIME.isoformat().replace("+00:00", "Z")
            opened_by = "agent_sys_id"  # Default agent ID
            
            # Build ticket data
            if ticket_type == "incident":
                if not isinstance(request.fields, IncidentCreateInput):
                    raise Tool.ExecutionError("Fields must be IncidentCreateInput for incident type")
                
                # Set defaults for incident
                impact = request.fields.impact if request.fields.impact is not None else 3
                urgency = request.fields.urgency if request.fields.urgency is not None else 3
                priority = self._calculate_priority(impact, urgency)
                state = IncidentStateEnum.NEW.value
                
                # Get fields dict and add system fields
                fields_dict = request.fields.model_dump(exclude_unset=True)
                ticket_data = {
                    "sys_id": sys_id,
                    "number": number,
                    "opened_by": opened_by,
                    "opened_at": opened_at,
                    "state": state,
                    "impact": impact,
                    "urgency": urgency,
                    "priority": priority,
                    **fields_dict,
                }
                
                # Create incident
                incident = Incident(**ticket_data)
                db.create(incident)
                
                return CreateTicketOutput(ticket=incident)
            
            else:  # case
                if not isinstance(request.fields, CaseCreateInput):
                    raise Tool.ExecutionError("Fields must be CaseCreateInput for case type")
                
                # Set defaults for case
                priority = request.fields.priority if request.fields.priority is not None else 3
                state = CaseStateEnum.NEW.value
                
                # Get fields dict and add system fields
                fields_dict = request.fields.model_dump(exclude_unset=True)
                ticket_data = {
                    "sys_id": sys_id,
                    "number": number,
                    "opened_by": opened_by,
                    "opened_at": opened_at,
                    "state": state,
                    "priority": priority,
                    **fields_dict,
                }
                
                # Create case
                case = Case(**ticket_data)
                db.create(case)
                
                return CreateTicketOutput(ticket=case)
        
        except Tool.ExecutionError:
            raise
        except Exception as e:
            raise Tool.ExecutionError(f"Failed to create ticket: {str(e)}")
