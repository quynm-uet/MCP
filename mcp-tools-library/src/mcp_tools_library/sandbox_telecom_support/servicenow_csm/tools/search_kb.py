from typing import List, Optional, Type

from pydantic import BaseModel, Field
from mcp_core import Tool, InMemoryDatabase

from ..models import KnowledgeBaseArticle, KBWorkflowState


class SearchKBInput(BaseModel):
    query: str = Field(
        ...,
        description="Search query string used to find relevant knowledge base articles.",
        examples=["vpn connection issue"],
    )
    limit: Optional[int] = Field(
        5,
        description="Maximum number of articles to return.",
        examples=[5],
    )


class SearchKBOutput(BaseModel):
    articles: List[dict] = Field(
        ...,
        description="List of matching published knowledge base articles sorted by relevance score.",
    )


class SearchKBTool(Tool):
    @property
    def name(self) -> str:
        return "search_kb"

    @property
    def description(self) -> str:
        return "Search published ServiceNow knowledge base articles using keyword relevance scoring."

    @property
    def request_model(self) -> Type[BaseModel]:
        return SearchKBInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return SearchKBOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: SearchKBInput,
    ) -> SearchKBOutput:
        query = request.query.strip()
        if not query:
            raise Tool.ExecutionError("missing_required_field")

        terms = [t for t in query.lower().split() if t]
        if not terms:
            return SearchKBOutput(articles=[])

        scored: list[tuple[int, KnowledgeBaseArticle]] = []

        for article in db.get_all(KnowledgeBaseArticle):
            if article.workflow_state != KBWorkflowState.PUBLISHED:
                continue

            title = article.short_description.lower()
            text = article.text.lower()

            score = 0
            for term in terms:
                score += title.count(term) * 3
                score += text.count(term)

            if score > 0:
                scored.append((score, article))

        scored.sort(key=lambda x: x[0], reverse=True)

        limit = request.limit or 5
        results = [a.model_dump(mode="json") for _, a in scored[:limit]]

        return SearchKBOutput(articles=results)
