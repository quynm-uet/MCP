from enum import Enum
from pydantic import BaseModel, Field
from typing import Any, Dict, Optional, List, Union


# === ENUMS ===

class TableName(str, Enum):
    """Enumeration of available Workday table names."""
    employee = "Employees"
    employment_details = "EmploymentDetails"
    emergency_contacts = "EmergencyContacts"
    compensation = "Compensation"
    team_directory = "TeamDirectory"
    employee_documents = "EmployeeDocuments"
    department = "Departments"
    time_off_request = "TimeOffRequests"
    time_off_balances = "TimeOffBalances"
    holiday_calendar = "HolidayCalendar"
    team_pto_calendar = "TeamPtoCalendar"
    benefits_enrollment = "BenefitsEnrollments"
    org_chart = "OrgChart"
    time_entry = "TimeEntries"
    time_correction_request = "TimeCorrectionRequests"
    training_assignments = "TrainingAssignments"


class EmploymentStatusEnum(str, Enum):
    active = "Active"


class PayFrequencyEnum(str, Enum):
    annual = "annual"
    monthly = "monthly"
    biweekly = "biweekly"


class RoleEnum(str, Enum):
    cx_ops_director = "CX Operations Director"
    hr_business_partner = "HR Business Partner"


class TimeOffStatusEnum(str, Enum):
    submitted = "submitted"
    approved = "approved"


class BenefitStatusEnum(str, Enum):
    initiated = "initiated"
    pending = "pending"


class QLETypeEnum(str, Enum):
    birth = "Birth"
    domestic_partner = "DomesticPartner"


class TeamPtoCalendarStatusEnum(str, Enum):
    approved = "approved"
    approved_pending = "approved-pending"


# === BASE MODELS ===

class TableList(BaseModel):
    """List of logical Workday tables."""
    tables: List[str] = Field(
        ...,
        description="Array of table names available in Workday connector.",
        examples=[["Employees", "TimeOffRequests", "Departments"]],
    )


class Item(BaseModel):
    """Generic item record returned from a Workday table."""
    dynamicProperties: Optional[Dict[str, Any]] = Field(
        default=None,
        description="All fields for the item as key/value pairs, based on table schema.",
    )


# === PYDANTIC MODELS ===


class Employee(BaseModel):
    employee_id: str = Field(..., description="Unique employee identifier in Workday.")
    email: str = Field(..., description="Employee work email address.")
    personal_email: Optional[str] = Field(None, description="Employee personal email address.")
    phone: Optional[str] = Field(None, description="Primary phone number.")
    mailing_address: Optional[str] = Field(None, description="Primary mailing address.")
    preferred_name: Optional[str] = Field(None, description="Preferred name.")
    pronouns: Optional[str] = Field(None, description="Preferred pronouns.")
    name: str = Field(..., description="Employee full legal or preferred name.")
    employment_status: EmploymentStatusEnum = Field(
        ...,
        description="Current employment status."
    )
    time_zone: Optional[str] = Field(None, description="Employee's time zone for scheduling.")
    tax_withholding_state: Optional[str] = Field(None, description="Two-letter state code for tax withholding (e.g., TX).")
    site_id: Optional[str] = Field(None, description="Primary work site identifier (e.g., DC-NV).")
    engagement_type: Optional[str] = Field(None, description="Engagement classification used in letters/routing (e.g., contractor).")
    manager_id: Optional[str] = Field(None, description="Direct manager's employee_id.")
    supervisor_id: Optional[str] = Field(None, description="Operational supervisor's employee_id.")
    department: Optional[str] = Field(None, description="Department name.")

    def get_id(self):
        return self.employee_id


class EmploymentDetails(BaseModel):
    """Employment attributes and reporting lines for employees."""
    employee_id: str = Field(..., description="Employee identifier.")
    job_title: Optional[str] = Field(None, description="Job title.")
    department_id: Optional[str] = Field(None, description="Department identifier.")
    manager_id: Optional[str] = Field(None, description="Direct manager's employee_id.")
    supervisor_id: Optional[str] = Field(None, description="Operational supervisor's employee_id (used for time corrections approvals).")
    employment_type: Optional[str] = Field(None, description="Employment type (e.g., Full-time, Part-time, Contractor).")
    start_date: Optional[str] = Field(None, description="Start date (ISO-8601).")
    probation_end_date: Optional[str] = Field(None, description="Probation period end date (ISO-8601).")
    location: Optional[str] = Field(None, description="Primary work location.")
    hr_business_partner_id: Optional[str] = Field(None, description="HR business partner's employee_id.")
    team_id: Optional[str] = Field(None, description="Team identifier used for team-scoped queries and coverage.")
    business_role: Optional[str] = Field(None, description="Business role label used for routing/filters (e.g., HR Business Partner).")

    def get_id(self):
        return self.employee_id


class Compensation(BaseModel):
    """Compensation data for employees."""
    employee_id: str = Field(..., description="Employee identifier.")
    base_salary: Optional[float] = Field(None, description="Base salary amount (currency scoped outside).")
    pay_frequency: Optional[PayFrequencyEnum] = Field(None, description="Pay cadence.")

    def get_id(self):
        return self.employee_id


class EmergencyContacts(BaseModel):
    """Emergency contact information per employee."""
    employee_id: str = Field(..., description="Employee identifier.")
    name: str = Field(..., description="Emergency contact name.")
    phone: str = Field(..., description="Emergency contact phone number.")

    def get_id(self):
        return f"{self.employee_id}_{self.name}"


class TeamDirectory(BaseModel):
    """Directory of direct reports per manager."""
    manager_id: str = Field(..., description="Manager's employee_id.")
    report_employee_ids: Optional[List[str]] = Field(None, description="Array of direct report employee_ids.")

    def get_id(self):
        return self.manager_id


class EmployeeDocuments(BaseModel):
    """Links to employee payroll and employment documents."""
    employee_id: str = Field(..., description="Employee identifier.")
    payslip_links: Optional[List[str]] = Field(None, description="Array of payslip URLs (latest first).")
    contract_link: Optional[str] = Field(None, description="URL to the employment contract.")
    employee_id_card_link: Optional[str] = Field(None, description="URL to the employee ID card page.")

    def get_id(self):
        return self.employee_id


class TimeOffBalances(BaseModel):
    """Balances and accruals for PTO and sick time."""
    employee_id: str = Field(..., description="Employee identifier.")
    pto_balance_hours: float = Field(..., description="Current PTO balance in hours.")
    sick_balance_hours: Optional[float] = Field(None, description="Current sick time balance in hours.")
    accrual_rate_hours_per_pay_period: Optional[float] = Field(None, description="Accrual rate per pay period in hours.")
    last_updated_at: Optional[str] = Field(None, description="Timestamp of last balance update (ISO-8601).")

    def get_id(self):
        return self.employee_id


class HolidayCalendar(BaseModel):
    """Company holidays by location."""
    location_code: str = Field(..., description="Location code (e.g., HQ, DC-NV).")
    holiday_date: str = Field(..., description="Holiday date (ISO-8601).")
    holiday_name: str = Field(..., description="Holiday name.")

    def get_id(self):
        return f"{self.location_code}_{self.holiday_date}"


class TeamPtoCalendar(BaseModel):
    """Approved or pending PTO dates by employee for team visibility."""
    employee_id: str = Field(..., description="Employee identifier.")
    date_from: str = Field(..., description="Start date (ISO-8601).")
    date_to: str = Field(..., description="End date (ISO-8601).")
    status: TeamPtoCalendarStatusEnum = Field(..., description="Status of leave window.")

    def get_id(self):
        return f"{self.employee_id}_{self.date_from}_{self.date_to}"


class OrgChart(BaseModel):
    """Organization mapping: reporting and HRBP assignment."""
    employee_id: str = Field(..., description="Employee identifier.")
    manager_id: Optional[str] = Field(None, description="Manager's employee_id.")
    hrbp_id: Optional[str] = Field(None, description="HR business partner's employee_id.")
    department_id: Optional[str] = Field(None, description="Department identifier.")

    def get_id(self):
        return self.employee_id


class TrainingAssignments(BaseModel):
    """Required and assigned trainings per employee with due dates."""
    employee_id: str = Field(..., description="Employee identifier.")
    training_id: str = Field(..., description="Training identifier.")
    training_name: str = Field(..., description="Training name.")
    due_date: Optional[str] = Field(None, description="Due date (ISO-8601).")
    status: Optional[str] = Field(None, description="Status of training (e.g., assigned, completed, overdue).")

    def get_id(self):
        return f"{self.employee_id}_{self.training_id}"


class Department(BaseModel):
    department_id: str = Field(..., description="Department unique identifier.")
    department_name: str = Field(..., description="Department name.")
    name: Optional[str] = Field(None, description="Deprecated: previous department name field.")
    hr_ops_alias: Optional[str] = Field(None, description="HR Operations group mailbox/alias used for escalations.")

    def get_id(self):
        return self.department_id


class TimeOffRequest(BaseModel):
    employee_id: str = Field(..., description="Requester’s employee_id.")
    type: str = Field(..., description="Type of time off (e.g., PTO).")
    start_date: str = Field(..., description="Start date (ISO-8601).")
    end_date: str = Field(..., description="End date (ISO-8601).")
    days: Optional[float] = Field(None, description="Total number of days.")
    approver_id: Optional[str] = Field(None, description="Primary approver’s employee_id.")
    approver_chain: Optional[List[str]] = Field(None, description="Ordered list of additional approver IDs (array of employee_ids). Use it, when additional approvals required, e.g., when the employee submit the PTO request during the blackout dates")
    exception_note: Optional[str] = Field(None, description="Reason for exception.")
    team_id: Optional[str] = Field(None, description="Team identifier.")
    status: Optional[TimeOffStatusEnum] = Field(
        None,
        description="Request status."
    )

    def get_id(self):
        return f"{self.employee_id}_{self.start_date}_{self.type}"


class BenefitsEnrollment(BaseModel):
    employee_id: str = Field(..., description="Employee for the enrollment.")
    status: BenefitStatusEnum = Field(
        ...,
        description="Status (initiated, pending)."
    )
    qle_type: Optional[QLETypeEnum] = Field(
        None,
        description="Qualifying life event type."
    )

    def get_id(self):
        return f"{self.employee_id}_{self.status}"


class TimeEntry(BaseModel):
    id: str = Field(..., description="Unique identifier of time entry.")
    employee_id: str = Field(..., description="Owner of the time entry.")
    date: str = Field(..., description="Calendar date (ISO-8601).")

    def get_id(self):
        return self.id


class TimeCorrectionRequest(BaseModel):
    employee_id: str = Field(..., description="Employee whose entry is corrected.")
    time_entry_id: str = Field(..., description="Reference ID of original time entry.")
    site_id: str = Field(..., description="Work site identifier.")
    codes: List[str] = Field(..., description="Applied time codes.")
    hours_REG: Optional[float] = Field(None, alias="hours.REG", description="Regular hours.")
    hours_OT15: Optional[float] = Field(None, alias="hours.OT15", description="OT 1.5x hours.")
    hours_OT20: Optional[float] = Field(None, alias="hours.OT20", description="OT 2.0x hours.")
    reason: str = Field(..., description="Explanation for correction.")
    supporting_attachment_link: Optional[str] = Field(None, description="Link to supporting evidence.")
    approver_id: str = Field(..., description="Approver’s employee_id.")
    date: Optional[str] = Field(None, description="Target date (ISO-8601).")
    shift_start: Optional[str] = Field(None, description="Shift start time.")
    shift_end: Optional[str] = Field(None, description="Shift end time.")

    def get_id(self):
        return f"{self.employee_id}_{self.time_entry_id}"


# === CREATE INPUT MODELS ===

class EmployeeCreateInput(BaseModel):
    """Input schema for creating an employee."""
    employee_id: str = Field(..., description="Unique employee identifier in Workday.", examples=["EMP-00123"])
    email: str = Field(..., description="Employee work email address.", examples=["john.doe@example.com"])
    personal_email: Optional[str] = Field(None, description="Employee personal email address.", examples=["john.personal@example.com"])
    phone: Optional[str] = Field(None, description="Primary phone number.", examples=["+1-555-123-4567"])
    mailing_address: Optional[str] = Field(None, description="Primary mailing address.", examples=["123 Main St, City, State 12345"])
    preferred_name: Optional[str] = Field(None, description="Preferred name.", examples=["Johnny"])
    pronouns: Optional[str] = Field(None, description="Preferred pronouns.", examples=["he/him"])
    name: str = Field(..., description="Employee full legal or preferred name.", examples=["John Doe"])
    employment_status: EmploymentStatusEnum = Field(..., description="Current employment status.", examples=["Active"])
    time_zone: Optional[str] = Field(None, description="Employee's time zone for scheduling.", examples=["America/New_York"])
    tax_withholding_state: Optional[str] = Field(None, description="Two-letter state code for tax withholding (e.g., TX).", examples=["NY"])
    site_id: Optional[str] = Field(None, description="Primary work site identifier (e.g., DC-NV).", examples=["DC-NV"])
    engagement_type: Optional[str] = Field(None, description="Engagement classification used in letters/routing (e.g., contractor).", examples=["Full-time"])
    manager_id: Optional[str] = Field(None, description="Direct manager's employee_id.", examples=["EMP-00001"])
    supervisor_id: Optional[str] = Field(None, description="Operational supervisor's employee_id.", examples=["EMP-00002"])
    department: Optional[str] = Field(None, description="Department name.", examples=["Engineering"])


class EmploymentDetailsCreateInput(BaseModel):
    """Input schema for creating employment details."""
    employee_id: str = Field(..., description="Employee identifier.", examples=["EMP-00123"])
    job_title: Optional[str] = Field(None, description="Job title.", examples=["Software Engineer"])
    department_id: Optional[str] = Field(None, description="Department identifier.", examples=["DEPT-001"])
    manager_id: Optional[str] = Field(None, description="Direct manager's employee_id.", examples=["EMP-00001"])
    supervisor_id: Optional[str] = Field(None, description="Operational supervisor's employee_id.", examples=["EMP-00002"])
    employment_type: Optional[str] = Field(None, description="Employment type (e.g., Full-time, Part-time, Contractor).", examples=["Full-time"])
    start_date: Optional[str] = Field(None, description="Start date (ISO-8601).", examples=["2025-01-15"])
    probation_end_date: Optional[str] = Field(None, description="Probation period end date (ISO-8601).", examples=["2025-04-15"])
    location: Optional[str] = Field(None, description="Primary work location.", examples=["HQ-NY"])
    hr_business_partner_id: Optional[str] = Field(None, description="HR business partner's employee_id.", examples=["EMP-00003"])
    team_id: Optional[str] = Field(None, description="Team identifier.", examples=["TEAM-001"])
    business_role: Optional[str] = Field(None, description="Business role label.", examples=["HR Business Partner"])


class CompensationCreateInput(BaseModel):
    """Input schema for creating compensation."""
    employee_id: str = Field(..., description="Employee identifier.", examples=["EMP-00123"])
    base_salary: Optional[float] = Field(None, description="Base salary amount.", examples=[75000.0])
    pay_frequency: Optional[PayFrequencyEnum] = Field(None, description="Pay cadence.", examples=["monthly"])


class EmergencyContactsCreateInput(BaseModel):
    """Input schema for creating emergency contact."""
    employee_id: str = Field(..., description="Employee identifier.", examples=["EMP-00123"])
    name: str = Field(..., description="Emergency contact name.", examples=["Jane Doe"])
    phone: str = Field(..., description="Emergency contact phone number.", examples=["+1-555-987-6543"])


class TeamDirectoryCreateInput(BaseModel):
    """Input schema for creating team directory."""
    manager_id: str = Field(..., description="Manager's employee_id.", examples=["EMP-00001"])
    report_employee_ids: Optional[List[str]] = Field(None, description="Array of direct report employee_ids.", examples=[["EMP-00123", "EMP-00124"]])


class EmployeeDocumentsCreateInput(BaseModel):
    """Input schema for creating employee documents."""
    employee_id: str = Field(..., description="Employee identifier.", examples=["EMP-00123"])
    payslip_links: Optional[List[str]] = Field(None, description="Array of payslip URLs.", examples=[["https://example.com/payslip1.pdf"]])
    contract_link: Optional[str] = Field(None, description="URL to the employment contract.", examples=["https://example.com/contract.pdf"])
    employee_id_card_link: Optional[str] = Field(None, description="URL to the employee ID card page.", examples=["https://example.com/id-card"])


class TimeOffBalancesCreateInput(BaseModel):
    """Input schema for creating time off balances."""
    employee_id: str = Field(..., description="Employee identifier.", examples=["EMP-00123"])
    pto_balance_hours: float = Field(..., description="Current PTO balance in hours.", examples=[80.0])
    sick_balance_hours: Optional[float] = Field(None, description="Current sick time balance in hours.", examples=[40.0])
    accrual_rate_hours_per_pay_period: Optional[float] = Field(None, description="Accrual rate per pay period in hours.", examples=[4.0])
    last_updated_at: Optional[str] = Field(None, description="Timestamp of last balance update (ISO-8601).", examples=["2025-01-15T00:00:00Z"])


class HolidayCalendarCreateInput(BaseModel):
    """Input schema for creating holiday calendar entry."""
    location_code: str = Field(..., description="Location code (e.g., HQ, DC-NV).", examples=["HQ-NY"])
    holiday_date: str = Field(..., description="Holiday date (ISO-8601).", examples=["2025-12-25"])
    holiday_name: str = Field(..., description="Holiday name.", examples=["Christmas"])


class TeamPtoCalendarCreateInput(BaseModel):
    """Input schema for creating team PTO calendar entry."""
    employee_id: str = Field(..., description="Employee identifier.", examples=["EMP-00123"])
    date_from: str = Field(..., description="Start date (ISO-8601).", examples=["2025-01-15"])
    date_to: str = Field(..., description="End date (ISO-8601).", examples=["2025-01-17"])
    status: TeamPtoCalendarStatusEnum = Field(..., description="Status of leave window.", examples=["approved"])


class OrgChartCreateInput(BaseModel):
    """Input schema for creating org chart entry."""
    employee_id: str = Field(..., description="Employee identifier.", examples=["EMP-00123"])
    manager_id: Optional[str] = Field(None, description="Manager's employee_id.", examples=["EMP-00001"])
    hrbp_id: Optional[str] = Field(None, description="HR business partner's employee_id.", examples=["EMP-00003"])
    department_id: Optional[str] = Field(None, description="Department identifier.", examples=["DEPT-001"])


class TrainingAssignmentsCreateInput(BaseModel):
    """Input schema for creating training assignment."""
    employee_id: str = Field(..., description="Employee identifier.", examples=["EMP-00123"])
    training_id: str = Field(..., description="Training identifier.", examples=["TRN-001"])
    training_name: str = Field(..., description="Training name.", examples=["Safety Training"])
    due_date: Optional[str] = Field(None, description="Due date (ISO-8601).", examples=["2025-03-15"])
    status: Optional[str] = Field(None, description="Status of training.", examples=["assigned"])


class DepartmentCreateInput(BaseModel):
    """Input schema for creating a department."""
    department_id: str = Field(..., description="Department unique identifier.", examples=["DEPT-001"])
    department_name: str = Field(..., description="Department name.", examples=["Engineering"])
    name: Optional[str] = Field(None, description="Deprecated: previous department name field.", examples=["Engineering"])
    hr_ops_alias: Optional[str] = Field(None, description="HR Operations group mailbox/alias used for escalations.", examples=["ENG"])


class TimeOffRequestCreateInput(BaseModel):
    """Input schema for creating a time off request."""
    employee_id: str = Field(..., description="Requester's employee_id.", examples=["EMP-00123"])
    type: str = Field(..., description="Type of time off (e.g., PTO).", examples=["PTO"])
    start_date: str = Field(..., description="Start date (ISO-8601).", examples=["2025-01-15"])
    end_date: str = Field(..., description="End date (ISO-8601).", examples=["2025-01-17"])
    days: Optional[float] = Field(None, description="Total number of days.", examples=[3.0])
    approver_id: Optional[str] = Field(None, description="Primary approver's employee_id.", examples=["EMP-00001"])
    approver_chain: Optional[List[str]] = Field(None, description="Ordered list of additional approver IDs (array of employee_ids). Use it, when additional approvals required, e.g., when the employee submit the PTO request during the blackout dates", examples=[["EMP-00001", "EMP-00002"]])
    exception_note: Optional[str] = Field(None, description="Reason for exception.", examples=["Family emergency"])
    team_id: Optional[str] = Field(None, description="Team identifier.", examples=["TEAM-001"])
    status: Optional[TimeOffStatusEnum] = Field(None, description="Request status.", examples=["submitted"])


class BenefitsEnrollmentCreateInput(BaseModel):
    """Input schema for creating a benefits enrollment."""
    employee_id: str = Field(..., description="Employee for the enrollment.", examples=["EMP-00123"])
    status: BenefitStatusEnum = Field(..., description="Status (initiated, pending).", examples=["initiated"])
    qle_type: Optional[QLETypeEnum] = Field(None, description="Qualifying life event type.", examples=["Birth"])


class TimeEntryCreateInput(BaseModel):
    """Input schema for creating a time entry."""
    id: str = Field(..., description="Unique identifier of time entry.", examples=["TE-001"])
    employee_id: str = Field(..., description="Owner of the time entry.", examples=["EMP-00123"])
    date: str = Field(..., description="Calendar date (ISO-8601).", examples=["2025-01-15"])


class TimeCorrectionRequestCreateInput(BaseModel):
    """Input schema for creating a time correction request."""
    employee_id: str = Field(..., description="Employee whose entry is corrected.", examples=["EMP-00123"])
    time_entry_id: str = Field(..., description="Reference ID of original time entry.", examples=["TE-001"])
    site_id: str = Field(..., description="Work site identifier.", examples=["SITE-001"])
    codes: List[str] = Field(..., description="Applied time codes.", examples=[["REG", "OT15"]])
    hours_REG: Optional[float] = Field(None, alias="hours.REG", description="Regular hours.", examples=[8.0])
    hours_OT15: Optional[float] = Field(None, alias="hours.OT15", description="OT 1.5x hours.", examples=[2.0])
    hours_OT20: Optional[float] = Field(None, alias="hours.OT20", description="OT 2.0x hours.", examples=[0.0])
    reason: str = Field(..., description="Explanation for correction.", examples=["Forgot to log hours"])
    supporting_attachment_link: Optional[str] = Field(None, description="Link to supporting evidence.", examples=["https://example.com/attachment.pdf"])
    approver_id: str = Field(..., description="Approver's employee_id.", examples=["EMP-00001"])
    date: Optional[str] = Field(None, description="Target date (ISO-8601).", examples=["2025-01-15"])
    shift_start: Optional[str] = Field(None, description="Shift start time.", examples=["09:00"])
    shift_end: Optional[str] = Field(None, description="Shift end time.", examples=["17:00"])


# === UPDATE INPUT MODELS ===

class EmployeeUpdateInput(BaseModel):
    """Input schema for updating an employee."""
    email: Optional[str] = Field(None, description="Employee work email address.", examples=["john.doe@example.com"])
    personal_email: Optional[str] = Field(None, description="Employee personal email address.", examples=["john.personal@example.com"])
    phone: Optional[str] = Field(None, description="Primary phone number.", examples=["+1-555-123-4567"])
    mailing_address: Optional[str] = Field(None, description="Primary mailing address.", examples=["123 Main St, City, State 12345"])
    preferred_name: Optional[str] = Field(None, description="Preferred name.", examples=["Johnny"])
    pronouns: Optional[str] = Field(None, description="Preferred pronouns.", examples=["he/him"])
    name: Optional[str] = Field(None, description="Employee full legal or preferred name.", examples=["John Doe"])
    employment_status: Optional[EmploymentStatusEnum] = Field(None, description="Current employment status.", examples=["Active"])
    time_zone: Optional[str] = Field(None, description="Employee's time zone for scheduling.", examples=["America/New_York"])
    tax_withholding_state: Optional[str] = Field(None, description="Two-letter state code for tax withholding (e.g., TX).", examples=["NY"])
    site_id: Optional[str] = Field(None, description="Primary work site identifier (e.g., DC-NV).", examples=["DC-NV"])
    engagement_type: Optional[str] = Field(None, description="Engagement classification used in letters/routing (e.g., contractor).", examples=["Full-time"])
    manager_id: Optional[str] = Field(None, description="Direct manager's employee_id.", examples=["EMP-00001"])
    supervisor_id: Optional[str] = Field(None, description="Operational supervisor's employee_id.", examples=["EMP-00002"])
    department: Optional[str] = Field(None, description="Department name.", examples=["Engineering"])


class EmploymentDetailsUpdateInput(BaseModel):
    """Input schema for updating employment details."""
    job_title: Optional[str] = Field(None, description="Job title.", examples=["Senior Software Engineer"])
    department_id: Optional[str] = Field(None, description="Department identifier.", examples=["DEPT-001"])
    manager_id: Optional[str] = Field(None, description="Direct manager's employee_id.", examples=["EMP-00001"])
    supervisor_id: Optional[str] = Field(None, description="Operational supervisor's employee_id.", examples=["EMP-00002"])
    employment_type: Optional[str] = Field(None, description="Employment type.", examples=["Full-time"])
    start_date: Optional[str] = Field(None, description="Start date (ISO-8601).", examples=["2025-01-15"])
    probation_end_date: Optional[str] = Field(None, description="Probation period end date (ISO-8601).", examples=["2025-04-15"])
    location: Optional[str] = Field(None, description="Primary work location.", examples=["HQ-NY"])
    hr_business_partner_id: Optional[str] = Field(None, description="HR business partner's employee_id.", examples=["EMP-00003"])
    team_id: Optional[str] = Field(None, description="Team identifier.", examples=["TEAM-001"])
    business_role: Optional[str] = Field(None, description="Business role label.", examples=["HR Business Partner"])


class CompensationUpdateInput(BaseModel):
    """Input schema for updating compensation."""
    base_salary: Optional[float] = Field(None, description="Base salary amount.", examples=[80000.0])
    pay_frequency: Optional[PayFrequencyEnum] = Field(None, description="Pay cadence.", examples=["monthly"])


class EmergencyContactsUpdateInput(BaseModel):
    """Input schema for updating emergency contact."""
    name: Optional[str] = Field(None, description="Emergency contact name.", examples=["Jane Doe"])
    phone: Optional[str] = Field(None, description="Emergency contact phone number.", examples=["+1-555-987-6543"])


class TeamDirectoryUpdateInput(BaseModel):
    """Input schema for updating team directory."""
    report_employee_ids: Optional[List[str]] = Field(None, description="Array of direct report employee_ids.", examples=[["EMP-00123", "EMP-00124"]])


class EmployeeDocumentsUpdateInput(BaseModel):
    """Input schema for updating employee documents."""
    payslip_links: Optional[List[str]] = Field(None, description="Array of payslip URLs.", examples=[["https://example.com/payslip1.pdf"]])
    contract_link: Optional[str] = Field(None, description="URL to the employment contract.", examples=["https://example.com/contract.pdf"])
    employee_id_card_link: Optional[str] = Field(None, description="URL to the employee ID card page.", examples=["https://example.com/id-card"])


class TimeOffBalancesUpdateInput(BaseModel):
    """Input schema for updating time off balances."""
    pto_balance_hours: Optional[float] = Field(None, description="Current PTO balance in hours.", examples=[80.0])
    sick_balance_hours: Optional[float] = Field(None, description="Current sick time balance in hours.", examples=[40.0])
    accrual_rate_hours_per_pay_period: Optional[float] = Field(None, description="Accrual rate per pay period in hours.", examples=[4.0])
    last_updated_at: Optional[str] = Field(None, description="Timestamp of last balance update (ISO-8601).", examples=["2025-01-15T00:00:00Z"])


class HolidayCalendarUpdateInput(BaseModel):
    """Input schema for updating holiday calendar entry."""
    holiday_name: Optional[str] = Field(None, description="Holiday name.", examples=["Christmas"])


class TeamPtoCalendarUpdateInput(BaseModel):
    """Input schema for updating team PTO calendar entry."""
    date_from: Optional[str] = Field(None, description="Start date (ISO-8601).", examples=["2025-01-15"])
    date_to: Optional[str] = Field(None, description="End date (ISO-8601).", examples=["2025-01-17"])
    status: Optional[TeamPtoCalendarStatusEnum] = Field(None, description="Status of leave window.", examples=["approved"])


class OrgChartUpdateInput(BaseModel):
    """Input schema for updating org chart entry."""
    manager_id: Optional[str] = Field(None, description="Manager's employee_id.", examples=["EMP-00001"])
    hrbp_id: Optional[str] = Field(None, description="HR business partner's employee_id.", examples=["EMP-00003"])
    department_id: Optional[str] = Field(None, description="Department identifier.", examples=["DEPT-001"])


class TrainingAssignmentsUpdateInput(BaseModel):
    """Input schema for updating training assignment."""
    training_name: Optional[str] = Field(None, description="Training name.", examples=["Safety Training"])
    due_date: Optional[str] = Field(None, description="Due date (ISO-8601).", examples=["2025-03-15"])
    status: Optional[str] = Field(None, description="Status of training.", examples=["assigned"])


class DepartmentUpdateInput(BaseModel):
    """Input schema for updating a department."""
    department_name: Optional[str] = Field(None, description="Department name.", examples=["Engineering"])
    name: Optional[str] = Field(None, description="Deprecated: previous department name field.", examples=["Engineering"])
    hr_ops_alias: Optional[str] = Field(None, description="HR Operations group mailbox/alias used for escalations.", examples=["ENG"])


class TimeOffRequestUpdateInput(BaseModel):
    """Input schema for updating a time off request."""
    type: Optional[str] = Field(None, description="Type of time off (e.g., PTO).", examples=["PTO"])
    start_date: Optional[str] = Field(None, description="Start date (ISO-8601).", examples=["2025-01-15"])
    end_date: Optional[str] = Field(None, description="End date (ISO-8601).", examples=["2025-01-17"])
    days: Optional[float] = Field(None, description="Total number of days.", examples=[3.0])
    approver_id: Optional[str] = Field(None, description="Primary approver's employee_id.", examples=["EMP-00001"])
    approver_chain: Optional[List[str]] = Field(None, description="Ordered list of additional approver IDs (array of employee_ids). Use it, when additional approvals required, e.g., when the employee submit the PTO request during the blackout dates", examples=[["EMP-00001", "EMP-00002"]])
    exception_note: Optional[str] = Field(None, description="Reason for exception.", examples=["Family emergency"])
    team_id: Optional[str] = Field(None, description="Team identifier.", examples=["TEAM-001"])
    status: Optional[TimeOffStatusEnum] = Field(None, description="Request status.", examples=["approved"])


class BenefitsEnrollmentUpdateInput(BaseModel):
    """Input schema for updating a benefits enrollment."""
    status: Optional[BenefitStatusEnum] = Field(None, description="Status (initiated, pending).", examples=["pending"])
    qle_type: Optional[QLETypeEnum] = Field(None, description="Qualifying life event type.", examples=["Birth"])


class TimeEntryUpdateInput(BaseModel):
    """Input schema for updating a time entry."""
    employee_id: Optional[str] = Field(None, description="Owner of the time entry.", examples=["EMP-00123"])
    date: Optional[str] = Field(None, description="Calendar date (ISO-8601).", examples=["2025-01-15"])


class TimeCorrectionRequestUpdateInput(BaseModel):
    """Input schema for updating a time correction request."""
    site_id: Optional[str] = Field(None, description="Work site identifier.", examples=["SITE-001"])
    codes: Optional[List[str]] = Field(None, description="Applied time codes.", examples=[["REG", "OT15"]])
    hours_REG: Optional[float] = Field(None, alias="hours.REG", description="Regular hours.", examples=[8.0])
    hours_OT15: Optional[float] = Field(None, alias="hours.OT15", description="OT 1.5x hours.", examples=[2.0])
    hours_OT20: Optional[float] = Field(None, alias="hours.OT20", description="OT 2.0x hours.", examples=[0.0])
    reason: Optional[str] = Field(None, description="Explanation for correction.", examples=["Forgot to log hours"])
    supporting_attachment_link: Optional[str] = Field(None, description="Link to supporting evidence.", examples=["https://example.com/attachment.pdf"])
    approver_id: Optional[str] = Field(None, description="Approver's employee_id.", examples=["EMP-00001"])
    date: Optional[str] = Field(None, description="Target date (ISO-8601).", examples=["2025-01-15"])
    shift_start: Optional[str] = Field(None, description="Shift start time.", examples=["09:00"])
    shift_end: Optional[str] = Field(None, description="Shift end time.", examples=["17:00"])


# === FILTER MODELS FOR UPDATE ===

class EmployeeFilter(BaseModel):
    """Filter model for identifying an employee."""
    employee_id: str = Field(..., description="Unique employee identifier.", examples=["EMP-00123"])


class DepartmentFilter(BaseModel):
    """Filter model for identifying a department."""
    department_id: str = Field(..., description="Department unique identifier.", examples=["DEPT-001"])


class TimeOffRequestFilter(BaseModel):
    """Filter model for identifying a time off request."""
    employee_id: Optional[str] = Field(None, description="Requester's employee_id.", examples=["EMP-00123"])
    start_date: Optional[str] = Field(None, description="Start date (ISO-8601).", examples=["2025-01-15"])
    type: Optional[str] = Field(None, description="Type of time off.", examples=["PTO"])


class BenefitsEnrollmentFilter(BaseModel):
    """Filter model for identifying a benefits enrollment."""
    employee_id: str = Field(..., description="Employee for the enrollment.", examples=["EMP-00123"])
    status: Optional[BenefitStatusEnum] = Field(None, description="Status.", examples=["initiated"])


class TimeEntryFilter(BaseModel):
    """Filter model for identifying a time entry."""
    id: str = Field(..., description="Unique identifier of time entry.", examples=["TE-001"])


class TimeCorrectionRequestFilter(BaseModel):
    """Filter model for identifying a time correction request."""
    employee_id: str = Field(..., description="Employee whose entry is corrected.", examples=["EMP-00123"])
    time_entry_id: str = Field(..., description="Reference ID of original time entry.", examples=["TE-001"])


class EmploymentDetailsFilter(BaseModel):
    """Filter model for identifying employment details."""
    employee_id: str = Field(..., description="Employee identifier.", examples=["EMP-00123"])


class CompensationFilter(BaseModel):
    """Filter model for identifying compensation."""
    employee_id: str = Field(..., description="Employee identifier.", examples=["EMP-00123"])


class EmergencyContactsFilter(BaseModel):
    """Filter model for identifying emergency contact."""
    employee_id: str = Field(..., description="Employee identifier.", examples=["EMP-00123"])
    name: Optional[str] = Field(None, description="Emergency contact name.", examples=["Jane Doe"])


class TeamDirectoryFilter(BaseModel):
    """Filter model for identifying team directory."""
    manager_id: str = Field(..., description="Manager's employee_id.", examples=["EMP-00001"])


class EmployeeDocumentsFilter(BaseModel):
    """Filter model for identifying employee documents."""
    employee_id: str = Field(..., description="Employee identifier.", examples=["EMP-00123"])


class TimeOffBalancesFilter(BaseModel):
    """Filter model for identifying time off balances."""
    employee_id: str = Field(..., description="Employee identifier.", examples=["EMP-00123"])


class HolidayCalendarFilter(BaseModel):
    """Filter model for identifying holiday calendar entry."""
    location_code: Optional[str] = Field(None, description="Location code.", examples=["HQ-NY"])
    holiday_date: Optional[str] = Field(None, description="Holiday date (ISO-8601).", examples=["2025-12-25"])


class TeamPtoCalendarFilter(BaseModel):
    """Filter model for identifying team PTO calendar entry."""
    employee_id: Optional[str] = Field(None, description="Employee identifier.", examples=["EMP-00123"])
    date_from: Optional[str] = Field(None, description="Start date (ISO-8601).", examples=["2025-01-15"])


class OrgChartFilter(BaseModel):
    """Filter model for identifying org chart entry."""
    employee_id: str = Field(..., description="Employee identifier.", examples=["EMP-00123"])


class TrainingAssignmentsFilter(BaseModel):
    """Filter model for identifying training assignment."""
    employee_id: Optional[str] = Field(None, description="Employee identifier.", examples=["EMP-00123"])
    training_id: Optional[str] = Field(None, description="Training identifier.", examples=["TRN-001"])


__all__ = [
    "TableList",
    "Item",
    "TableName",
    "EmploymentStatusEnum",
    "PayFrequencyEnum",
    "RoleEnum",
    "TimeOffStatusEnum",
    "BenefitStatusEnum",
    "QLETypeEnum",
    "TeamPtoCalendarStatusEnum",
    "Employee",
    "EmploymentDetails",
    "EmergencyContacts",
    "Compensation",
    "TeamDirectory",
    "EmployeeDocuments",
    "Department",
    "TimeOffRequest",
    "TimeOffBalances",
    "HolidayCalendar",
    "TeamPtoCalendar",
    "BenefitsEnrollment",
    "OrgChart",
    "TimeEntry",
    "TimeCorrectionRequest",
    "TrainingAssignments",
    "EmployeeCreateInput",
    "EmploymentDetailsCreateInput",
    "CompensationCreateInput",
    "EmergencyContactsCreateInput",
    "TeamDirectoryCreateInput",
    "EmployeeDocumentsCreateInput",
    "TimeOffBalancesCreateInput",
    "HolidayCalendarCreateInput",
    "TeamPtoCalendarCreateInput",
    "OrgChartCreateInput",
    "TrainingAssignmentsCreateInput",
    "DepartmentCreateInput",
    "TimeOffRequestCreateInput",
    "BenefitsEnrollmentCreateInput",
    "TimeEntryCreateInput",
    "TimeCorrectionRequestCreateInput",
    "EmployeeUpdateInput",
    "EmploymentDetailsUpdateInput",
    "CompensationUpdateInput",
    "EmergencyContactsUpdateInput",
    "TeamDirectoryUpdateInput",
    "EmployeeDocumentsUpdateInput",
    "TimeOffBalancesUpdateInput",
    "HolidayCalendarUpdateInput",
    "TeamPtoCalendarUpdateInput",
    "OrgChartUpdateInput",
    "TrainingAssignmentsUpdateInput",
    "DepartmentUpdateInput",
    "TimeOffRequestUpdateInput",
    "BenefitsEnrollmentUpdateInput",
    "TimeEntryUpdateInput",
    "TimeCorrectionRequestUpdateInput",
    "EmployeeFilter",
    "EmploymentDetailsFilter",
    "CompensationFilter",
    "EmergencyContactsFilter",
    "TeamDirectoryFilter",
    "EmployeeDocumentsFilter",
    "TimeOffBalancesFilter",
    "HolidayCalendarFilter",
    "TeamPtoCalendarFilter",
    "OrgChartFilter",
    "TrainingAssignmentsFilter",
    "DepartmentFilter",
    "TimeOffRequestFilter",
    "BenefitsEnrollmentFilter",
    "TimeEntryFilter",
    "TimeCorrectionRequestFilter",
]
