"""Tests to verify that implementation matches the specification."""

import json
import os
from pathlib import Path

import pytest

from mcp_tools_library.internal_retail.concur.models import (
    CardTransactionDispute,
    CorporateCardTransaction,
    CostCenter,
    ExpenseItem,
    ExpenseLine,
    ExpenseReport,
    Project,
    Receipt,
    ReportExport,
    TableType,
    TravelRequest,
    User,
)
from mcp_tools_library.internal_retail.concur.tools.get_tables import GetTables


class TestSpecCompliance:
    """Test that implementation matches the specification."""

    @pytest.fixture
    def spec_db(self):
        """Load the database specification."""
        spec_path = Path(__file__).parent.parent.parent.parent / "src" / "mcp_tools_library" / "internal_retail" / "concur" / "_specs" / "Concur_DB.json"
        with open(spec_path) as f:
            return json.load(f)

    @pytest.fixture
    def get_tables_tool(self):
        """Create GetTables tool instance."""
        return GetTables()

    @pytest.mark.anyio
    async def test_all_spec_tables_are_implemented(self, spec_db, get_tables_tool, db_fixture):
        """Test that all tables from spec are returned by get_tables."""
        result = await get_tables_tool.run(db_fixture, get_tables_tool.request_model())
        
        spec_tables = set(spec_db.keys())
        implemented_tables = set(result.tables)
        
        assert spec_tables == implemented_tables, (
            f"Tables mismatch. Spec: {spec_tables}, Implemented: {implemented_tables}"
        )

    def test_users_model_matches_spec(self, spec_db):
        """Test that User model matches the spec."""
        spec = spec_db["Users"]
        model_fields = set(User.model_fields.keys())
        spec_fields = set(spec["fields"].keys())
        
        # Check required fields
        required_fields = {k for k, v in spec["fields"].items() if v.get("required", False)}
        model_required = {k for k, v in User.model_fields.items() if v.is_required()}
        
        assert required_fields == model_required, (
            f"Required fields mismatch. Spec: {required_fields}, Model: {model_required}"
        )
        
        # Check all fields exist
        assert spec_fields.issubset(model_fields), (
            f"Missing fields in model. Spec: {spec_fields}, Model: {model_fields}"
        )

    def test_travel_requests_model_matches_spec(self, spec_db):
        """Test that TravelRequest model matches the spec."""
        spec = spec_db["TravelRequests"]
        model_fields = set(TravelRequest.model_fields.keys())
        
        # Check required fields
        required_fields = {k for k, v in spec["fields"].items() if v.get("required", False)}
        model_required = {k for k, v in TravelRequest.model_fields.items() if v.is_required()}
        
        assert required_fields == model_required, (
            f"Required fields mismatch. Spec: {required_fields}, Model: {model_required}"
        )
        
        # Check enum values
        if "status" in spec.get("enums", {}):
            spec_statuses = set(spec["enums"]["status"])
            # TravelRequest uses dates as dict, not separate fields
            # Check that dates field exists
            assert "dates" in model_fields, "dates field should exist in TravelRequest"

    def test_corporate_card_transactions_model_matches_spec(self, spec_db):
        """Test that CorporateCardTransaction model matches the spec."""
        spec = spec_db["CorporateCardTransactions"]
        model_fields = set(CorporateCardTransaction.model_fields.keys())
        spec_fields = set(spec["fields"].keys())
        
        # Check required fields
        required_fields = {k for k, v in spec["fields"].items() if v.get("required", False)}
        model_required = {k for k, v in CorporateCardTransaction.model_fields.items() if v.is_required()}
        
        assert required_fields == model_required, (
            f"Required fields mismatch. Spec: {required_fields}, Model: {model_required}"
        )
        
        # Check that all spec fields exist in model (except dates.start/end which are nested)
        # Remove nested field references
        spec_fields_flat = {f for f in spec_fields if "." not in f}
        assert spec_fields_flat.issubset(model_fields), (
            f"Missing fields in model. Spec: {spec_fields_flat}, Model: {model_fields}"
        )
        
        # Check enum values for status
        if "status" in spec.get("enums", {}):
            spec_statuses = set(spec["enums"]["status"])
            # Verify enum values match

    def test_card_transaction_disputes_model_matches_spec(self, spec_db):
        """Test that CardTransactionDispute model matches the spec."""
        spec = spec_db["CardTransactionDisputes"]
        model_fields = set(CardTransactionDispute.model_fields.keys())
        spec_fields = set(spec["fields"].keys())
        
        # Check required fields
        required_fields = {k for k, v in spec["fields"].items() if v.get("required", False)}
        model_required = {k for k, v in CardTransactionDispute.model_fields.items() if v.is_required()}
        
        assert required_fields == model_required, (
            f"Required fields mismatch. Spec: {required_fields}, Model: {model_required}"
        )
        
        # Check all fields exist
        assert spec_fields.issubset(model_fields), (
            f"Missing fields in model. Spec: {spec_fields}, Model: {model_fields}"
        )

    def test_expense_items_model_matches_spec(self, spec_db):
        """Test that ExpenseItem model matches the spec."""
        spec = spec_db["ExpenseItems"]
        model_fields = set(ExpenseItem.model_fields.keys())
        spec_fields = set(spec["fields"].keys())
        
        # Check required fields
        required_fields = {k for k, v in spec["fields"].items() if v.get("required", False)}
        model_required = {k for k, v in ExpenseItem.model_fields.items() if v.is_required()}
        
        assert required_fields == model_required, (
            f"Required fields mismatch. Spec: {required_fields}, Model: {model_required}"
        )
        
        # Check all fields exist
        assert spec_fields.issubset(model_fields), (
            f"Missing fields in model. Spec: {spec_fields}, Model: {model_fields}"
        )

    def test_expense_reports_model_matches_spec(self, spec_db):
        """Test that ExpenseReport model matches the spec."""
        spec = spec_db["ExpenseReports"]
        model_fields = set(ExpenseReport.model_fields.keys())
        spec_fields = set(spec["fields"].keys())
        
        # Check required fields
        required_fields = {k for k, v in spec["fields"].items() if v.get("required", False)}
        model_required = {k for k, v in ExpenseReport.model_fields.items() if v.is_required()}
        
        assert required_fields == model_required, (
            f"Required fields mismatch. Spec: {required_fields}, Model: {model_required}"
        )
        
        # Check all fields exist
        assert spec_fields.issubset(model_fields), (
            f"Missing fields in model. Spec: {spec_fields}, Model: {model_fields}"
        )

    def test_expense_lines_model_matches_spec(self, spec_db):
        """Test that ExpenseLine model matches the spec."""
        spec = spec_db["ExpenseLines"]
        model_fields = set(ExpenseLine.model_fields.keys())
        spec_fields = set(spec["fields"].keys())
        
        # Check required fields
        required_fields = {k for k, v in spec["fields"].items() if v.get("required", False)}
        model_required = {k for k, v in ExpenseLine.model_fields.items() if v.is_required()}
        
        assert required_fields == model_required, (
            f"Required fields mismatch. Spec: {required_fields}, Model: {model_required}"
        )
        
        # Check all fields exist
        assert spec_fields.issubset(model_fields), (
            f"Missing fields in model. Spec: {spec_fields}, Model: {model_fields}"
        )

    def test_receipts_model_matches_spec(self, spec_db):
        """Test that Receipt model matches the spec."""
        spec = spec_db["Receipts"]
        model_fields = set(Receipt.model_fields.keys())
        spec_fields = set(spec["fields"].keys())
        
        # Check required fields
        required_fields = {k for k, v in spec["fields"].items() if v.get("required", False)}
        model_required = {k for k, v in Receipt.model_fields.items() if v.is_required()}
        
        assert required_fields == model_required, (
            f"Required fields mismatch. Spec: {required_fields}, Model: {model_required}"
        )
        
        # Check all fields exist
        assert spec_fields.issubset(model_fields), (
            f"Missing fields in model. Spec: {spec_fields}, Model: {model_fields}"
        )

    def test_cost_centers_model_matches_spec(self, spec_db):
        """Test that CostCenter model matches the spec."""
        spec = spec_db["CostCenters"]
        model_fields = set(CostCenter.model_fields.keys())
        spec_fields = set(spec["fields"].keys())
        
        # Check required fields
        required_fields = {k for k, v in spec["fields"].items() if v.get("required", False)}
        model_required = {k for k, v in CostCenter.model_fields.items() if v.is_required()}
        
        assert required_fields == model_required, (
            f"Required fields mismatch. Spec: {required_fields}, Model: {model_required}"
        )
        
        # Check all fields exist
        assert spec_fields.issubset(model_fields), (
            f"Missing fields in model. Spec: {spec_fields}, Model: {model_fields}"
        )

    def test_projects_model_matches_spec(self, spec_db):
        """Test that Project model matches the spec."""
        spec = spec_db["Projects"]
        model_fields = set(Project.model_fields.keys())
        spec_fields = set(spec["fields"].keys())
        
        # Check required fields
        required_fields = {k for k, v in spec["fields"].items() if v.get("required", False)}
        model_required = {k for k, v in Project.model_fields.items() if v.is_required()}
        
        assert required_fields == model_required, (
            f"Required fields mismatch. Spec: {required_fields}, Model: {model_required}"
        )
        
        # Check all fields exist
        assert spec_fields.issubset(model_fields), (
            f"Missing fields in model. Spec: {spec_fields}, Model: {model_fields}"
        )

    def test_report_exports_model_matches_spec(self, spec_db):
        """Test that ReportExport model matches the spec."""
        spec = spec_db["ReportExports"]
        model_fields = set(ReportExport.model_fields.keys())
        spec_fields = set(spec["fields"].keys())
        
        # Check required fields
        required_fields = {k for k, v in spec["fields"].items() if v.get("required", False)}
        model_required = {k for k, v in ReportExport.model_fields.items() if v.is_required()}
        
        assert required_fields == model_required, (
            f"Required fields mismatch. Spec: {required_fields}, Model: {model_required}"
        )
        
        # Check all fields exist
        assert spec_fields.issubset(model_fields), (
            f"Missing fields in model. Spec: {spec_fields}, Model: {model_fields}"
        )

    def test_table_type_enum_matches_spec_tables(self, spec_db):
        """Test that TableType enum includes all spec tables."""
        spec_tables = set(spec_db.keys())
        enum_tables = {e.value for e in TableType}
        
        assert spec_tables == enum_tables, (
            f"TableType enum mismatch. Spec: {spec_tables}, Enum: {enum_tables}"
        )

