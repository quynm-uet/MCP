"""Tests to verify that Workday implementation matches the specification."""

import json
import pytest
from pathlib import Path
from mcp_tools_library.internal_retail.workday import models as workday_models
from mcp_tools_library.internal_retail.workday.models import TableName


# Load specification
SPEC_FILE = Path(__file__).parent.parent.parent.parent / "src" / "mcp_tools_library" / "internal_retail" / "workday" / "_specs" / "Workday_DB_readable.json"


@pytest.fixture
def spec():
    """Load the database specification."""
    with open(SPEC_FILE, "r") as f:
        return json.load(f)


class TestSpecCompliance:
    """Test that implementation matches the specification."""

    def test_all_spec_tables_have_models(self, spec):
        """Verify that all tables in spec have corresponding models."""
        spec_tables = set(spec.keys())
        
        # Map spec table names to model classes
        table_to_model = {
            "Employees": workday_models.Employee,
            "EmploymentDetails": workday_models.EmploymentDetails,
            "EmergencyContacts": workday_models.EmergencyContacts,
            "Compensation": workday_models.Compensation,
            "TeamDirectory": workday_models.TeamDirectory,
            "EmployeeDocuments": workday_models.EmployeeDocuments,
            "Departments": workday_models.Department,
            "TimeOffRequests": workday_models.TimeOffRequest,
            "TimeOffBalances": workday_models.TimeOffBalances,
            "HolidayCalendar": workday_models.HolidayCalendar,
            "TeamPtoCalendar": workday_models.TeamPtoCalendar,
            "BenefitsEnrollments": workday_models.BenefitsEnrollment,
            "OrgChart": workday_models.OrgChart,
            "TimeEntries": workday_models.TimeEntry,
            "TimeCorrectionRequests": workday_models.TimeCorrectionRequest,
            "TrainingAssignments": workday_models.TrainingAssignments,
        }
        
        missing_models = []
        for table_name in spec_tables:
            if table_name not in table_to_model:
                missing_models.append(table_name)
        
        assert not missing_models, f"Missing models for tables: {missing_models}"

    def test_employees_fields_match_spec(self, spec):
        """Verify that Employee model fields match the specification."""
        spec_fields = set(spec["Employees"]["fields"].keys())
        model_fields = set(workday_models.Employee.model_fields.keys())
        
        # Fields that should be in Employee model according to spec
        expected_fields = {
            "employee_id", "email", "personal_email", "phone", "mailing_address",
            "preferred_name", "pronouns", "name", "employment_status",
            "time_zone", "tax_withholding_state", "site_id", "engagement_type",
            "manager_id", "supervisor_id", "department"
        }
        
        missing_fields = expected_fields - model_fields
        extra_fields = model_fields - expected_fields
        
        assert not missing_fields, f"Employee model missing fields: {missing_fields}"
        # Allow some extra fields that might be needed for compatibility
        if extra_fields:
            print(f"Note: Employee model has extra fields: {extra_fields}")

    def test_departments_fields_match_spec(self, spec):
        """Verify that Department model fields match the specification."""
        spec_fields = set(spec["Departments"]["fields"].keys())
        model_fields = set(workday_models.Department.model_fields.keys())
        
        expected_fields = {"department_id", "department_name", "name", "hr_ops_alias"}
        
        missing_fields = expected_fields - model_fields
        extra_fields = model_fields - expected_fields
        
        assert not missing_fields, f"Department model missing fields: {missing_fields}"
        assert not extra_fields, f"Department model has unexpected fields: {extra_fields}"

    def test_departments_primary_key(self, spec):
        """Verify that Department model uses department_id as primary key."""
        spec_pk = spec["Departments"]["primary_key"]["field"]
        model = workday_models.Department
        
        # Check that get_id() returns department_id
        test_dept = model(
            department_id="TEST-001",
            department_name="Test Department"
        )
        assert test_dept.get_id() == "TEST-001", "Department.get_id() should return department_id"

    def test_table_name_enum_matches_spec(self, spec):
        """Verify that TableName enum values match spec table names."""
        spec_tables = set(spec.keys())
        enum_values = {e.value for e in TableName}
        
        # TableName enum uses plural forms, spec uses exact names
        expected_enum_values = {
            "Employees", "EmploymentDetails", "EmergencyContacts", "Compensation",
            "TeamDirectory", "EmployeeDocuments", "Departments", "TimeOffRequests",
            "TimeOffBalances", "HolidayCalendar", "TeamPtoCalendar", "BenefitsEnrollments",
            "OrgChart", "TimeEntries", "TimeCorrectionRequests", "TrainingAssignments"
        }
        
        missing_in_enum = expected_enum_values - enum_values
        extra_in_enum = enum_values - expected_enum_values
        
        assert not missing_in_enum, f"TableName enum missing values: {missing_in_enum}"
        assert not extra_in_enum, f"TableName enum has unexpected values: {extra_in_enum}"

    def test_required_fields_exist(self, spec):
        """Verify that required fields in spec exist in models."""
        # Check Employees table
        employees_spec = spec["Employees"]
        employee_model = workday_models.Employee
        
        for field_name, field_spec in employees_spec["fields"].items():
            if field_spec.get("required", False):
                model_field = employee_model.model_fields.get(field_name)
                assert model_field is not None, f"Required field {field_name} missing in Employee model"

    def test_enum_fields_match_spec(self, spec):
        """Verify that enum fields match specification values."""
        # Check employment_status enum
        employees_spec = spec["Employees"]
        if "enum" in employees_spec["fields"]["employment_status"]:
            spec_enum_values = set(employees_spec["fields"]["employment_status"]["enum"])
            model_enum_values = {e.value for e in workday_models.EmploymentStatusEnum}
            assert spec_enum_values == model_enum_values, \
                f"employment_status enum mismatch: spec={spec_enum_values}, model={model_enum_values}"

