from __future__ import annotations
from typing import Optional, List
from pydantic import BaseModel, Field
from enum import Enum


class EmploymentStatus(str, Enum):
    ACTIVE = "Active"
    TERMINATED = "Terminated"
    ON_LEAVE = "On Leave"


class LeaveType(str, Enum):
    PTO = "PTO"
    SICK = "Sick"
    PARENTAL = "Parental"
    MEDICAL = "Medical"
    SABBATICAL = "Sabbatical"


class PTOStatus(str, Enum):
    PENDING = "Pending"
    APPROVED = "Approved"
    REJECTED = "Rejected"
    CANCELLED = "Cancelled"


class ReviewStatus(str, Enum):
    DRAFT = "Draft"
    SUBMITTED = "Submitted"
    COMPLETE = "Complete"


class EnrollmentStatus(str, Enum):
    ENROLLED = "Enrolled"
    COMPLETED = "Completed"
    CANCELLED = "Cancelled"
    WAITLISTED = "Waitlisted"


class StaffingStatus(str, Enum):
    ACTIVE = "Active"
    COMPLETED = "Completed"
    BETWEEN_PROJECTS = "Between Projects"


class JobTitle(str, Enum):
    ANALYST = "Analyst"
    CONSULTANT = "Consultant"
    MANAGER = "Manager"
    PARTNER = "Partner"



class Employee(BaseModel):
    employee_id: str = Field(..., description="Unique employee identifier.", examples=["EMP-00123"])
    email: str = Field(..., description="Work email address.", examples=["jane.doe@company.com"])
    first_name: str = Field(..., description="First name.", examples=["Jane"])
    last_name: str = Field(..., description="Last name.", examples=["Doe"])

    job_title: Optional[str] = Field(None, description="Job title.", examples=["Consultant"])
    department_id: Optional[str] = Field(None, description="Department ID.", examples=["DEPT-001"])
    employment_status: EmploymentStatus = Field(..., description="Employment status.", examples=["Active"])
    office: Optional[str] = Field(None, description="Office location.", examples=["New York"])

    hire_date: Optional[str] = Field(None, description="Hire date.", examples=["2022-04-15"])
    last_working_day: Optional[str] = Field(None, description="Last working day.", examples=["2024-01-10"])

    address: Optional[str] = Field(None, description="Street address.", examples=["5th Avenue"])
    city: Optional[str] = Field(None, description="City.", examples=["New York"])
    state: Optional[str] = Field(None, description="State.", examples=["NY"])
    postal_code: Optional[str] = Field(None, description="Postal code.", examples=["10001"])

    pto_balance_days: Optional[float] = Field(None, description="Available PTO balance in days.", examples=[12.5])
    pto_accrual_rate: Optional[float] = Field(None, description="PTO accrual rate.", examples=[1.25])

    emergency_contact_name: Optional[str] = Field(
        None, description="Emergency contact name.", examples=["John Doe"]
    )
    emergency_contact_phone: Optional[str] = Field(
        None, description="Emergency contact phone number.", examples=["+1-555-0123"]
    )
    visa_type: Optional[str] = Field(
        None, description="Employee visa type.", examples=["H1B"]
    )
    visa_expiration_date: Optional[str] = Field(
        None, description="Visa expiration date (YYYY-MM-DD).", examples=["2026-12-31"]
    )

    def get_id(self) -> str:
        return self.employee_id


class PtoRequest(BaseModel):
    """PTO and leave request."""

    pto_request_id: str = Field(..., description="Unique PTO request identifier.")
    employee_id: str = Field(..., description="Employee ID who submitted the request.")

    leave_type: LeaveType = Field(..., description="Type of leave requested.")
    pto_start_date: str = Field(..., description="Start date of PTO (ISO-8601).")
    pto_end_date: str = Field(..., description="End date of PTO (ISO-8601).")

    pto_status: PTOStatus = Field(..., description="Workflow status of PTO request.")

    hours: Optional[float] = Field(None, description="Total hours requested.")
    approver_employee_id: Optional[str] = Field(None, description="Approver employee ID.")
    approved_date: Optional[str] = Field(None, description="Approval timestamp (ISO-8601).")
    created_at: Optional[str] = Field(None, description="Creation timestamp (ISO-8601).")

    def get_id(self) -> str:
        return self.pto_request_id



class TimeEntry(BaseModel):
    """Time entry record for billing and tracking."""

    entry_id: str = Field(..., description="Unique time entry identifier.")
    employee_id: str = Field(..., description="Employee ID who logged the time.")
    date: str = Field(..., description="Date of the work (ISO-8601).")
    hours: float = Field(..., description="Hours worked.")
    project_code: str = Field(..., description="Project code for billing allocation.")

    def get_id(self) -> str:
        return self.entry_id


class PerformanceReview(BaseModel):
    """Performance review record."""

    review_id: str = Field(..., description="Unique review identifier.")
    employee_id: str = Field(..., description="Reviewee employee ID.")
    reviewer_id: str = Field(..., description="Reviewer employee ID.")
    review_status: ReviewStatus = Field(..., description="Status of the review workflow.")

    review_content: Optional[str] = Field(None, description="Full review text content.")
    review_cycle: Optional[str] = Field(None, description="Review cycle identifier (e.g., 2025-Q4).")
    last_saved_at: Optional[str] = Field(None, description="Timestamp of last save.")
    review_period: Optional[str] = Field(None, description="Performance period reviewed.")

    def get_id(self) -> str:
        return self.review_id



class TrainingEnrollment(BaseModel):
    """Training enrollment record."""

    enrollment_id: str = Field(..., description="Unique enrollment identifier.")
    employee_id: str = Field(..., description="Employee ID.")
    course_id: str = Field(..., description="Course identifier.")
    course_name: Optional[str] = Field(None, description="Course title.")
    scheduled_date: str = Field(..., description="Scheduled course date (ISO-8601).")
    enrollment_status: EnrollmentStatus = Field(..., description="Enrollment status.")
    instructor: Optional[str] = Field(None, description="Instructor name.")
    participant_teams_ids: Optional[List[str]] = Field(
        None, description="Team IDs participating in this training."
    )
    capacity: Optional[int] = Field(None, description="Maximum course capacity.")
    industry_focus: Optional[str] = Field(None, description="Industry focus of the training.")
    cancellation_reason: Optional[str] = Field(
        None, description="Reason for cancellation, required if enrollment_status='Cancelled'."
    )

    def get_id(self) -> str:
        return self.enrollment_id



class StaffingAssignment(BaseModel):
    """Dynamic project staffing assignment with Partner override authority."""

    staffing_id: str = Field(..., description="Unique staffing assignment ID.")
    employee_id: str = Field(..., description="Employee assigned to project.")
    job_title: JobTitle = Field(..., description="Employee job title at assignment time.")

    project_code: Optional[str] = Field(None, description="Project code, null when unstaffed.")
    project_partner_id: Optional[str] = Field(
        None, description="Project Partner ID with ultimate override authority."
    )
    project_supervisor_employee_id: Optional[str] = Field(
        None,
        description="Project supervisor: Manager for Analysts/Consultants, Partner for Managers."
    )
    hr_staffing_manager_employee_id: Optional[str] = Field(
        None, description="HR staffing manager for employees between projects."
    )

    staffing_status: StaffingStatus = Field(..., description="Current staffing status.")

    def get_id(self) -> str:
        return self.staffing_id
