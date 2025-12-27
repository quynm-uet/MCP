"""Models for Avature ATS tools."""

from enum import Enum
from typing import List, Optional, ClassVar
from pydantic import BaseModel, Field


# Enums from database schema
class CurrentStage(str, Enum):
    """Current stage in recruitment pipeline."""
    APPLIED = "Applied"
    PHONE_SCREEN = "Phone Screen"
    TECHNICAL_INTERVIEW = "Technical Interview"
    MANAGER_INTERVIEW = "Manager Interview"
    PARTNER_INTERVIEW = "Partner Interview"
    OFFER_EXTENDED = "Offer Extended"
    OFFER_ACCEPTED = "Offer Accepted"
    OFFER_DECLINED = "Offer Declined"
    REJECTED = "Rejected"
    WITHDRAWN = "Withdrawn"


class RequisitionStatus(str, Enum):
    """Job requisition status."""
    OPEN = "Open"
    ON_HOLD = "On Hold"
    FILLED = "Filled"
    CANCELLED = "Cancelled"


class EmploymentType(str, Enum):
    """Employment type for position."""
    FULL_TIME = "Full-Time"
    PART_TIME = "Part-Time"
    CONTRACTOR = "Contractor"
    INTERN = "Intern"


# Database models
class Candidate(BaseModel):
    """Candidate record model."""
    
    table_name: ClassVar[str] = "candidates"
    
    candidate_id: str = Field(..., description="Unique candidate identifier")
    first_name: str = Field(..., description="Candidate first name")
    last_name: str = Field(..., description="Candidate last name")
    requisition_id: Optional[str] = Field(None, description="Job requisition ID")
    current_stage: Optional[CurrentStage] = Field(None, description="Current stage in recruitment pipeline")
    assigned_recruiter_employee_id: Optional[str] = Field(None, description="Assigned recruiter employee ID")
    hiring_manager_employee_id: Optional[str] = Field(None, description="Hiring manager employee ID")
    offer_extended_date: Optional[str] = Field(None, description="Date when offer was extended (ISO-8601)")
    confirmed_start_date: Optional[str] = Field(None, description="Confirmed start date for accepted offers (ISO-8601)")
    stage_updated_at: Optional[str] = Field(None, description="Timestamp when current_stage was last updated (ISO-8601)")
    days_in_current_stage: Optional[int] = Field(None, description="Number of days in current stage")
    escalation_flag: Optional[bool] = Field(None, description="Whether candidate requires escalation")
    escalation_reason: Optional[str] = Field(None, description="Reason for escalation")
    days_overdue: Optional[int] = Field(None, description="Number of days overdue based on SLA targets")
    referrer_employee_id: Optional[str] = Field(None, description="Employee ID of internal referrer")
    
    def get_id(self) -> str:
        """Return the unique identifier for this candidate."""
        return self.candidate_id


class CandidatePersonalInfo(BaseModel):
    """Candidate personal contact information model."""
    
    table_name: ClassVar[str] = "candidatepersonalinfo"
    
    candidate_id: str = Field(..., description="Reference to Candidates.candidate_id")
    email: Optional[str] = Field(None, description="Candidate email address")
    phone: Optional[str] = Field(None, description="Candidate phone number")
    current_address: Optional[str] = Field(None, description="Street address")
    address_city: Optional[str] = Field(None, description="City")
    address_state: Optional[str] = Field(None, description="State or province")
    address_zip: Optional[str] = Field(None, description="Postal/ZIP code")
    address_updated_at: Optional[str] = Field(None, description="Timestamp when address was last updated (ISO-8601)")
    
    def get_id(self) -> str:
        """Return the unique identifier for this personal info record."""
        return self.candidate_id


class JobRequisition(BaseModel):
    """Job requisition record model."""
    
    table_name: ClassVar[str] = "jobrequisitions"
    
    requisition_id: str = Field(..., description="Unique job requisition identifier")
    job_title: str = Field(..., description="Job title for the position")
    department_id: Optional[str] = Field(None, description="Department ID")
    status: RequisitionStatus = Field(..., description="Current requisition status")
    hiring_manager_employee_id: Optional[str] = Field(None, description="Hiring manager employee ID")
    office_location: Optional[str] = Field(None, description="Primary office location")
    base_salary: Optional[float] = Field(None, description="Base salary range or amount")
    target_bonus: Optional[float] = Field(None, description="Target bonus percentage or amount")
    benefits_package: Optional[str] = Field(None, description="Description of benefits package")
    target_start_date: Optional[str] = Field(None, description="Target start date for new hire (ISO-8601)")
    business_justification: Optional[str] = Field(None, description="Business justification for hiring")
    employment_type: Optional[EmploymentType] = Field(None, description="Employment type")
    
    def get_id(self) -> str:
        """Return the unique identifier for this requisition."""
        return self.requisition_id


__all__ = [
    "CurrentStage",
    "RequisitionStatus",
    "EmploymentType",
    "Candidate",
    "CandidatePersonalInfo",
    "JobRequisition",
]
