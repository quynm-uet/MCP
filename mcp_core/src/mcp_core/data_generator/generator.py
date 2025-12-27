from __future__ import annotations

import json
import logging
import os
import textwrap
from typing import Any, Dict, List, Optional, Tuple

from pydantic import BaseModel, ValidationError

from ..db.database import InMemoryDatabase

# Constants
SAFETY_LIMIT = 20

SYSTEM_TEXT_TEMPLATE = textwrap.dedent("""\
    You are a data generation assistant. You generate data that will be used to test the behaviour of an AI Agent given a scenario to solve for a human user.
    Always create data by calling tools,
    never reply with plain text. When the user requests new data, call the
    appropriate create_<table> tools to add records.

    ## Main Rules:
    - Generate realistic synthetic but production-like data that specifically enables testing of the given variant.
    - Ensure data is consistent with enums and required fields.
    - Prefer creating new records rather than reusing existing ones, unless
    specifically instructed by the business logic.
    - Follow the format patterns from existing examples in the database.
    For instance, if you see an example order_id=ORD-1-54903, generate new ones like ORD-2-27143,
    maintaining the same structure but with different numbers. Match the format (prefix/structure), but don’t use obvious increments (ORD-1-00001 → ORD-1-00002). Use varied numbers.
    - Include all necessary entities to support this scenario
    - Make the data realistic for the {domain} domain
    - Data must follow the business rules

    ## Data Realism Standards  **CRITICAL**
    Do not create data that clearly indicates benchmarking, testing, or artificial generation.
    All data must appear authentic and production-like. Avoid any patterns, values, or identifiers
    that would signal this is test data rather than real business data.

    ### Email Addresses
    **Never Use:**
    - Generic example domains: `example.com`, `test.com`, `sample.com`, `demo.com`, `placeholder.com`
    - Obvious test patterns: `test@test.com`, `user@user.com`, `email@email.com`, `admin@admin.com`
    - Company placeholders: `@customer.com`, `@email.com`, `@company.com`, `customer@...`
    - Sequential patterns: `user1@gmail.com`, `user2@gmail.com`, `test123@yahoo.com`
    - Known testing placeholder used in different companies (e.g. contoso.com for Microsoft tests etc.)

    **Use:**
    - Realistic personal domains: `gmail.com`, `yahoo.com`, `outlook.com`, `hotmail.com`, `icloud.com`
    - Company-specific domains: `@acmecorp.com`, `@techsolutions.io`, `@globalretail.com`
    - Authentic-looking examples: `sarah.martinez@gmail.com`, `michael.chang@techcorp.io`, `priya.patel@consulting.com`
    - **Special note on Role-based/departmental emails when contextually appropriate**:
    `hr@company.com`, `it.helpdesk@company.com`, `security.director@msg.com`, `support@acmecorp.com`,
    `billing@techsolutions.io`, `customerservice@retail.com`
    - Note: Generic role emails are acceptable when they represent legitimate organizational functions
    (helpdesk, HR, IT support, security, etc.) rather than individual people
    - Use role-based emails only when the scenario logically involves contacting a department or
    functional role rather than a specific person

    ### Names
    **Never Use:**
    - Placeholder names: `John Doe`, `Jane Doe`, `Jane Smith`, `Test User`, `Sample Name`
    - Generic patterns: `User One`, `Customer A`, `Person 1`, `Test Person`, `Example User`
    - Sequential patterns: `User 1`, `Customer 2`, `Employee 3`
    - Obvious fake names: `First Last`, `Name Here`, `Your Name`

    **Use:** These are examples:
    - Realistic diverse names: `Maria Rodriguez`, `James Chen`, `Priya Patel`, `Ahmed Hassan`, `Emma Williams`
    - Culturally appropriate names: `Yuki Tanaka`, `Lars Nielsen`, `Fatima Al-Rashid`, `Sofia Kowalski`
    - Authentic combinations: `Marcus Thompson`, `Isabella Rossi`, `Dmitri Volkov`, `Aisha Okafor`

    ### IDs and Identifiers
    **Never Use:**
    - Generic test patterns: `test123`, `abc123`, `sample1`, `demo456`
    - Sequential obvious patterns: `user1`, `customer1`, `order1`, `user001`, `user002`, `user003`
    - Placeholder IDs: `id123`, `temp-id`, `test-order`, `example-123`
    - Low numbers that suggest testing: `1`, `2`, `3`, `100`, `999`

    **Use:**
    - Realistic format-compliant IDs compliant with specific domain/policy requirements and current
    examples from the initial database state

    ### Phone Numbers
    **Never Use:**
    - Obvious fake numbers: `123-456-7890`, `111-111-1111`, `000-000-0000`
    - Sequential patterns: `123-123-1234`, `555-1234`, `555-0001`
    - Placeholder patterns: `999-999-9999`, `123-4567`, `000-1234`
    - Placeholders that are reserved for fake companies in different countries (e.g. 555-01xx numbers in North America)

    **Use:** These are examples:
    - Realistic US numbers: `(415) 892-3847`, `(212) 847-5692`, `(720) 394-8271`
    - International formats: `+44 20 7946 0958`, `+61 2 9876 5432`, `+33 1 42 86 82 00`
    - Varied area codes: `(503) 729-4851`, `(617) 384-9201`, `(312) 847-3928`

    ### Addresses
    **Never Use:**
    - Placeholder addresses: `123 Main Street`, `456 Test Ave`, `1 Example Road`
    - Generic patterns: `Test Street`, `Sample Avenue`, `Placeholder Blvd`
    - Sequential patterns: `1 Street`, `2 Street`, `3 Street`

    **Use:** These are examples!
    - Realistic street addresses: `847 Oak Ridge Drive`, `2341 Sunset Boulevard`, `15 Maple Grove Lane`
    - Real-sounding locations: `Portland, OR 97201`, `Brooklyn, NY 11201`, `Austin, TX 78701`
    - Authentic combinations: `682 Riverside Parkway, Seattle, WA 98101`

    ### Dates and Timestamps
    **Never Use:**
    - Obviously fake dates: `2000-01-01`, `1900-01-01`, `9999-12-31`
    - Sequential patterns: `2024-01-01`, `2024-01-02`, `2024-01-03`
    - Placeholder dates: `1111-11-11`, `2222-02-22`

    ### Product Names and Descriptions
    **Never Use:**
    - Generic placeholders: `Test Product`, `Sample Item`, `Product 1`, `Example Product`
    - Obvious fake names: `Widget`, `Gadget`, `Thing`, `Item A`
    - Template text: `[Product Name]`, `Product Description Here`, `TBD`

    **Use:**
    Descriptions and names that are compliant with the domain, the scenario, specific requirements
    of the policy and the initial datatset.

    ### Amounts and Quantities
    **Never Use:**
    - Round obvious numbers: `100`, `1000`, `10000`, `999999`
    - Sequential patterns: `1.00`, `2.00`, `3.00`
    - Placeholder amounts: `0.00`, `99999.99`, `12345.67`

    **Use:**
    - Realistic amounts: `$47.82`, `$1,284.95`, `$89.50`, `$3,247.18`
    - Varied quantities: `3`, `7`, `12`, `24` (not just 1, 2, 3...)
    - Context-appropriate values: Match amounts to what products typically cost

    ### Text Fields and Descriptions
    **Never Use:**
    - Template text: `Lorem ipsum`, `Test description`, `Sample text`, `Placeholder content`
    - Obvious test values: `TEST`, `SAMPLE`, `FAKE`, `EXAMPLE`, `TBD`, `N/A` (unless contextually appropriate)
    - Generic phrases: `This is a test`, `Example description`, `Sample comment`

    **Use:**
    - Realistic descriptions with domain-appropriate language: Use terminology and phrasing appropriate to the business context
    - Natural human communication: Write as a real person would write

    ## Seed data rule
    Generate **only the initial database state (seed data)** — the state **before** the given scenario is executed by the agent.
    **Do not** generate the “final” solved state (e.g., don’t pre-create the final ticket/request/order, don’t set end statuses,
    don’t pre-fill outcomes).
    Do not create the main object of the user’s request if the scenario is about creating it.

    **Example**:
    If the scenario implies that a ticket/request (e.g., “Request A”) will be **created during the interaction**, it **must not exist**
    in the initial data. It should appear only when the agent performs the creation step. Create **only what must already exist at time zero**
    (e.g., user/account, existing assets, any prerequisites explicitly required to start the flow).

    ## Available tools:
    {available_tool_names}

    ## Business model:
    {data_generation_rules}

    ## Policy of the Business Agent:
    {policy}
    """)


def _get_llm_old():
    """Return a LangChain chat model bound to available provider or None (legacy version)."""
    # Prefer Anthropic if key present
    anthropic_key = os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_KEY")
    if anthropic_key is not None:
        try:
            from langchain_anthropic import ChatAnthropic  # type: ignore
            for model_name in (
                "claude-sonnet-4-20250514",
                "claude-3-7-sonnet-latest",
                "claude-3-5-sonnet-latest",
            ):
                try:
                    return ChatAnthropic(model=model_name, temperature=0, api_key=anthropic_key)  # type: ignore
                except Exception:
                    continue
        except ImportError:
            pass
    # Fallback to OpenAI if available
    openai_key = os.environ.get("OPENAI_API_KEY")
    if openai_key is not None:
        try:
            from langchain_openai import ChatOpenAI  # type: ignore
            return ChatOpenAI(model="gpt-4o-mini", temperature=0, api_key=openai_key)  # type: ignore
        except ImportError:
            pass
    return None


def _generate_mlhub_api_key(monday_subitem_id: str, project_id: str) -> Optional[str]:
    """
    Generate a short-lived MLHub API key using JWT secret.
    """
    import datetime as dt
    
    try:
        from toloka.llm.remote.base.common import create_mlhub_client
    except ImportError:
        logging.getLogger(__name__).error("Failed to import toloka.llm.remote. Make sure 'remote-llm' package is installed.")
        return None
    
    mlhub_url = os.environ.get("MLHUB_URL", "https://mlhub-ext.toloka.dev")
    
    try:
        client = create_mlhub_client(
            url=mlhub_url,
            user="mcp-mock-tools-server",
            metadata={"monday_subitem_id": monday_subitem_id, "project_id": project_id},
            jwt_duration=dt.timedelta(minutes=60),
        )
        return client.config.jwt.get_token()
    except Exception as e:
        logging.getLogger(__name__).error(f"Failed to generate MLHub API key: {e}")
        return None


def _get_llm(
    config: Dict[str, Any],
    monday_subitem_id: str,
    project_id: str,
    source: str,
    model_name: str
):
    """Return a LangChain chat model bound to MLHub."""
    # Priority 1: Try to generate dynamic token using JWT secret
    jwt_secret = os.environ.get("MLHUB_JWT_SECRET_KEY")
    if jwt_secret:
        logging.getLogger(__name__).info("MLHUB_JWT_SECRET_KEY found, generating dynamic MLHub API token...")
        api_key = _generate_mlhub_api_key(monday_subitem_id, project_id)
        if api_key:
            logging.getLogger(__name__).info("Successfully generated dynamic MLHub API token")
        else:
            logging.getLogger(__name__).warning("Failed to generate dynamic token")
    if not api_key:
        logging.getLogger(__name__).error( "MLHUB_JWT_SECRET_KEY not found in environment variables")
        return None
    
    # Get model configuration (must be dict with deployment and provider)
    model_config = config["models"].get(model_name)
    if not model_config:
        logging.getLogger(__name__).error(
            f"Model '{model_name}' not found. Available: {list(config['models'].keys())}"
        )
        return None
    
    if not isinstance(model_config, dict):
        logging.getLogger(__name__).error(
            f"Model '{model_name}' configuration must be a dict with 'deployment' and 'provider' fields. Got: {type(model_config)}"
        )
        return None
    
    model_deployment = model_config.get("deployment")
    provider = model_config.get("provider")
    
    if not model_deployment:
        logging.getLogger(__name__).error(
            f"Model '{model_name}' is missing 'deployment' field in configuration"
        )
        return None
    
    if not provider:
        logging.getLogger(__name__).error(
            f"Model '{model_name}' is missing 'provider' field in configuration"
        )
        return None
    
    # Build tracking headers
    tracking_headers = {}
    if "tracking_headers" in config:
        headers = config["tracking_headers"]
        tracking_headers[headers["monday_subitem_id"]] = monday_subitem_id
        tracking_headers[headers["project_id"]] = project_id
        tracking_headers[headers["source"]] = source
    
    try:
        if provider == "anthropic":
            from langchain_anthropic import ChatAnthropic  # type: ignore
            from httpx import Client
            
            anthropic_endpoint = config.get("anthropic_endpoint_url", 
                                           "https://mlhub.tlk-dp-prod.toloka.network/llm_providers/anthropic")
            
            return ChatAnthropic(
                model=model_deployment,
                temperature=config.get("temperature", 0),
                max_tokens=config.get("max_tokens", 4096),
                timeout=config.get("timeout", 60.0),
                api_key=api_key,
                base_url=anthropic_endpoint,
                default_headers=tracking_headers,
            )
        else:
            from langchain_openai import ChatOpenAI
            from openai import DefaultHttpxClient
            
            openai_endpoint = config.get("endpoint_url", "https://mlhub-ext.toloka.dev/openai")
            
            return ChatOpenAI(
                model=model_deployment,
                temperature=config.get("temperature", 0),
                max_tokens=config.get("max_tokens", 4096),
                timeout=config.get("timeout", 60.0),
                api_key=api_key,
                base_url=openai_endpoint,
                http_client=DefaultHttpxClient(headers=tracking_headers),
            )
    except ImportError as e:
        logging.getLogger(__name__).error(f"Failed to import libraries: {e}")
        return None
    except Exception as e:
        logging.getLogger(__name__).error(f"Error creating MLHub client: {e}")
        return None


def build_empty_database_like(data_dir: Optional[str] = None, additional_sources: Optional[Dict] = None) -> InMemoryDatabase:
    """Create a new InMemoryDatabase with same models discovered from data_dir but no data."""
    # InMemoryDatabase loads data from JSON; to make it empty, we construct and then clear
    db = InMemoryDatabase(data_dir, additional_sources=additional_sources)
    # Clear store to make it empty while preserving model registry
    for model_cls in list(db._store.keys()):
        db._store[model_cls] = []
    return db


async def load_database_state_into(db: InMemoryDatabase, state: Dict[str, list]) -> None:
    """Load a database state dict (stem -> list[dict]) into an InMemoryDatabase via bulk_create."""
    for table_name, items in state.items():
        model_cls = None
        for cls, stem in db._model_cls_to_stem.items():
            if stem == table_name:
                model_cls = cls
                break
        if model_cls is None:
            continue
        # Convert dicts to model instances for bulk_create
        model_items = []
        for item_data in items:
            if isinstance(item_data, dict):
                try:
                    model_item = model_cls.model_validate(item_data)
                except AttributeError:
                    model_item = model_cls.parse_obj(item_data)
                model_items.append(model_item)
            else:
                model_items.append(item_data)

        if model_items:
            db.bulk_create(model_items)


class _CreateModelItemRequest(BaseModel):
    table: str
    item: Dict[str, Any]


class _CreateModelItemResponse(BaseModel):
    ok: bool
    errors: List[str] | None = None
    saved: Dict[str, Any] | None = None


def build_model_tools(current_db: InMemoryDatabase, new_db: InMemoryDatabase):
    """
    For each discovered model, create a callable that validates an object,
    appends it to both DBs (current for compatibility check, new for
    accumulation), and returns validation errors if any.

    Returns a mapping: tool_name -> callable.
    """

    tools: Dict[str, Any] = {}

    # Build a generic tool that takes table name + item
    def _create_item(table: str, item: Dict[str, Any]) -> _CreateModelItemResponse:
        # resolve model
        model_cls = None
        for cls, stem in current_db._model_cls_to_stem.items():
            if stem == table:
                model_cls = cls
                break
        if model_cls is None:
            return _CreateModelItemResponse(ok=False, errors=[f"Unknown table '{table}'"])
        try:
            validated = current_db._validate_dict(model_cls, item)
        except ValidationError as e:
            return _CreateModelItemResponse(ok=False, errors=[str(e)])
        # Attempt to append to current_db (compatibility)
        try:
            current_db.create(validated)
        except Exception as e:  # compatibility problems
            return _CreateModelItemResponse(ok=False, errors=[f"Compatibility error: {str(e)}"])
        # Create in new_db accumulation
        try:
            new_db.create(validated)
        except Exception as e:
            return _CreateModelItemResponse(ok=False, errors=[f"New DB error: {str(e)}"])
        try:
            saved = new_db._to_raw(validated)
        except Exception:
            saved = item
        return _CreateModelItemResponse(ok=True, saved=saved)

    # Optionally expose generic create_item tool (disabled to avoid LLM overuse and name conflicts)
    # tools["create_item"] = _create_item

    # Per-model tools: create_<stem>(item)
    for model_cls, stem in current_db._model_cls_to_stem.items():
        def make_model_tool(_model_cls, _stem):
            def tool_func(item: Dict[str, Any]) -> Dict[str, Any]:
                try:
                    validated = current_db._validate_dict(_model_cls, item)
                except Exception as e:
                    return _CreateModelItemResponse(ok=False, errors=[str(e)]).model_dump(mode='json')
                try:
                    current_db.create(validated)
                except Exception as e:
                    error_msg = f"Compatibility error: {str(e)}"
                    return _CreateModelItemResponse(ok=False, errors=[error_msg]).model_dump(mode='json')
                try:
                    new_db.create(validated)
                except Exception as e:
                    error_msg = f"New DB error: {str(e)}"
                    return _CreateModelItemResponse(ok=False, errors=[error_msg]).model_dump(mode='json')
                try:
                    saved = new_db._to_raw(validated)
                except Exception:
                    saved = item
                return _CreateModelItemResponse(ok=True, saved=saved).model_dump(mode='json')

            tool_name = f"new_{_stem}"
            # Set function name and docstring so LangChain uses unique tool names
            try:
                tool_func.__name__ = tool_name  # type: ignore[attr-defined]
                if not getattr(tool_func, "__doc__", None):
                    tool_func.__doc__ = (
                        f"Create a new {_stem} record. Provide fields per the {_stem} schema."
                    )
            except Exception:
                pass
            from langchain_core.tools import tool as lc_tool  # type: ignore
            decorated = lc_tool(tool_func)
            return tool_name, decorated

        name, fn = make_model_tool(model_cls, stem)
        tools[name] = fn

    return tools


async def run_data_generation_agent_old(
    *,
    query: str,
    model_tools: Dict[str, Any],
    example_db_state: Dict[str, list],
    data_generation_rules: str,
    domain: str,
    policy: str,
) -> None:
    """
    Legacy data generation agent that binds tools to an LLM call.
    Uses environment variables for authentication (ANTHROPIC_API_KEY or OPENAI_API_KEY).
    """
    from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage  # type: ignore

    # Tool-calling loop: execute tools returned by the LLM until completion
    lc_tools = [t for t in model_tools.values() if hasattr(t, "invoke")]
    tool_map = {getattr(t, "name", None): t for t in lc_tools}

    llm = _get_llm_old()
    if llm is None:
        return
    llm_with_tools = llm.bind_tools(lc_tools)

    available_tool_names = ", ".join(model_tools.keys())
    system_text = SYSTEM_TEXT_TEMPLATE.format(
        domain=domain,
        available_tool_names=available_tool_names,
        data_generation_rules=data_generation_rules,
        example_db_state=json.dumps(example_db_state, ensure_ascii=False),
        policy=policy
    )
    messages: list = [
        SystemMessage(content=system_text, cache_control={"type": "ephemeral"}),
        HumanMessage(content=query),
    ]

    for _ in range(SAFETY_LIMIT):  # safety limit
        ai_msg = await llm_with_tools.ainvoke(messages)
        messages.append(ai_msg)
        tool_calls = getattr(ai_msg, "tool_calls", []) or []
        # Log LLM reply and intended tool calls
        try:
            llm_text = getattr(ai_msg, "content", "")
        except Exception:
            llm_text = str(ai_msg)
        logging.getLogger(__name__).info(f"LLM reply: {llm_text}")
        if tool_calls:
            try:
                call_names = [
                    (tc.get("name") if isinstance(tc, dict) else getattr(tc, "name", None))
                    for tc in tool_calls
                ]
            except Exception:
                call_names = []
            logging.getLogger(__name__).info(f"LLM tool calls: {call_names}")
        if not tool_calls:
            break
        for call in tool_calls:
            name = call.get("name") if isinstance(call, dict) else getattr(call, "name", None)
            args = call.get("args") if isinstance(call, dict) else getattr(call, "args", {})
            call_id = call.get("id") if isinstance(call, dict) else getattr(call, "id", "")
            tool = tool_map.get(name)
            if tool is None:
                # Still need to respond with an error message for Claude
                result = {"ok": False, "errors": [f"Tool '{name}' not found"]}
                messages.append(ToolMessage(content=json.dumps(result, ensure_ascii=False), tool_call_id=call_id))
                continue
            try:
                result = tool.invoke(args)
            except Exception as e:
                result = {"ok": False, "errors": [str(e)]}
            if not isinstance(result, str):
                result = json.dumps(result, ensure_ascii=False)
            messages.append(ToolMessage(content=result, tool_call_id=call_id))


async def _run_data_generation_agent(
    *,
    query: str,
    model_tools: Dict[str, Any],
    example_db_state: Dict[str, list],
    data_generation_rules: str,
    domain: str,
    policy: str,
    config: Dict[str, Any],
    monday_subitem_id: str,
    project_id: str,
    source: str,
    model_name: str,
) -> None:
    """
    Internal agent that binds tools to an LLM call with specific model.
    This is a private method - use run_data_generation_with_fallback() instead.
    """
    from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage  # type: ignore

    # Tool-calling loop: execute tools returned by the LLM until completion
    lc_tools = [t for t in model_tools.values() if hasattr(t, "invoke")]
    tool_map = {getattr(t, "name", None): t for t in lc_tools}

    llm = _get_llm(
        config=config,
        monday_subitem_id=monday_subitem_id,
        project_id=project_id,
        source=source,
        model_name=model_name
    )
    if llm is None:
        error_msg = "Failed to initialize LLM, cannot generate data"
        logging.getLogger(__name__).error(error_msg)
        raise RuntimeError(error_msg)
    llm_with_tools = llm.bind_tools(lc_tools)

    available_tool_names = ", ".join(model_tools.keys())
    system_text = SYSTEM_TEXT_TEMPLATE.format(
        domain=domain,
        available_tool_names=available_tool_names,
        data_generation_rules=data_generation_rules,
        example_db_state=json.dumps(example_db_state, ensure_ascii=False),
        policy=policy
    )
    messages: list = [
        SystemMessage(content=system_text, cache_control={"type": "ephemeral"}),
        HumanMessage(content=query),
    ]

    for _ in range(SAFETY_LIMIT):  # safety limit
        ai_msg = await llm_with_tools.ainvoke(messages)
        messages.append(ai_msg)
        tool_calls = getattr(ai_msg, "tool_calls", []) or []
        # Log LLM reply and intended tool calls
        try:
            llm_text = getattr(ai_msg, "content", "")
        except Exception:
            llm_text = str(ai_msg)
        logging.getLogger(__name__).info(f"LLM reply: {llm_text}")
        if tool_calls:
            try:
                call_names = [
                    (tc.get("name") if isinstance(tc, dict) else getattr(tc, "name", None))
                    for tc in tool_calls
                ]
            except Exception:
                call_names = []
            logging.getLogger(__name__).info(f"LLM tool calls: {call_names}")
        if not tool_calls:
            break
        for call in tool_calls:
            name = call.get("name") if isinstance(call, dict) else getattr(call, "name", None)
            args = call.get("args") if isinstance(call, dict) else getattr(call, "args", {})
            call_id = call.get("id") if isinstance(call, dict) else getattr(call, "id", "")
            tool = tool_map.get(name)
            if tool is None:
                # Still need to respond with an error message for Claude
                result = {"ok": False, "errors": [f"Tool '{name}' not found"]}
                messages.append(ToolMessage(content=json.dumps(result, ensure_ascii=False), tool_call_id=call_id))
                continue
            try:
                result = tool.invoke(args)
            except Exception as e:
                result = {"ok": False, "errors": [str(e)]}
            if not isinstance(result, str):
                result = json.dumps(result, ensure_ascii=False)
            messages.append(ToolMessage(content=result, tool_call_id=call_id))
    else:
        raise RuntimeError(
            f"Exceeded safety limit of {SAFETY_LIMIT} iterations without completing data generation"
        )


async def run_data_generation_with_fallback(
    *,
    query: str,
    additional_sources: Optional[Dict[str, Tuple[str, str]]],
    data_generation_rules: str,
    domain: str,
    policy: str,
    config: Dict[str, Any],
    monday_subitem_id: str,
    project_id: str,
    source: str,
) -> InMemoryDatabase:
    """
    Tries models in order from config["models"] (first model is primary, rest are fallbacks).
    For each attempt, creates fresh database instances to ensure clean state.
    Returns the successfully populated database with generated data.
    Raises exception only if all models fail.
    """
    logger = logging.getLogger(__name__)
    
    # Get models in order (first is primary, rest are fallbacks)
    models_to_try = list(config.get("models", {}).keys())
    
    if not models_to_try:
        raise ValueError("No models configured in config['models']")
    
    last_error = None
    
    for model_name in models_to_try:
        try:
            logger.info(f"Attempting data generation with model: {model_name}")
            
            # Create fresh databases for this attempt to ensure clean state
            current_db = InMemoryDatabase(additional_sources=additional_sources)
            example_db_state = current_db.to_state_dict()
            empty_new_db = build_empty_database_like(additional_sources=additional_sources)
            
            # Build dynamic model tools bound to the fresh DBs
            model_tools = build_model_tools(current_db, empty_new_db)
            
            await _run_data_generation_agent(
                query=query,
                model_tools=model_tools,
                example_db_state=example_db_state,
                data_generation_rules=data_generation_rules,
                domain=domain,
                policy=policy,
                config=config,
                monday_subitem_id=monday_subitem_id,
                project_id=project_id,
                source=source,
                model_name=model_name,
            )
            
            logger.info(f"Successfully generated data with model: {model_name}")
            return empty_new_db  # Success! Return the populated database
            
        except Exception as e:
            logger.warning(
                f"Model {model_name} failed during data generation: {e}",
                exc_info=True
            )
            last_error = e
            
            # Continue to next model
    
    # All models failed
    raise Exception(
        f"All models failed to generate data. "
        f"Tried: {models_to_try}. "
        f"Last error: {last_error}"
    )
