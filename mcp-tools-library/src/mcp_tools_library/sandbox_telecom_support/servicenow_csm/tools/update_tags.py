from typing import List, Optional, Type

from pydantic import BaseModel, Field
from mcp_core import Tool, InMemoryDatabase

from ..models import CustomerServiceCase, LabelEntry


class UpdateTagsInput(BaseModel):
    number: Optional[str] = Field(
        None,
        description="Case number used to identify the case (e.g., CS0000001).",
        examples=["CS0000001"],
    )
    sys_id: Optional[str] = Field(
        None,
        description="Case sys_id used to identify the case.",
        examples=["a1b2c3d4e5f67890abcdef1234567890"],
    )
    add: Optional[str] = Field(
        None,
        description="Comma-separated list of tags to add to the case.",
        examples=["vip, urgent, escalated"],
    )
    remove: Optional[str] = Field(
        None,
        description="Comma-separated list of tags to remove from the case.",
        examples=["obsolete, internal"],
    )


class UpdateTagsOutput(BaseModel):
    tags: List[str] = Field(
        ...,
        description="Final list of all tag names associated with the case after updates.",
    )


class UpdateTagsTool(Tool):
    @property
    def name(self) -> str:
        return "update_tags"

    @property
    def description(self) -> str:
        return "Add or remove tags from a ServiceNow customer service case."

    @property
    def request_model(self) -> Type[BaseModel]:
        return UpdateTagsInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return UpdateTagsOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: UpdateTagsInput,
    ) -> UpdateTagsOutput:

        case: Optional[CustomerServiceCase] = None

        if request.sys_id:
            case = db.get_by_id(CustomerServiceCase, request.sys_id)
        elif request.number:
            for c in db.get_all(CustomerServiceCase):
                if c.number == request.number:
                    case = c
                    break

        if case is None:
            raise Tool.ExecutionError("case_not_found")

        def parse(value: Optional[str]) -> List[str]:
            if not value:
                return []
            return [
                t.strip()
                for t in value.split(",")
                if t.strip()
            ]

        tags_to_add = set(parse(request.add))
        tags_to_remove = set(parse(request.remove))

        existing_entries = [
            e for e in db.get_all(LabelEntry)
            if e.case_sys_id == case.sys_id
        ]

        for entry in existing_entries:
            if entry.tag_name in tags_to_remove:
                db.delete(entry)

        final_existing_tags = {
            e.tag_name
            for e in db.get_all(LabelEntry)
            if e.case_sys_id == case.sys_id
        }

        for tag in tags_to_add:
            if tag not in final_existing_tags:
                db.create(
                    LabelEntry(
                        sys_id=f"lbl-{case.sys_id}-{tag}",
                        case_sys_id=case.sys_id,
                        tag_name=tag,
                    )
                )

        final_tags = sorted(
            e.tag_name
            for e in db.get_all(LabelEntry)
            if e.case_sys_id == case.sys_id
        )

        return UpdateTagsOutput(tags=final_tags)
