"""Test that data generator tool names comply with OpenAI API limits."""

from mcp_core.data_generator import build_model_tools


def test_data_generator_tool_names_max_length(test_db_cache):
    """Verify that all data generator tool names are within OpenAI API limit of 64 characters."""
    # Get fresh databases and build tools
    real_db = test_db_cache.get_fresh_initialized_database()
    empty_db = test_db_cache.get_fresh_initialized_database()
    tools = build_model_tools(real_db, empty_db)
    
    # Print all tool names with their lengths
    print(f"\n{'='*70}")
    print(f"Data Generator Tools ({len(tools)} total)")
    print(f"{'='*70}")
    for name in sorted(tools.keys()):
        length = len(name)
        status = "✅" if length <= 64 else "❌"
        print(f"{status} {name:<60} {length} chars")
    print(f"{'='*70}\n")
    
    max_length = 64
    too_long = [(name, len(name)) for name in tools.keys() if len(name) > max_length]
    
    assert not too_long, (
        f"Found {len(too_long)} data generator tool(s) with names exceeding {max_length} characters:\n"
        + "\n".join(f"  - {name}: {length} chars" for name, length in too_long)
    )

