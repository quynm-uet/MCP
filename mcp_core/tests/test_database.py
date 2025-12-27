"""Tests for InMemoryDatabase state management methods."""

from datetime import datetime

import pytest
from pydantic import BaseModel, Field
from typing_extensions import Annotated

from mcp_core.db.database import InMemoryDatabase
from mcp_core.db.unstable_field import UnstableField
from mcp_core.utils.validation import calculate_database_hash, get_stable_database_state


class SimpleProduct(BaseModel):
    """Simple test model for database testing."""

    id: str = Field(..., description="Product ID")
    name: str = Field(..., description="Product name")
    price: float = Field(..., description="Product price")
    
    def get_id(self) -> str:
        """Return the ID of this product."""
        return self.id

    def get_id(self) -> str:
        return self.id


class TestInMemoryDatabaseState:
    """Test suite for InMemoryDatabase state management methods."""

    @pytest.fixture
    def sample_state_dict(self):
        """Sample state dictionary for testing."""
        return {
            "products": [
                {"id": "PRD-001", "name": "Test Product 1", "price": 10.99},
                {"id": "PRD-002", "name": "Test Product 2", "price": 25.50},
            ]
        }

    @pytest.fixture
    def empty_state_dict(self):
        """Empty state dictionary for testing."""
        return {"products": []}

    @pytest.fixture
    def temp_db_with_data(self, tmp_path, monkeypatch):
        """Create a temporary database with test data."""
        db_dir = tmp_path / "db"
        db_dir.mkdir()

        products_json = db_dir / "products.json"
        products_json.write_text('[{"id": "PRD-001", "name": "Test Product", "price": 15.99}]')

        def mock_import_module(module_name):
            if module_name == "src.db.products":

                class MockModule:
                    Product = SimpleProduct

                return MockModule()
            raise ModuleNotFoundError(f"No module named '{module_name}'")

        monkeypatch.setattr("importlib.import_module", mock_import_module)

        return InMemoryDatabase(str(db_dir))

    def test_from_state_dict_with_valid_data(self, sample_state_dict, monkeypatch):
        """Test from_state_dict with valid state dictionary."""

        # Mock the model discovery to use our test model
        def mock_import_module(module_name):
            if module_name == "src.db.products":
                # Create a mock module with our test model
                class MockModule:
                    Product = SimpleProduct

                return MockModule()
            raise ModuleNotFoundError(f"No module named '{module_name}'")

        monkeypatch.setattr("importlib.import_module", mock_import_module)

        db = InMemoryDatabase.from_state_dict(sample_state_dict)

        assert db is not None
        assert db.data_dir == ""

        # Check that data was loaded correctly
        products = db.get_all(SimpleProduct)
        assert len(products) == 2
        assert products[0].id == "PRD-001"
        assert products[0].name == "Test Product 1"
        assert products[0].price == 10.99

    def test_from_state_dict_with_empty_data(self, empty_state_dict, monkeypatch):
        """Test from_state_dict with empty state dictionary."""

        def mock_import_module(module_name):
            if module_name == "src.db.products":

                class MockModule:
                    Product = SimpleProduct

                return MockModule()
            raise ModuleNotFoundError(f"No module named '{module_name}'")

        monkeypatch.setattr("importlib.import_module", mock_import_module)

        db = InMemoryDatabase.from_state_dict(empty_state_dict)

        assert db is not None
        products = db.get_all(SimpleProduct)
        assert len(products) == 0

    def test_to_state_dict_with_data(self, temp_db_with_data):
        """Test to_state_dict with populated database."""
        state_dict = temp_db_with_data.to_state_dict()

        assert isinstance(state_dict, dict)
        assert "products" in state_dict
        assert len(state_dict["products"]) == 1
        assert state_dict["products"][0]["id"] == "PRD-001"
        assert state_dict["products"][0]["name"] == "Test Product"
        assert state_dict["products"][0]["price"] == 15.99

    def test_to_state_dict_empty_database(self, tmp_path, monkeypatch):
        """Test to_state_dict with empty database."""
        db_dir = tmp_path / "db"
        db_dir.mkdir()

        # Create empty products.json
        products_json = db_dir / "products.json"
        products_json.write_text("[]")

        # Mock the model discovery to use our test model
        def mock_import_module(module_name):
            if module_name == "src.db.products":

                class MockModule:
                    Product = SimpleProduct

                return MockModule()
            raise ModuleNotFoundError(f"No module named '{module_name}'")

        monkeypatch.setattr("importlib.import_module", mock_import_module)

        db = InMemoryDatabase(str(db_dir))
        state_dict = db.to_state_dict()

        assert isinstance(state_dict, dict)
        assert "products" in state_dict
        assert len(state_dict["products"]) == 0

    def test_copy_basic_functionality(self, temp_db_with_data):
        """Test copy method creates independent copy."""
        original_db = temp_db_with_data
        copied_db = original_db.copy()

        # Verify it's a different instance
        assert copied_db is not original_db

        # Verify data integrity
        original_products = original_db.to_state_dict()["products"]
        copied_products = copied_db.to_state_dict()["products"]

        assert original_products == copied_products
        assert len(copied_products) == 1
        assert copied_products[0]["id"] == "PRD-001"

    def test_copy_independence(self, temp_db_with_data):
        """Test that copied database is independent of original."""
        original_db = temp_db_with_data
        copied_db = original_db.copy()

        # Use our SimpleProduct model class
        product_model_cls = SimpleProduct

        # Modify the copy
        new_products = product_model_cls(id="PRD-999", name="New Product", price=99.99)
        copied_db.create(new_products)

        # Verify original is unchanged
        original_products = original_db.get_all(product_model_cls)
        copied_products = copied_db.get_all(product_model_cls)

        assert len(original_products) == 1
        assert original_products[0].id == "PRD-001"

        assert len(copied_products) == 2
        copied_ids = {p.id for p in copied_products}
        assert "PRD-001" in copied_ids
        assert "PRD-999" in copied_ids

    def test_round_trip_consistency(self, temp_db_with_data, monkeypatch):
        """Test that to_state_dict -> from_state_dict preserves data."""

        def mock_import_module(module_name):
            if module_name == "src.db.products":

                class MockModule:
                    Product = SimpleProduct

                return MockModule()
            raise ModuleNotFoundError(f"No module named '{module_name}'")

        monkeypatch.setattr("importlib.import_module", mock_import_module)

        # Original database
        original_db = temp_db_with_data
        original_state = original_db.to_state_dict()

        # Create new database from state
        restored_db = InMemoryDatabase.from_state_dict(original_state)
        restored_state = restored_db.to_state_dict()

        # Verify consistency
        assert original_state == restored_state
        assert original_state["products"] == restored_state["products"]
        assert len(restored_state["products"]) == 1
        assert restored_state["products"][0]["id"] == "PRD-001"


class TestDatabaseHash:
    """Test suite for database hashing and unstable fields."""

    class ProductWithTimestamp(BaseModel):
        """Test model with a timestamp that would be unstable between runs."""

        id: str
        name: str
        price: float
        # Mark created_at as unstable field
        created_at: Annotated[datetime, UnstableField()]

    @pytest.fixture
    def sample_db(self, tmp_path):
        """Sample database with test data including unstable fields."""
        # Create a temporary directory for the database
        db_dir = tmp_path / "testdb"
        db_dir.mkdir()

        db = InMemoryDatabase(str(db_dir))

        # Create products with timestamps
        timestamp1 = datetime(2025, 1, 1, 12, 0, 0)
        timestamp2 = datetime(2025, 1, 2, 12, 0, 0)

        products = [
            self.ProductWithTimestamp(id="P1", name="Product 1", price=10.99, created_at=timestamp1),
            self.ProductWithTimestamp(id="P2", name="Product 2", price=20.99, created_at=timestamp2),
        ]

        # Register and add products
        db._model_cls_to_stem[self.ProductWithTimestamp] = "products_with_timestamps"
        db._store[self.ProductWithTimestamp] = products

        return db

    def test_unstable_fields_detection(self):
        """Test that unstable fields are correctly detected."""
        fields = UnstableField.extract_names(self.ProductWithTimestamp)
        assert "created_at" in fields
        assert len(fields) == 1
        assert "id" not in fields
        assert "name" not in fields
        assert "price" not in fields

    def test_hash_with_unstable_fields(self, sample_db):
        """Test that hash calculation can include unstable fields when explicitly requested."""
        # Calculate hash with unstable fields included
        hash1 = calculate_database_hash(sample_db, exclude_unstable_fields=False)

        # Instead of copy+modify which doesn't work well with our test model,
        # create a new database with modified data
        tmp_path = sample_db.data_dir
        db_copy = InMemoryDatabase(tmp_path)

        # Register our test model in the new database
        db_copy._model_cls_to_stem[self.ProductWithTimestamp] = "products_with_timestamps"

        # Create products with a different timestamp
        timestamp1 = datetime(2030, 1, 1, 12, 0, 0)  # Different timestamp
        timestamp2 = datetime(2025, 1, 2, 12, 0, 0)  # Same as original

        modified_products = [
            self.ProductWithTimestamp(id="P1", name="Product 1", price=10.99, created_at=timestamp1),
            self.ProductWithTimestamp(id="P2", name="Product 2", price=20.99, created_at=timestamp2),
        ]

        # Store the modified products
        db_copy._store[self.ProductWithTimestamp] = modified_products

        # Hash should be different
        hash2 = calculate_database_hash(db_copy, exclude_unstable_fields=False)
        assert hash1 != hash2, "Hashes should be different when unstable fields are included"

    def test_hash_excluding_unstable_fields(self, sample_db):
        """Test that hash calculation can exclude unstable fields."""
        # Calculate hash with unstable fields excluded
        hash1 = calculate_database_hash(sample_db, exclude_unstable_fields=True)

        # Instead of copy+modify which doesn't work well with our test model,
        # create a new database with modified data
        tmp_path = sample_db.data_dir
        db_copy = InMemoryDatabase(tmp_path)

        # Register our test model in the new database
        db_copy._model_cls_to_stem[self.ProductWithTimestamp] = "products_with_timestamps"

        # Create products with a different timestamp
        timestamp1 = datetime(2030, 1, 1, 12, 0, 0)  # Different timestamp
        timestamp2 = datetime(2025, 1, 2, 12, 0, 0)  # Same as original

        modified_products = [
            self.ProductWithTimestamp(id="P1", name="Product 1", price=10.99, created_at=timestamp1),
            self.ProductWithTimestamp(id="P2", name="Product 2", price=20.99, created_at=timestamp2),
        ]

        # Store the modified products
        db_copy._store[self.ProductWithTimestamp] = modified_products

        # Hash should be the same when excluding unstable fields
        hash2 = calculate_database_hash(db_copy, exclude_unstable_fields=True)
        assert hash1 == hash2, "Hashes should be the same when unstable fields are excluded"

    def test_get_stable_database_state(self, sample_db):
        """Test that get_stable_database_state correctly filters unstable fields."""
        # Get state with unstable fields included
        state_with_unstable = get_stable_database_state(sample_db, exclude_unstable_fields=False)

        # Get state with unstable fields excluded
        state_without_unstable = get_stable_database_state(sample_db, exclude_unstable_fields=True)

        # Check that both states have the same structure
        assert "products_with_timestamps" in state_with_unstable
        assert "products_with_timestamps" in state_without_unstable

        # Check that unstable fields are in the first state
        assert "created_at" in state_with_unstable["products_with_timestamps"][0]

        # Check that unstable fields are not in the second state
        assert "created_at" not in state_without_unstable["products_with_timestamps"][0]

        # Check that other fields are preserved in both states
        assert state_with_unstable["products_with_timestamps"][0]["id"] == "P1"
        assert state_without_unstable["products_with_timestamps"][0]["id"] == "P1"
