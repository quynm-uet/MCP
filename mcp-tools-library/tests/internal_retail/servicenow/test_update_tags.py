import pytest
from mcp_tools_library.internal_retail.servicenow.tools.update_tags import UpdateTags


@pytest.fixture
def tested_tool():
    return UpdateTags()


@pytest.mark.anyio
class TestUpdateTags:

    async def test_add_tags_to_incident(self, tested_tool, real_db):
        """Should add tags to an incident."""
        request = {
            "type": "incident",
            "id": {"number": "INC0001001"},
            "add": ["urgent", "network-issue"]
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "tags" in result
        assert isinstance(result["tags"], list)
        assert "urgent" in result["tags"]
        assert "network-issue" in result["tags"]

    async def test_add_tags_to_case(self, tested_tool, real_db):
        """Should add tags to a case."""
        request = {
            "type": "case",
            "id": {"number": "CS0001001"},
            "add": ["billing", "priority"]
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "tags" in result
        assert "billing" in result["tags"]
        assert "priority" in result["tags"]

    async def test_remove_tags_from_incident(self, tested_tool, real_db):
        """Should remove tags from an incident."""
        # First add some tags
        add_request = {
            "type": "incident",
            "id": {"number": "INC0001001"},
            "add": ["tag1", "tag2", "tag3"]
        }
        await tested_tool.run_with_validation(real_db, add_request)
        
        # Then remove one tag
        remove_request = {
            "type": "incident",
            "id": {"number": "INC0001001"},
            "remove": ["tag2"]
        }
        result = await tested_tool.run_with_validation(real_db, remove_request)
        
        assert "tags" in result
        assert "tag1" in result["tags"]
        assert "tag2" not in result["tags"]
        assert "tag3" in result["tags"]

    async def test_add_and_remove_tags_simultaneously(self, tested_tool, real_db):
        """Should add and remove tags in the same request."""
        # First add initial tags
        init_request = {
            "type": "incident",
            "id": {"number": "INC0001001"},
            "add": ["old-tag", "keep-tag"]
        }
        await tested_tool.run_with_validation(real_db, init_request)
        
        # Add new tag and remove old tag
        request = {
            "type": "incident",
            "id": {"number": "INC0001001"},
            "add": ["new-tag"],
            "remove": ["old-tag"]
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "tags" in result
        assert "new-tag" in result["tags"]
        assert "old-tag" not in result["tags"]
        assert "keep-tag" in result["tags"]

    async def test_add_existing_tag(self, tested_tool, real_db):
        """Should not duplicate tags when adding existing tag."""
        # Add tag first time
        request1 = {
            "type": "incident",
            "id": {"number": "INC0001001"},
            "add": ["duplicate-tag"]
        }
        result1 = await tested_tool.run_with_validation(real_db, request1)
        initial_count = result1["tags"].count("duplicate-tag")
        
        # Try to add same tag again
        request2 = {
            "type": "incident",
            "id": {"number": "INC0001001"},
            "add": ["duplicate-tag"]
        }
        result2 = await tested_tool.run_with_validation(real_db, request2)
        final_count = result2["tags"].count("duplicate-tag")
        
        assert initial_count == 1
        assert final_count == 1

    async def test_remove_nonexistent_tag(self, tested_tool, real_db):
        """Should handle removing a tag that doesn't exist."""
        request = {
            "type": "incident",
            "id": {"number": "INC0001001"},
            "remove": ["nonexistent-tag"]
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "tags" in result
        assert "nonexistent-tag" not in result["tags"]

    async def test_tags_sorted(self, tested_tool, real_db):
        """Should return tags in sorted order."""
        request = {
            "type": "incident",
            "id": {"number": "INC0001001"},
            "add": ["zebra", "alpha", "beta"]
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "tags" in result
        tags = result["tags"]
        assert tags == sorted(tags)

    async def test_update_tags_by_sys_id(self, tested_tool, real_db):
        """Should update tags using sys_id."""
        request = {
            "type": "incident",
            "id": {"sys_id": "46f09e8a2ff72110dcbcf13c2799b694"},
            "add": ["sys-id-tag"]
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "tags" in result
        assert "sys-id-tag" in result["tags"]

    async def test_create_new_label_when_needed(self, tested_tool, real_db):
        """Should create new label if it doesn't exist."""
        request = {
            "type": "incident",
            "id": {"number": "INC0001001"},
            "add": ["brand-new-tag"]
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "tags" in result
        assert "brand-new-tag" in result["tags"]
