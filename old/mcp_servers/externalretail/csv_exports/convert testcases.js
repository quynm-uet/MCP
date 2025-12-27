// Batch Test Case Conversion Script
// This script processes all test cases from CSV files and converts them to the required JSON format

const Papa = require('papaparse');
const fs = require('fs').promises;
const path = require('path');

// Configuration
const CONFIG = {
    inputFiles: {
        testCases: '2_User_Test_Cases.csv',
        goldenPaths: '3_Golden_Paths.csv',
        retailData: 'Retail_outputs_inputs_step_by_s.csv',
        toolCatalog: '4_Tool_Catalog.csv'
    },
    outputFile: 'converted_test_cases.json',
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

function convertTestCase(testCase, goldenPath, retail, toolCatalog) {
    if (!testCase) {
        return null;
    }
    
    const pathData = goldenPath || retail || {};
    
    // Parse tools sequence
    let toolsSequence = [];
    if (pathData.tools_called) {
        toolsSequence = pathData.tools_called.split(',').map(t => t.trim()).filter(t => t);
    }
    
    // Parse inputs and outputs
    const inputs = safeJsonParse(retail?.input || pathData.input || pathData.inputs_ini) || [];
    const outputs = safeJsonParse(retail?.output || pathData.output || pathData.outputs_ini) || [];
    
    // Parse step-by-step instructions
    const stepByStep = parseStepByStep(
        pathData.step_by_step, 
        retail?.generated_step_by_step || pathData.generated_step_by_step
    );
    
    // Build detailed steps
    const detailedSteps = [];
    
    // Add initial parsing step if needed
    if (stepByStep.length > 0 && 
        (stepByStep[0].toLowerCase().includes('extract') || 
         stepByStep[0].toLowerCase().includes('parse'))) {
        detailedSteps.push({
            step_number: 1,
            description: stepByStep[0] || "Parse user request and extract parameters",
            tool_call: null
        });
    }
    
    // Add tool execution steps
    toolsSequence.forEach((tool, index) => {
        let inputData = inputs && inputs[index] ? inputs[index] : {};
        let outputData = outputs && outputs[index] ? outputs[index] : {};
        
        // Enrich parameters and response
        inputData = enrichParameters(tool, inputData);
        outputData = enrichResponse(tool, outputData);
        
        // Find corresponding step description
        let stepDescription = "";
        const stepIndex = detailedSteps.length;
        if (stepByStep[stepIndex]) {
            stepDescription = stepByStep[stepIndex];
        } else {
            const toolInfo = toolCatalog?.find(t => t.Tool_ID === tool);
            stepDescription = toolInfo?.Purpose || `Execute ${tool}`;
        }
        
        detailedSteps.push({
            step_number: detailedSteps.length + 1,
            description: stepDescription,
            tool_call: {
                tool: tool,
                parameters: inputData,
                response: outputData
            }
        });
    });
    
    // Add final formatting step if mentioned
    const lastStepIndex = stepByStep.length - 1;
    if (lastStepIndex >= detailedSteps.length && stepByStep[lastStepIndex] && 
        (stepByStep[lastStepIndex].toLowerCase().includes('format') || 
         stepByStep[lastStepIndex].toLowerCase().includes('compose') ||
         stepByStep[lastStepIndex].toLowerCase().includes('respond'))) {
        detailedSteps.push({
            step_number: detailedSteps.length + 1,
            description: stepByStep[lastStepIndex],
            tool_call: null
        });
    }
    
    // Build tool interactions
    const toolInteractions = toolsSequence.map((tool, index) => {
        let params = inputs && inputs[index] ? inputs[index] : {};
        let response = outputs && outputs[index] ? outputs[index] : {};
        
        params = enrichParameters(tool, params);
        response = enrichResponse(tool, response);
        
        return {
            tool: tool,
            parameters: params,
            response: response
        };
    });
    
    return {
        test_case_id: testCase.TC_ID,
        metadata: {
            audience: testCase.Audience || "",
            category: testCase.Category || ""
        },
        user_prompt: testCase.User_Prompt || pathData.user_prompt || "",
        expected_high_level_answer: testCase.Expected_High_Level_Answer || pathData.hi_level_ans || "",
        intent: pathData.Intent || "",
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
        const [testCasesContent, goldenPathsContent, retailDataContent, toolCatalogContent] = await Promise.all([
            fs.readFile(CONFIG.inputFiles.testCases, 'utf8'),
            fs.readFile(CONFIG.inputFiles.goldenPaths, 'utf8'),
            fs.readFile(CONFIG.inputFiles.retailData, 'utf8'),
            fs.readFile(CONFIG.inputFiles.toolCatalog, 'utf8')
        ]);
        
        // Parse CSV files
        console.log('Parsing CSV files...');
        const testCases = Papa.parse(testCasesContent, { header: true, dynamicTyping: true, skipEmptyLines: true });
        const goldenPaths = Papa.parse(goldenPathsContent, { header: true, dynamicTyping: true, skipEmptyLines: true });
        const retailData = Papa.parse(retailDataContent, { header: true, dynamicTyping: true, skipEmptyLines: true });
        const toolCatalog = Papa.parse(toolCatalogContent, { header: true, dynamicTyping: true, skipEmptyLines: true });
        
        log.push(`Loaded ${testCases.data.length} test cases`);
        log.push(`Loaded ${goldenPaths.data.length} golden paths`);
        log.push(`Loaded ${retailData.data.length} retail data entries`);
        log.push(`Loaded ${toolCatalog.data.length} tools`);
        
        // Process test cases in batches
        const allConvertedTestCases = [];
        const totalTestCases = testCases.data.length;
        let successCount = 0;
        let failureCount = 0;
        
        for (let i = 0; i < totalTestCases; i += CONFIG.batchSize) {
            const batchEnd = Math.min(i + CONFIG.batchSize, totalTestCases);
            console.log(`Processing batch ${Math.floor(i / CONFIG.batchSize) + 1} (${i + 1}-${batchEnd} of ${totalTestCases})...`);
            
            const batchTestCases = testCases.data.slice(i, batchEnd);
            
            for (const tc of batchTestCases) {
                try {
                    const goldenPath = goldenPaths.data.find(gp => gp.tc_id === tc.TC_ID);
                    const retail = retailData.data.find(rd => rd.tc_id === tc.TC_ID);
                    
                    const converted = convertTestCase(tc, goldenPath, retail, toolCatalog.data);
                    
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
    convertTestCase,
    processTestCases
};