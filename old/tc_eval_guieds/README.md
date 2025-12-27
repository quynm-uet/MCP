# Transcript Evaluation Guidelines

This directory contains guidelines and examples for evaluating agent interaction transcripts.

## Overview

When analyzing test case execution transcripts, evaluators should create markdown evaluation reports alongside the test case files.

## File Naming Convention

For each test case transcript analyzed, create an evaluation report with the following naming pattern:
- Test case: `TC-XXX.json`
- Transcript: `TC-XXX-transcript.txt` or `TC-XXX-trascript.txt`
- **Evaluation Report: `TC-XXX-evaluation-report.md`** (create this file in the same directory)

## Example

Given these files in `external_teleco_agent/test_cases/`:
- `TC-001.json` (test case definition)
- `TC-001-trascript.txt` (execution transcript)

You should create:
- `TC-001-evaluation-report.md` (evaluation report)

## Guidelines

1. **Read the Guidelines**: Start by reading the evaluation guidelines in this directory:
   - `transcript_evaluation_guideline.md` - Complete evaluation framework
   - `transcript_evaluation_usage_guide.md` - How to use the guidelines
   - `example_transcript_evaluation_report.md` - Example report format

2. **Analyze the Transcript**: Compare the transcript against the test case's golden path

3. **Create the Report**: Generate a markdown report following the template structure

4. **Save in Same Directory**: Place the evaluation report in the same directory as the test case files

## Report Structure

The evaluation report should include:
- Metadata (transcript ID, test case, date, evaluator)
- Executive Summary
- Validity Assessment
- Performance Analysis
- Recommendations (prioritized)
- Implementation Plan
- Validation Requirements

See `example_transcript_evaluation_report.md` for a complete example.