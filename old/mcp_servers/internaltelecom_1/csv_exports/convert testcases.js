// Batch Test Case Conversion Script
// This script processes all test cases from CSV files and converts them to the required JSON format

const Papa = require('papaparse');
const fs = require('fs').promises;
const path = require('path');

// Configuration
const CONFIG = {
    inputFiles: {
        testCases: '2_User_Test_Cases.csv',
        goldenPaths: 'Copy_of_3_Golden_Paths.csv',
        toolCatalog: '4_MCP_Tool_Catalog.csv'
    },
    outputFile: 'converted_original_test_cases.json',
    batchSize: 20,
    logFile: 'conversion_log.txt'
};

// Helper functions
function safeJsonParse(str) {
    if (!str || str === 'null' || str === 'None' || str === '') return null;
    try {
        let cleaned = str.replace(/'/g, '"');
        cleaned = cleaned.replace(/\bTrue\b/g, 'true');
        cleaned = cleaned.replace(/\bFalse\b/g, 'false');
        cleaned = cleaned.replace(/\bNone\b/g, 'null');
        return JSON.parse(cleaned);
    } catch (e) {
        try {
            return eval(str);
        } catch (e2) {
            console.error("Failed to parse:", str);
            return null;
        }
    }
}

function parseStepByStep(stepStr, generatedStepStr) {
    let steps = [];
    
    if (stepStr) {
        const parsed = safeJsonParse(stepStr);
        if (Array.isArray(parsed)) {
            steps = parsed;
        }
    }
    
    if ((!steps || steps.length === 0) && generatedStepStr) {
        const lines = generatedStepStr.split('\n').filter(line => line.trim());
        steps = lines.map(line => line.replace(/^\d+\.\s*/, '').trim());
    }
    
    return steps;
}

function enrichParameters(toolName, params) {
    const enriched = { ...params };
    const timestamp = Date.now();
    const randomId = Math.random().toString(36).substr(2, 9);
    
    switch(toolName) {
        case 'Get_SAP_OrderStatus':
            if (!enriched.conversation_id) {
                enriched.conversation_id = `conv-${timestamp}-${randomId}`;
            }
            break;
            
        case 'Update_SAP_ShippingAddress':
            if (!enriched.conversation_id) {
                enriched.conversation_id = `conv-${timestamp}-${randomId}`;
            }
            if (!enriched.customer_id) {
                enriched.customer_id = `CUST-${Math.floor(Math.random() * 90000) + 10000}`;
            }
            break;
            
        case 'Send_Email_Confirmation':
            if (!enriched.to) {
                enriched.to = 'customer@email.com';
            }
            if (!enriched.subject) {
                enriched.subject = 'Order Update Confirmation';
            }
            if (!enriched.template) {
                enriched.template = 'default_confirmation';
            }
            break;
            
        case 'Search_Inventory_Products':
            if (!enriched.limit) {
                enriched.limit = 10;
            }
            if (!enriched.offset) {
                enriched.offset = 0;
            }
            if (!enriched.store_id && !enriched.location) {
                enriched.store_id = 'STORE-001';
            }
            break;
            
        case 'Get_Product_Attributes':
            if (!enriched.attribute_type && !enriched.attributes) {
                enriched.attributes = ['size', 'color', 'price', 'availability'];
            }
            break;
            
        case 'Create_Return_Request':
            if (!enriched.reason && !enriched.return_reason) {
                enriched.return_reason = 'Customer request';
            }
            if (!enriched.return_type) {
                enriched.return_type = 'refund';
            }
            break;
            
        case 'Get_Product_Recommendations':
            if (!enriched.max_recommendations && !enriched.limit) {
                enriched.limit = 5;
            }
            if (!enriched.recommendation_type) {
                enriched.recommendation_type = 'similar_items';
            }
            break;
            
        case 'Validate_PromoCode':
            if (!enriched.apply_to_cart && enriched.apply !== false) {
                enriched.apply_to_cart = false;
            }
            break;
            
        case 'Reset_Customer_Password':
            if (!enriched.send_email && enriched.send_email !== false) {
                enriched.send_email = true;
            }
            if (!enriched.temporary_password) {
                enriched.temporary_password = true;
            }
            break;
            
        case 'Fetch_Website_Content':
            if (!enriched.format) {
                enriched.format = 'html';
            }
            break;
            
        case 'Search_Knowledge_Base':
            if (!enriched.limit) {
                enriched.limit = 5;
            }
            if (!enriched.include_metadata) {
                enriched.include_metadata = true;
            }
            break;
    }
    
    return enriched;
}

function enrichResponse(toolName, response) {
    const enriched = { ...response };
    
    if (!enriched.timestamp && !enriched.processed_at) {
        enriched.timestamp = new Date().toISOString();
    }
    
    if (!enriched.success && enriched.success !== false && !enriched.status) {
        enriched.success = true;
    }
    
    switch(toolName) {
        case 'Send_Email_Confirmation':
            if (!enriched.sent && enriched.sent !== false) {
                enriched.sent = true;
            }
            if (!enriched.message_id) {
                enriched.message_id = `msg-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
            }
            break;
            
        case 'Create_Return_Request':
            if (!enriched.return_id && !enriched.request_id) {
                enriched.return_id = `RET-${Date.now()}-${Math.random().toString(36).substr(2, 5).toUpperCase()}`;
            }
            if (!enriched.status) {
                enriched.status = 'initiated';
            }
            break;
            
        case 'Reset_Customer_Password':
            if (!enriched.reset_token && !enriched.temp_password) {
                enriched.temp_password = `Temp${Math.random().toString(36).substr(2, 8)}!`;
            }
            break;
            
        case 'Get_Product_Recommendations':
            if (!enriched.recommendations && enriched.products) {
                enriched.recommendations = enriched.products;
            }
            break;
            
        case 'Validate_PromoCode':
            if (!enriched.valid && enriched.valid !== false) {
                enriched.valid = true;
            }
            if (!enriched.discount_amount && enriched.discount_percentage) {
                enriched.discount_type = 'percentage';
            }
            break;
    }
    
    return enriched;
}

function generateToolsCatalogReference(toolsSequence, toolCatalog) {
    if (!toolCatalog || !Array.isArray(toolsSequence)) {
        return [];
    }
    
    return toolsSequence.map(tool => {
        const toolInfo = toolCatalog.find(t => t.Tool_ID === tool || t.Tool_Name === tool);
        return {
            tool_name: tool,
            purpose: toolInfo?.Purpose || "",
            category: toolInfo?.Category || "",
            description: toolInfo?.Description || "",
            input_format: toolInfo?.Input_Format || "",
            output_format: toolInfo?.Output_Format || "",
            available: toolInfo ? true : false
        };
    });
}

function buildTestCase(testCase, pathData, toolCatalog) {
    // Parse tools sequence
    let toolsSequence = [];
    if (pathData['tools_called']) {
        toolsSequence = pathData['tools_called'].split(',').map(t => t.trim()).filter(t => t);
    }
    
    // Parse inputs and outputs
    const inputs = safeJsonParse(pathData.input) || [];
    const outputs = safeJsonParse(pathData.output) || [];
    
    // Parse step-by-step instructions - use both versions available
    const stepByStep = parseStepByStep(
        pathData['step_by_step'], 
        pathData.generated_step_by_step
    );
    
    // Build detailed steps with tool calls
    const detailedSteps = [];
    let stepNumber = 1;
    
    // Add each step from the step-by-step process
    stepByStep.forEach((step, index) => {
        detailedSteps.push({
            step_number: stepNumber++,
            description: step,
            tool_call: null  // Will be populated if this step involves a tool call
        });
    });
    
    // Add tool interaction steps with actual tool calls
    if (toolsSequence.length > 0 && inputs.length > 0) {
        toolsSequence.forEach((tool, index) => {
            if (inputs[index]) {
                const toolStep = {
                    step_number: stepNumber++,
                    description: `Invoke ${tool} with the provided parameters.`,
                    tool_call: {
                        tool: tool,
                        parameters: inputs[index],
                        response: outputs[index] || {}
                    }
                };
                detailedSteps.push(toolStep);
            }
        });
    }
    
    // Build tool interactions array
    const toolInteractions = [];
    if (toolsSequence.length > 0 && inputs.length > 0) {
        toolsSequence.forEach((tool, index) => {
            if (inputs[index]) {
                toolInteractions.push({
                    tool: tool,
                    parameters: inputs[index],
                    response: outputs[index] || {}
                });
            }
        });
    }
    
    // Extract SME and quality information
    const smeInfo = {
        name: pathData.SME_Name || "",
        row_status: pathData.Row_Status || "",
        tools_exist: pathData.Tools_Exist || ""
    };
    
    return {
        test_case_id: testCase.TC_ID,
        metadata: {
            audience: "Team Member", // Default value, can be enhanced later
            category: pathData.intent || "General Support"
        },
        user_prompt: testCase['User Prompt'] || pathData.user_prompt || "",
        expected_high_level_answer: testCase['Expected High-Level Answer'] || pathData.hi_level_ans || "",
        intent: pathData.intent || "",
        execution_flow: {
            tools_sequence: toolsSequence,
            detailed_steps: detailedSteps
        },
        tool_interactions: toolInteractions
    };
}

// Main processing function
async function processTestCases() {
    const log = [];
    
    try {
        // Read all CSV files
        console.log('Reading CSV files...');
        const [testCasesContent, goldenPathsContent, toolCatalogContent] = await Promise.all([
            fs.readFile(CONFIG.inputFiles.testCases, 'utf8'),
            fs.readFile(CONFIG.inputFiles.goldenPaths, 'utf8'),
            fs.readFile(CONFIG.inputFiles.toolCatalog, 'utf8')
        ]);
        
        // Parse CSV files
        console.log('Parsing CSV files...');
        const testCases = Papa.parse(testCasesContent, { header: true, dynamicTyping: true, skipEmptyLines: true });
        const goldenPaths = Papa.parse(goldenPathsContent, { header: true, dynamicTyping: true, skipEmptyLines: true });
        const toolCatalog = Papa.parse(toolCatalogContent, { header: true, dynamicTyping: true, skipEmptyLines: true });
        
        log.push(`Loaded ${testCases.data.length} test cases`);
        log.push(`Loaded ${goldenPaths.data.length} golden paths`);
        log.push(`Loaded ${toolCatalog.data.length} tools`);
        
        // Get unique test cases (take last occurrence of each TC_ID)
        const uniqueTestCases = [];
        const testCaseMap = new Map();
        
        // Build map with last occurrence of each test case ID
        testCases.data.forEach(tc => {
            if (tc.TC_ID) {
                testCaseMap.set(tc.TC_ID, tc);
            }
        });
        
        // Convert map back to array
        const deduplicatedTestCases = Array.from(testCaseMap.values());
        
        console.log(`Original test cases: ${testCases.data.length}`);
        console.log(`Deduplicated test cases: ${deduplicatedTestCases.length}`);
        
        // Process test cases in batches
        const allConvertedTestCases = [];
        const totalTestCases = deduplicatedTestCases.length;
        let successCount = 0;
        let failureCount = 0;
        
        for (let i = 0; i < totalTestCases; i += CONFIG.batchSize) {
            const batchEnd = Math.min(i + CONFIG.batchSize, totalTestCases);
            console.log(`Processing batch ${Math.floor(i / CONFIG.batchSize) + 1} (${i + 1}-${batchEnd} of ${totalTestCases})...`);
            
            const batchTestCases = deduplicatedTestCases.slice(i, batchEnd);
            
            for (const tc of batchTestCases) {
                try {
                    // Get the last matching row for each test case (in case of duplicates)
                    const goldenPathMatches = goldenPaths.data.filter(gp => gp.tc_id === tc.TC_ID);
                    const goldenPath = goldenPathMatches.length > 0 ? goldenPathMatches[goldenPathMatches.length - 1] : null;
                    
                    const converted = buildTestCase(tc, goldenPath, toolCatalog.data);
                    
                    if (converted && converted.user_prompt) {
                        allConvertedTestCases.push(converted);
                        successCount++;
                    } else {
                        failureCount++;
                        log.push(`Warning: Test case ${tc.TC_ID} has incomplete data`);
                    }
                } catch (error) {
                    failureCount++;
                    log.push(`Error converting ${tc.TC_ID}: ${error.message}`);
                    console.error(`Error converting ${tc.TC_ID}:`, error);
                }
            }
            
            // Save progress after each batch
            console.log(`Batch complete. Success: ${successCount}, Failed: ${failureCount}`);
        }
        
        // Save final results
        console.log('\nSaving results...');
        await fs.writeFile(CONFIG.outputFile, JSON.stringify(allConvertedTestCases, null, 2));
        
        // Summary
        log.push('\n=== Conversion Summary ===');
        log.push(`Total test cases processed: ${totalTestCases}`);
        log.push(`Successfully converted: ${successCount}`);
        log.push(`Failed conversions: ${failureCount}`);
        log.push(`Output saved to: ${CONFIG.outputFile}`);
        
        // Save log
        await fs.writeFile(CONFIG.logFile, log.join('\n'));
        
        console.log('\nConversion complete!');
        console.log(`Successfully converted: ${successCount} test cases`);
        console.log(`Failed conversions: ${failureCount}`);
        console.log(`Results saved to: ${CONFIG.outputFile}`);
        console.log(`Log saved to: ${CONFIG.logFile}`);
        
    } catch (error) {
        console.error('Fatal error:', error);
        log.push(`Fatal error: ${error.message}`);
        await fs.writeFile(CONFIG.logFile, log.join('\n'));
    }
}

// Run the conversion
if (require.main === module) {
    processTestCases().catch(console.error);
}

// Export for use as module
module.exports = {
    safeJsonParse,
    parseStepByStep,
    enrichParameters,
    enrichResponse,
    buildTestCase,
    processTestCases
};