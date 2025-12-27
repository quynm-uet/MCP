from thinkingbox.common import Judge, TestContext
import json

"""!
scenario: adhoc_test_case_scenario
"""


class ResultPresenter:
    """Helper class for structured test result output."""

    def record(self, key, value):
        """Record and immediately print a test result value."""
        json_str = json.dumps(value, ensure_ascii=False)
        print(f'<RESULTS key="{key}">{json_str}</RESULTS>')


def test_adhoc_test_case(x: TestContext, judge: Judge):
    """!
    query: |
        ${TEST_CASE_PROMPT}
    user_context: |
        ${TEST_CASE_USER_CONTEXT}
    """

    presenter = ResultPresenter()

    # Get rubric definitions from scenario
    rubrics_definitions = x.effects["toloka_proxy"].get("rubrics", {})

    # Evaluate rubrics using Judge FIRST (before any assertions)
    score_list = []
    rubric_results = {}
    threshold_met = True  # Default to True if no rubrics
    total_score = 0
    total_possible = 0

    if rubrics_definitions:
        agent_response = x.response

        for rubric_id, rubric_config in rubrics_definitions.items():
            criteria_text = rubric_config.get("criteria_text", "")
            reward = rubric_config.get("reward", 0)

            # Use Judge to evaluate the rubric
            score_result = judge.custom_rubric_score(
                message=agent_response,
                rubric=criteria_text,
                numerical_score=reward
            )

            score_list.append(score_result)
            rubric_results[rubric_id] = {
                "criteria_text": criteria_text,
                "score": score_result["score"],
                "total_score": score_result["total_score"]
            }

        # Check if threshold is met
        threshold_met = judge.numerical_threshold(score_list)

        total_score = sum(item["score"] for item in score_list)
        total_possible = sum(item["total_score"] for item in score_list if item["total_score"] > 0)

        # Record overall rubric results
        presenter.record("rubrics", {
            "results": rubric_results,
            "total_score": total_score,
            "total_possible": total_possible,
            "threshold_met": threshold_met
        })

    # Validate database hash
    result_db_hash = x.effects["toloka_proxy"]["result_db_hash"]
    golden_db_hash = x.effects["toloka_proxy"]["golden_db_hash"]
    assert result_db_hash == golden_db_hash, \
        "Database hash after test execution does not match expected golden hash"

    # Assert rubrics threshold is met (if rubrics were defined)
    if rubrics_definitions:
        assert threshold_met, \
            f"Rubrics threshold not met: {total_score}/{total_possible} < 70%"
