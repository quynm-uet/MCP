"""Tool for searching knowledge base articles."""

from typing import List, Optional, Type

from mcp_core import InMemoryDatabase, Tool
from pydantic import BaseModel, ConfigDict, Field

from ..models import KbKnowledge, KbSearchResult, WorkflowStateEnum


class SearchKbInput(BaseModel):
    """Input model for SearchKb tool."""

    model_config = ConfigDict(extra="forbid")

    query: str = Field(
        ...,
        description="Free-text search query.",
        examples=["VPN connection issues wifi"]
    )
    knowledge_base: Optional[str] = Field(
        None,
        description="Optional: filter by specific knowledge base sys_id.",
        examples=["kb_base_001"]
    )
    category: Optional[str] = Field(
        None,
        description="Optional: filter by kb_category.",
        examples=["network/vpn"]
    )
    limit: Optional[int] = Field(
        5,
        description="Maximum number of articles to return. Default: 5.",
        examples=[5]
    )


class SearchKbOutput(BaseModel):
    """Output model for SearchKb tool."""

    model_config = ConfigDict(extra="forbid")

    articles: List[KbSearchResult] = Field(
        description="Array of matching published articles, sorted by relevance.",
        examples=[[{
            "sys_id": "kb_001",
            "number": "KB0012345",
            "short_description": "Troubleshooting VPN connection issues",
            "snippet": "If your VPN fails to connect, first verify your Wi-Fi...",
            "knowledge_base": "kb_base_001",
            "kb_category": "network/vpn"
        }]]
    )


class SearchKb(Tool):
    """Tool for searching knowledge base articles."""

    @property
    def name(self) -> str:
        return "search_kb"

    @property
    def description(self) -> str:
        return "Search published knowledge base articles."

    @property
    def request_model(self) -> Type[BaseModel]:
        return SearchKbInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return SearchKbOutput

    def _calculate_relevance_score(self, article: KbKnowledge, query: str) -> float:
        """Calculate relevance score for an article based on the query."""
        query_lower = query.lower()
        query_terms = query_lower.split()
        
        score = 0.0
        
        # Check title/short_description (higher weight)
        title_lower = article.short_description.lower()
        for term in query_terms:
            if term in title_lower:
                score += 3.0
        
        # Check full text (lower weight)
        text_lower = article.text.lower() if article.text else ""
        for term in query_terms:
            if term in text_lower:
                score += 1.0
        
        # Check category match (medium weight)
        if article.kb_category:
            category_lower = article.kb_category.lower()
            for term in query_terms:
                if term in category_lower:
                    score += 2.0
        
        return score

    def _generate_snippet(self, article: KbKnowledge, query: str, max_length: int = 150) -> str:
        """Generate a snippet from the article text based on the query."""
        if not article.text:
            return article.short_description[:max_length]
        
        query_lower = query.lower()
        query_terms = query_lower.split()
        text = article.text
        text_lower = text.lower()
        
        # Find the first occurrence of any query term
        best_pos = -1
        for term in query_terms:
            pos = text_lower.find(term)
            if pos != -1 and (best_pos == -1 or pos < best_pos):
                best_pos = pos
        
        # If no match found, return beginning of text
        if best_pos == -1:
            snippet = text[:max_length]
            if len(text) > max_length:
                snippet += "..."
            return snippet
        
        # Extract snippet around the match
        start = max(0, best_pos - 50)
        end = min(len(text), best_pos + max_length - 50)
        
        snippet = text[start:end]
        
        # Clean up snippet
        if start > 0:
            snippet = "..." + snippet
        if end < len(text):
            snippet += "..."
        
        return snippet

    async def run(self, db: InMemoryDatabase, request: SearchKbInput) -> SearchKbOutput:
        """Execute the tool to search knowledge base articles."""
        try:
            # Get all knowledge base articles
            all_articles = db.get_all(KbKnowledge)
            
            # Filter by workflow_state (only published)
            published_articles = [
                article for article in all_articles
                if article.workflow_state == WorkflowStateEnum.PUBLISHED.value
            ]
            
            # Apply optional filters
            if request.knowledge_base:
                published_articles = [
                    article for article in published_articles
                    if article.knowledge_base == request.knowledge_base
                ]
            
            if request.category:
                published_articles = [
                    article for article in published_articles
                    if article.kb_category == request.category
                ]
            
            # Calculate relevance scores
            scored_articles = []
            for article in published_articles:
                score = self._calculate_relevance_score(article, request.query)
                if score > 0:
                    scored_articles.append((article, score))
            
            # Sort by score (descending)
            scored_articles.sort(key=lambda x: x[1], reverse=True)
            
            # Apply limit
            limit = request.limit if request.limit else 5
            scored_articles = scored_articles[:limit]
            
            # Build result with snippets
            articles_result = []
            for article, score in scored_articles:
                kb_result = KbSearchResult(
                    sys_id=article.sys_id,
                    number=article.number,
                    short_description=article.short_description,
                    snippet=self._generate_snippet(article, request.query),
                    knowledge_base=article.knowledge_base,
                    kb_category=article.kb_category
                )
                articles_result.append(kb_result)
            
            return SearchKbOutput(articles=articles_result)
        
        except Tool.ExecutionError:
            raise
        except Exception as e:
            raise Tool.ExecutionError(f"Failed to search knowledge base: {str(e)}")
