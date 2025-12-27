import time
from typing import Dict, Optional, Tuple
from dataclasses import dataclass

from .database import InMemoryDatabase


@dataclass
class DatabaseWrapper:
    database: InMemoryDatabase
    deletable: bool = False


class DatabaseCache:
    """
    TTL cache for per-conversation in-memory databases.
    Supports additional_sources for namespace-based tool sets.
    """

    def __init__(
        self, 
        data_dir: Optional[str] = None, 
        ttl_seconds: int = 2 * 60 * 60,
        additional_sources: Optional[Dict[str, Tuple[str, str]]] = None,
        domain: Optional[str] = None,
        domain_version: Optional[str] = None
    ):
        self.data_dir = data_dir
        self.ttl_seconds = ttl_seconds
        self.additional_sources = additional_sources or {}
        self.domain = domain
        self.domain_version = domain_version
        self._conversation_id_to_db: Dict[str, DatabaseWrapper] = {}

    def _is_expired(self, wrapper: DatabaseWrapper) -> bool:
        return (
            time.time() - wrapper.database.created_at_epoch_seconds
        ) > self.ttl_seconds

    def get_or_create(
        self, conversation_id: str, deletable: bool = False
    ) -> InMemoryDatabase:
        key = conversation_id or "default"
        wrapper = self._conversation_id_to_db.get(key)
        if wrapper is not None and not self._is_expired(wrapper):
            return wrapper.database
        new_db = InMemoryDatabase(
            self.data_dir, 
            additional_sources=self.additional_sources,
            domain=self.domain,
            domain_version=self.domain_version
        )
        new_wrapper = DatabaseWrapper(
            database=new_db, deletable=deletable
        )
        self._conversation_id_to_db[key] = new_wrapper
        return new_db

    def clear_by_id(self, conversation_id: str) -> None:
        key = conversation_id or "default"
        wrapper = self._conversation_id_to_db.get(key)
        if wrapper is None:
            return
        if not wrapper.deletable:
            raise ValueError(
                f"Database for conversation '{key}' is not deletable"
            )
        self._conversation_id_to_db.pop(key, None)

    def get_existing(self, conversation_id: str) -> InMemoryDatabase:
        key = conversation_id or "default"
        wrapper = self._conversation_id_to_db.get(key)
        if wrapper is None:
            raise ValueError(f"Database for session '{key}' does not exist")
        if self._is_expired(wrapper):
            self._conversation_id_to_db.pop(key, None)
            raise ValueError(f"Database for session '{key}' has expired")
        return wrapper.database

    def get_fresh_initialized_database(self) -> InMemoryDatabase:
        return InMemoryDatabase(
            self.data_dir, 
            additional_sources=self.additional_sources,
            domain=self.domain,
            domain_version=self.domain_version
        )

    def replace(self, conversation_id: str, new_db: InMemoryDatabase, force: bool = False) -> None:
        """
        Replace database for a conversation.

        Args:
            conversation_id: Conversation ID
            new_db: New database instance
            force: If True, replace even if existing database is not deletable

        Raises:
            ValueError: If database exists and is not replaceable (unless force=True)
        """
        key = conversation_id or "default"
        wrapper = self._conversation_id_to_db.get(key)
        if wrapper is not None and not wrapper.deletable and not force:
            raise ValueError(
                f"Database for conversation '{key}' is not replaceable"
            )
        new_wrapper = DatabaseWrapper(database=new_db, deletable=True)
        self._conversation_id_to_db[key] = new_wrapper

    def clear_expired(self) -> None:
        now = time.time()
        expired_keys = [
            k
            for k, wrapper in self._conversation_id_to_db.items()
            if (
                now - wrapper.database.created_at_epoch_seconds
            ) > self.ttl_seconds
        ]
        for k in expired_keys:
            self._conversation_id_to_db.pop(k, None)


