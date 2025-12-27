import pytest
from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.internal_retail.servicenow.models import (
    Incident,
    Case,
    SysUser,
    CoreCompany,
    SysUserGroup,
    KbKnowledge,
    Label,
    LabelEntry,
)


@pytest.fixture(scope="function")
def real_db():
    """Prepare an in-memory DB with mock ServiceNow data."""
    db = InMemoryDatabase()
    db._store = {}

    # Create test users
    users = [
        SysUser(
            sys_id="a8f98bb0eb32010045e1a5115206fecb",
            user_name="john.doe",
            email="john.doe@example.com",
            first_name="John",
            last_name="Doe",
            name="John Doe",
            company="81ffd7d70a0a0b6400a0c1e8272dcb80",
            phone="+1-555-0100",
            active=True,
            u_role_type="employee",
        ),
        SysUser(
            sys_id="b8f98bb0eb32010045e1a5115206fecc",
            user_name="jane.smith",
            email="jane.smith@example.com",
            first_name="Jane",
            last_name="Smith",
            name="Jane Smith",
            company="81ffd7d70a0a0b6400a0c1e8272dcb80",
            phone="+1-555-0101",
            active=True,
            u_role_type="customer",
        ),
    ]

    # Create test companies
    companies = [
        CoreCompany(
            sys_id="81ffd7d70a0a0b6400a0c1e8272dcb80",
            name="Acme Corporation",
            account_number="ACC-001",
            u_external=False,
        ),
    ]

    # Create test groups
    groups = [
        SysUserGroup(
            sys_id="287ebd7da9fe198100f92cc8d1d2154e",
            name="Service Desk",
            description="IT Service Desk Team",
        ),
    ]

    # Create test incidents
    incidents = [
        Incident(
            sys_id="46f09e8a2ff72110dcbcf13c2799b694",
            number="INC0001001",
            short_description="VPN connection failure",
            description="Cannot connect to VPN from home office",
            caller_id="a8f98bb0eb32010045e1a5115206fecb",
            opened_by="a8f98bb0eb32010045e1a5115206fecb",
            opened_at="2025-11-25T10:30:00Z",
            state=1,
            impact=2,
            urgency=2,
            priority=3,
            category="network",
        ),
    ]

    # Create test cases
    cases = [
        Case(
            sys_id="56f09e8a2ff72110dcbcf13c2799b695",
            number="CS0001001",
            short_description="Billing discrepancy",
            description="Customer was charged twice",
            contact="b8f98bb0eb32010045e1a5115206fecc",
            account="81ffd7d70a0a0b6400a0c1e8272dcb80",
            opened_by="a8f98bb0eb32010045e1a5115206fecb",
            opened_at="2025-11-25T11:00:00Z",
            state=1,
            priority=3,
            category="billing",
        ),
    ]

    # Create test KB articles
    kb_articles = [
        KbKnowledge(
            sys_id="kb_001",
            number="KB0012345",
            short_description="Troubleshooting VPN connection issues",
            text="<p>If your VPN fails to connect, first verify your Wi-Fi connection...</p>",
            knowledge_base="kb_base_001",
            kb_category="network/vpn",
            workflow_state="published",
        ),
    ]

    # Create test labels
    labels = [
        Label(
            sys_id="label_001",
            name="vip",
            viewable_by="everyone",
        ),
    ]

    # Create test label entries
    label_entries = [
        LabelEntry(
            sys_id="label_entry_001",
            label="label_001",
            table="incident",
            table_key="46f09e8a2ff72110dcbcf13c2799b694",
        ),
    ]

    db._store[Incident] = incidents
    db._store[Case] = cases
    db._store[SysUser] = users
    db._store[CoreCompany] = companies
    db._store[SysUserGroup] = groups
    db._store[KbKnowledge] = kb_articles
    db._store[Label] = labels
    db._store[LabelEntry] = label_entries

    db._stem_to_model_cls = {
        "incident": Incident,
        "sn_customerservice_case": Case,
        "sys_user": SysUser,
        "core_company": CoreCompany,
        "sys_user_group": SysUserGroup,
        "kb_knowledge": KbKnowledge,
        "label": Label,
        "label_entry": LabelEntry,
    }
    db._model_cls_to_stem = {
        Incident: "incident",
        Case: "sn_customerservice_case",
        SysUser: "sys_user",
        CoreCompany: "core_company",
        SysUserGroup: "sys_user_group",
        KbKnowledge: "kb_knowledge",
        Label: "label",
        LabelEntry: "label_entry",
    }
    return db
