from typing import List, Type

from pydantic import BaseModel


class UnstableField:
    """Marker to label a field as an unstable field that should be excluded from hash calculations."""

    def __repr__(self):
        return "UnstableField()"

    @classmethod
    def extract_names(cls, model_cls: Type[BaseModel]) -> List[str]:
        """
        Returns a list of field names that are marked as unstable in a Pydantic model.

        Args:
            model_cls: The Pydantic model class to analyze

        Returns:
            List of field names that are marked with UnstableField
        """
        if not hasattr(model_cls, "model_fields"):
            return []

        return [
            name
            for name, f in model_cls.model_fields.items()
            if any(isinstance(m, cls) for m in getattr(f, "metadata", ()))
        ]
