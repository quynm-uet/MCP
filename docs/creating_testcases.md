# Creating Testcases Documentation

## Overview

This document describes the complete process for creating testcases using the a9s interface with backend validation and data generation capabilities. The process involves collaboration between experts, the a9s interface, backend services, and the data generator agent to create comprehensive and validated test scenarios.

## Testcase Development Process

### Process Flow

The testcase creation process follows a structured workflow involving multiple components and validation steps:

```mermaid
sequenceDiagram
    participant X as Expert
    participant A as a9s Interface
    participant B as Backend
    participant D as data_generator_agent

    X->>A: Opens testcase creation page
    A->>B: /init_tmp_conversation
    B->>A: Database state
    A->>X: Shows database state and testcase idea

    X->>A: Describes required data
    A->>D: data_query
    Note over D: Uses data_query +<br/>business_rules from pipeline 1
    D->>A: data_patch

    A->>B: /apply_data_patch (new data)
    B->>A: Validation error report
    Note over A,B: Should be no errors since<br/>data_generator_agent validates

    loop Data Editing & Validation
        X->>A: Edits data
        A->>B: /apply_data_patch
        B->>A: Validation results
    end

    X->>A: Edits golden_set
    A->>B: /apply_testcase (data_patch + golden_set)
    B->>A: Results with errors + DB state

    opt If needed
        A->>B: /init_tmp_conversation
        B->>A: Original state
    end

    X->>A: Finalize testcase
    A->>B: /save_testcase
    B->>A: Saved confirmation
    Note over B: Validates and saves<br/>to testcase database

    Note over X,D: After pipeline 3 completion:<br/>All testcases exported to repository
```

### Detailed Step-by-Step Process

#### 1. Initialization Phase
- **Expert (X)** opens the testcase creation page in the a9s interface
- **a9s** initiates state creation by calling `/init_tmp_conversation` on the backend
- **Backend** returns the current database state
- **Expert** reviews the database state and formulates the testcase idea

#### 2. Data Generation Phase
- **Expert** describes the data requirements for the testcase
- **a9s** sends a `data_query` to the `data_generator_agent`
- **data_generator_agent** processes the query using:
  - The provided `data_query`
  - `business_rules` (provided from pipeline 1)
- **data_generator_agent** returns a `data_patch` to a9s

#### 3. Data Validation and Application
- **a9s** calls the backend endpoint `/apply_data_patch` with the new data
- **Backend** validates the data and returns an error report
- *Note: There should be no errors at this stage since the data_generator_agent should have pre-validated the data*

#### 4. Iterative Data Refinement
- **Expert** can edit the data as needed
- After each edit, **a9s** validates the changes using `/apply_data_patch`
- **Backend** returns validation results for each iteration
- This loop continues until the expert is satisfied with the data

#### 5. Golden Set Configuration
- **Expert** edits the `golden_set` (expected outcomes)
- **a9s** calls the backend `/apply_testcase` endpoint with:
  - The finalized `data_patch`
  - The configured `golden_set`
- **Backend** returns results including:
  - Any errors found
  - Current database state

#### 6. State Management (Optional)
- If needed, **a9s** can call `/init_tmp_conversation` to retrieve the original state
- This allows for comparison or reset operations

#### 7. Testcase Finalization
- **Expert** finalizes the testcase
- **a9s** calls `/save_testcase` on the backend
- **Backend**:
  - Validates the complete testcase
  - Saves it to the testcase database
  - Returns confirmation

#### 8. Repository Export
- After pipeline 3 completion, all testcases are exported from the database to the repository

## Testcase Structure

A complete testcase consists of three main components:

### 1. User Instruction
- The natural language instruction that describes what the user wants to accomplish
- This represents the actual user query that will be tested against the agent
- Should be clear, specific, and representative of real user scenarios

### 2. Golden Set
- The expected outcomes and responses for the testcase
- Defines what the correct behavior should be when the agent processes the user instruction
- Includes expected tool calls, parameters, and response formats
- Used for validation and quality assurance

### 3. Data Patch
- The specific data modifications needed to support the testcase
- Contains database changes, mock responses, or environment setup
- Applied to the base database state to create the test scenario
- Must be validated to ensure consistency and correctness

## API Endpoints

The testcase creation process utilizes several backend endpoints:

### `/init_tmp_conversation`
- **Purpose**: Initialize a temporary conversation and return base database state
- **Returns**: Current database state for testcase foundation

### `/apply_data_patch`
- **Purpose**: Apply and validate data modifications
- **Input**: Data patch containing changes
- **Returns**: Validation error report

### `/apply_testcase`
- **Purpose**: Apply complete testcase (data + golden set) and test execution
- **Input**: 
  - `data_patch`: Data modifications
  - `golden_set`: Expected outcomes
- **Returns**: 
  - Execution results
  - Error reports
  - Updated database state

### `/save_testcase`
- **Purpose**: Validate and save finalized testcase to database
- **Input**: Complete testcase structure
- **Returns**: Save confirmation and validation results

## Best Practices

1. **Data Quality**: Ensure data patches are realistic and represent actual business scenarios
2. **Validation**: Always validate data after each modification using `/apply_data_patch`
3. **Golden Set Accuracy**: Define precise and comprehensive expected outcomes
4. **State Management**: Use `/init_tmp_conversation` to reset state when needed for comparison
5. **Documentation**: Include clear user instructions that reflect real user behavior

## Integration with Pipelines

- **Pipeline 1**: Provides `business_rules` to the `data_generator_agent`
- **Pipeline 3**: Handles the export of completed testcases from database to repository
- The testcase creation process is designed to integrate seamlessly with these automated pipelines

## Quality Assurance

The multi-step validation process ensures:
- Data integrity through backend validation
- Realistic scenarios through expert review
- Consistent structure through standardized components
- Automated validation through integrated tools

This comprehensive approach ensures that created testcases are robust, realistic, and suitable for agent testing and validation purposes.
