from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, Tuple, Type

from pydantic import BaseModel, ValidationError

from .utils.schema_utils import get_schema_without_refs

from .db.database import InMemoryDatabase


class Tool(ABC):
    class ExecutionError(Exception):
        def __init__(self, message: str, details: list[str] | None = None):
            if details:
                message += f": {'; '.join(details)}"
            super().__init__(message)

        def from_error(message: str, error: Exception) -> "Tool.ExecutionError":
            return Tool.ExecutionError(message, [str(error)])

    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        pass

    @property
    def input_schema(self) -> Dict[str, Any]:
        """JSON schema for input validation"""
        return get_schema_without_refs(self.request_model)

    @property
    def output_schema(self) -> Dict[str, Any]:
        """JSON schema for output format"""
        return get_schema_without_refs(self.output_model)

    @property
    @abstractmethod
    def request_model(self) -> Type[BaseModel]:
        pass

    @property
    @abstractmethod
    def output_model(self) -> Type[BaseModel]:
        pass

    @abstractmethod
    async def run(self, db: InMemoryDatabase, request: BaseModel) -> BaseModel:
        """Execute the tool and return a Pydantic BaseModel result."""
        pass

    def _validate_input(
        self, arguments: Dict[str, Any]
    ) -> Tuple[Optional[BaseModel], Optional[ExecutionError]]:
        try:
            validated_request = self.request_model(**arguments)
            return validated_request, None
        except ValidationError as e:
            error_details = []
            for error in e.errors():
                field = (
                    ".".join(str(loc) for loc in error["loc"]) if error["loc"] else "unknown"
                )
                message = error["msg"]
                error_details.append(f"{field}: {message}")
            return None, self.ExecutionError("Input validation failed", error_details)

    async def run_with_validation(
        self, db: InMemoryDatabase, arguments: Dict[str, Any] | BaseModel
    ) -> Dict[str, Any]:
        if isinstance(arguments, self.request_model):
            validated_request = arguments
        elif isinstance(arguments, BaseModel):
            raise ValueError(f"Arguments must be a dictionary or a '{self.request_model.__name__}' object")
        else:
            validated_request, input_error = self._validate_input(arguments)
            if input_error is not None:
                raise input_error
        result_model = await self.run(db, validated_request)
        # Return JSON-serializable dict (mode='json' handles datetime serialization)
        try:
            return result_model.model_dump(mode='json', exclude_none=True)  # type: ignore[return-value]
        except AttributeError:
            return result_model.dict(exclude_none=True)  # type: ignore[return-value]


