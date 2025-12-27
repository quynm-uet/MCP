"""Unit tests for fuzzy address matching functionality"""

import pytest
import sys
import os

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from utils import fuzzy_address_match


class TestFuzzyAddressMatch:
    """Test suite for fuzzy address matching"""

    def test_exact_match(self):
        """Test that exact matches return quality score of 1.0"""
        address1 = "123 Industrial Way, Boston, MA"
        address2 = "123 Industrial Way, Boston, MA"
        assert fuzzy_address_match(address1, address2) == 1.0

    def test_fuzzy_match_with_company_name(self):
        """Test the main use case: address with and without company name"""
        address1 = "123 Industrial Way, Boston, MA"
        address2 = "ACME Manufacturing, 123 Industrial Way, Boston, MA"
        quality1 = fuzzy_address_match(address1, address2)
        quality2 = fuzzy_address_match(address2, address1)
        assert quality1 == 1.0  # All words from address1 are in address2
        assert quality2 == 1.0  # All words from address2 are in address1

    def test_fuzzy_match_case_insensitive(self):
        """Test that matching is case insensitive"""
        address1 = "123 industrial way, boston, ma"
        address2 = "ACME Manufacturing, 123 INDUSTRIAL WAY, BOSTON, MA"
        assert fuzzy_address_match(address1, address2) == 1.0

    def test_fuzzy_match_with_punctuation(self):
        """Test that punctuation is handled correctly"""
        address1 = "123 Industrial Way Boston MA"
        address2 = "ACME Manufacturing, 123 Industrial Way, Boston, MA"
        assert fuzzy_address_match(address1, address2) == 1.0

    def test_no_match_different_addresses(self):
        """Test that completely different addresses return quality score of 0.0"""
        address1 = "123 Main Street, New York, NY"
        address2 = "456 Oak Avenue, Los Angeles, CA"
        assert fuzzy_address_match(address1, address2) == 0.0

    def test_partial_match_below_threshold(self):
        """Test that addresses with insufficient overlap return low quality scores"""
        address1 = "123 Industrial Way, Boston, MA"
        address2 = "456 Commercial Drive, Chicago, IL"
        quality = fuzzy_address_match(address1, address2)
        assert quality == 0.0  # No meaningful word overlap

    def test_empty_addresses(self):
        """Test handling of empty or None addresses"""
        assert fuzzy_address_match("", "") == 1.0
        assert fuzzy_address_match(None, None) == 1.0
        assert fuzzy_address_match("123 Main St", "") == 0.0
        assert fuzzy_address_match("", "123 Main St") == 0.0
        assert fuzzy_address_match("123 Main St", None) == 0.0
        assert fuzzy_address_match(None, "123 Main St") == 0.0

    def test_stop_words_filtered(self):
        """Test that common stop words are properly filtered"""
        address1 = "123 Industrial Way Boston MA"
        address2 = "Manufacturing at 123 Industrial Way in Boston MA"
        # Should have high quality because the meaningful words (123, Industrial, Boston, MA) overlap
        quality = fuzzy_address_match(address1, address2)
        assert quality == 1.0

    def test_quality_scores_for_partial_matches(self):
        """Test that partial matches return appropriate quality scores"""
        address1 = "123 Industrial Way Boston"
        address2 = "123 Oak Street Chicago"  # Only "123" matches out of 3 meaningful words each
        
        # After filtering stop words:
        # address1: {123, industrial, boston} (3 words)
        # address2: {123, oak, chicago} (3 words)
        # Intersection: {123} = 1 word
        # Overlap ratio: 1/3 = 0.33...
        
        quality = fuzzy_address_match(address1, address2)
        assert abs(quality - (1/3)) < 0.01  # Approximately 0.33

    def test_real_world_examples(self):
        """Test real-world address examples from test cases"""
        # Examples from actual test cases
        address_pairs = [
            ("ACME Manufacturing, 123 Industrial Way, Boston, MA", 
             "123 Industrial Way, Boston, MA"),
            ("ACME Manufacturing, 8424 Acme Rd, Cincinnati, OH 45231",
             "8424 Acme Rd, Cincinnati, OH 45231"),
            ("ACME Manufacturing European Facility, 12 Rue des Industries, Paris, France",
             "12 Rue des Industries, Paris, France"),
            ("ACME Manufacturing Plant 4, 1445 Bayside Industrial Rd, Bay Area, CA",
             "1445 Bayside Industrial Rd, Bay Area, CA")
        ]
        
        for addr1, addr2 in address_pairs:
            quality1 = fuzzy_address_match(addr1, addr2)
            quality2 = fuzzy_address_match(addr2, addr1)
            assert quality1 == 1.0
            assert quality2 == 1.0

    def test_quality_score_ranges(self):
        """Test that quality scores are in valid range [0.0, 1.0]"""
        test_cases = [
            ("123 Main St", "123 Main St"),  # Perfect match
            ("123 Main St", "456 Oak Ave"),  # No match
            ("123 Main St", "123 Oak St"),   # Partial match
            ("", ""),                        # Empty match
            ("123 Main St", ""),             # One empty
        ]
        
        for addr1, addr2 in test_cases:
            quality = fuzzy_address_match(addr1, addr2)
            assert 0.0 <= quality <= 1.0, f"Quality score {quality} out of range for '{addr1}' vs '{addr2}'" 