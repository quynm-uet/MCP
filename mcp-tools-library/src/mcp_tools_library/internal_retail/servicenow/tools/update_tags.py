"""Tool for managing tags on tickets."""

from typing import Dict, List, Optional, Type

from mcp_core import InMemoryDatabase, Tool
from pydantic import BaseModel, ConfigDict, Field

from ..models import Case, Incident, Label, LabelEntry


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


class UpdateTagsInput(BaseModel):
    """Input model for UpdateTags tool."""

    model_config = ConfigDict(extra="forbid")

    type: str = Field(
        ...,
        description="Ticket type: 'incident' or 'case'.",
        examples=["incident", "case"]
    )
    id: Dict[str, str] = Field(
        ...,
        description="Ticket identifier. Provide either {'number': 'INC0001001'} or {'sys_id': '...'}.",
        examples=[{"number": "INC0001001"}, {"sys_id": "46f09e8a2ff72110dcbcf13c2799b694"}]
    )
    add: Optional[List[str]] = Field(
        None,
        description="Array of tag names to add to the ticket.",
        examples=[["vip", "urgent"]]
    )
    remove: Optional[List[str]] = Field(
        None,
        description="Array of tag names to remove from the ticket.",
        examples=[["obsolete"]]
    )


class UpdateTagsOutput(BaseModel):
    """Output model for UpdateTags tool."""

    model_config = ConfigDict(extra="forbid")

    tags: List[str] = Field(
        description="Final list of all tag names currently attached to the ticket.",
        examples=[["vip", "urgent", "network"]]
    )


class UpdateTags(Tool):
    """Tool for managing tags on tickets."""

    @property
    def name(self) -> str:
        return "update_tags"

    @property
    def description(self) -> str:
        return "Attach or detach tags to/from tickets."

    @property
    def request_model(self) -> Type[BaseModel]:
        return UpdateTagsInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return UpdateTagsOutput

    def _get_or_create_label(self, db: InMemoryDatabase, tag_name: str) -> Label:
        """Get existing label or create new one."""
        all_labels = db.get_all(Label)
        
        # Find existing label
        for label in all_labels:
            if label.name == tag_name:
                return label
        
        # Create new label
        new_label = Label(
            sys_id=generate_sys_id(db, Label),
            name=tag_name,
            viewable_by="everyone"
        )
        db.create(new_label)
        return new_label

    def _get_table_name(self, ticket_type: str) -> str:
        """Get the table name for the ticket type."""
        if ticket_type == "incident":
            return "incident"
        elif ticket_type == "case":
            return "sn_customerservice_case"
        else:
            raise Tool.ExecutionError(f"Invalid ticket type: {ticket_type}")

    async def run(self, db: InMemoryDatabase, request: UpdateTagsInput) -> UpdateTagsOutput:
        """Execute the tool to update tags on a ticket."""
        try:
            ticket_type = request.type.lower()
            
            if ticket_type not in ["incident", "case"]:
                raise Tool.ExecutionError(f"Invalid ticket type '{ticket_type}'. Must be 'incident' or 'case'.")
            
            # Find the ticket
            ticket_id = request.id
            if not ticket_id:
                raise Tool.ExecutionError("Ticket identifier 'id' is required.")
            
            if len(ticket_id) != 1:
                raise Tool.ExecutionError("Ticket identifier must contain exactly one field: 'number' or 'sys_id'.")
            
            id_key = list(ticket_id.keys())[0]
            id_value = ticket_id[id_key]
            
            if id_key not in ["number", "sys_id"]:
                raise Tool.ExecutionError(f"Invalid identifier key '{id_key}'. Must be 'number' or 'sys_id'.")
            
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
            
            ticket_sys_id = ticket.sys_id
            table_name = self._get_table_name(ticket_type)
            
            # Get all label entries for this ticket
            all_label_entries = db.get_all(LabelEntry)
            current_entries = [
                entry for entry in all_label_entries
                if entry.table == table_name and entry.table_key == ticket_sys_id
            ]
            
            # Get all labels
            all_labels = db.get_all(Label)
            label_map = {label.sys_id: label.name for label in all_labels}
            
            # Build current tags set
            current_tag_ids = {entry.label for entry in current_entries}
            current_tags = {label_map.get(label_id, "") for label_id in current_tag_ids if label_id in label_map}
            current_tags.discard("")  # Remove empty strings if any
            
            # Process removals
            if request.remove:
                for tag_name in request.remove:
                    # Find the label
                    label = None
                    for l in all_labels:
                        if l.name == tag_name:
                            label = l
                            break
                    
                    if label:
                        # Find and delete the label entry
                        for entry in current_entries:
                            if entry.label == label.sys_id:
                                db.delete(entry)
                                current_tags.discard(tag_name)
                                break
            
            # Process additions
            if request.add:
                for tag_name in request.add:
                    if tag_name not in current_tags:
                        # Get or create label
                        label = self._get_or_create_label(db, tag_name)
                        
                        # Create label entry
                        new_entry = LabelEntry(
                            sys_id=generate_sys_id(db, LabelEntry),
                            label=label.sys_id,
                            table=table_name,
                            table_key=ticket_sys_id
                        )
                        db.create(new_entry)
                        current_tags.add(tag_name)
            
            # Return final tags list
            return UpdateTagsOutput(tags=sorted(list(current_tags)))
        
        except Tool.ExecutionError:
            raise
        except Exception as e:
            raise Tool.ExecutionError(f"Failed to update tags: {str(e)}")
