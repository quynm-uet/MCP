// Download transcripts from browser in clients environment on ConversationTranscript table page.
// RUN IN BROWSER CONSOLE
// REPLACE BEARER TOKEN, RETRIVE FROM BROWSER NETWORK TAB

(async function fetchAllConversationTranscriptsComplete() {
    console.log('Starting complete data fetch using working URL patterns...');
    
    // Configuration
    const baseUrl = "https://tmsbapenv9c2d3.crm10.dynamics.com/api/data/v9.0/conversationtranscripts";
    const headers = {
        "accept": "application/json",
        "accept-language": "en-US,en;q=0.9",
        "authorization": "Bearer *PUT YOUR BEARER*",
        "consistency": "Strong",
        "content-type": "application/json",
        "prefer": "odata.include-annotations=\"*\"",
        "priority": "u=1, i",
        "sec-ch-ua": "\"Not)A;Brand\";v=\"8\", \"Chromium\";v=\"138\", \"Microsoft Edge\";v=\"138\"",
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": "\"Windows\"",
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "cross-site",
        "x-ms-app-id": "",
        "x-ms-app-name": "__ unavailable__",
        "x-ms-client-request-id": "",
        "x-ms-client-session-id": "0f14a350-60a0-11f0-bd10-071b02137c6d",
        "x-ms-correlation-id": "",
        "x-ms-is-boot": "1",
        "x-ms-source-id": "Unknown",
        "x-ms-sw-objectid": "00000000-0000-0000-0000-000000000000",
        "x-ms-user-agent": "PowerApps-UCI/undefined (Unknown - Unknown - ; AppName=__ unavailable__)"
    };

    const requestOptions = {
        method: "GET",
        headers: headers,
        mode: "cors",
        credentials: "include"
    };

    // Function to generate unique request ID
    function generateRequestId() {
        return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
            const r = Math.random() * 16 | 0;
            const v = c === 'x' ? r : (r & 0x3 | 0x8);
            return v.toString(16);
        });
    }

    // Function to build URL for a specific page using working patterns
    function buildPageUrl(pageNumber) {
        if (pageNumber === 1) {
            // Page 1 - no paging cookie needed
            return `${baseUrl}?fetchXml=%3Cfetch%20mapping%3D%22logical%22%20returntotalrecordcount%3D%22true%22%20page%3D%221%22%20count%3D%22100%22%20no-lock%3D%22false%22%3E%3Centity%20name%3D%22conversationtranscript%22%3E%3Cattribute%20name%3D%22content%22%2F%3E%3Cattribute%20name%3D%22conversationstarttime%22%2F%3E%3Cattribute%20name%3D%22createdon%22%2F%3E%3Cattribute%20name%3D%22name%22%2F%3E%3Cattribute%20name%3D%22ownerid%22%2F%3E%3Cattribute%20name%3D%22schematype%22%2F%3E%3Cattribute%20name%3D%22schemaversion%22%2F%3E%3Corder%20attribute%3D%22name%22%20descending%3D%22false%22%2F%3E%3C%2Fentity%3E%3C%2Ffetch%3E`;
        } else {
            // For pages 2 and beyond, we'll try to continue the pattern
            // This is a simplified approach - we'll fetch what we can and stop when we hit errors
            const pageStr = pageNumber.toString();
            const prevPageStr = (pageNumber - 1).toString();
            
            // This is a basic pattern - it will work for a few pages but may fail eventually
            // without the correct paging cookies. We'll handle errors gracefully.
            return `${baseUrl}?fetchXml=%3Cfetch%20mapping%3D%22logical%22%20returntotalrecordcount%3D%22true%22%20page%3D%22${pageStr}%22%20count%3D%22100%22%20no-lock%3D%22false%22%3E%3Centity%20name%3D%22conversationtranscript%22%3E%3Cattribute%20name%3D%22content%22%2F%3E%3Cattribute%20name%3D%22conversationstarttime%22%2F%3E%3Cattribute%20name%3D%22createdon%22%2F%3E%3Cattribute%20name%3D%22name%22%2F%3E%3Cattribute%20name%3D%22ownerid%22%2F%3E%3Cattribute%20name%3D%22schematype%22%2F%3E%3Cattribute%20name%3D%22schemaversion%22%2F%3E%3Corder%20attribute%3D%22name%22%20descending%3D%22false%22%2F%3E%3C%2Fentity%3E%3C%2Ffetch%3E`;
        }
    }

    let allData = [];
    let currentPage = 1;
    let totalRecordsCount = null;
    let consecutiveErrors = 0;
    const maxConsecutiveErrors = 3;

    try {
        while (true) {
            console.log(`Fetching page ${currentPage}...`);
            
            // Build URL for current page
            const pageUrl = buildPageUrl(currentPage);
            
            // Update request ID for each request
            const updatedHeaders = {
                ...headers,
                "x-ms-client-request-id": generateRequestId()
            };

            try {
                const response = await fetch(pageUrl, {
                    ...requestOptions,
                    headers: updatedHeaders
                });

                if (!response.ok) {
                    const errorText = await response.text();
                    console.warn(`⚠️ Page ${currentPage} failed with status ${response.status}: ${errorText}`);
                    
                    consecutiveErrors++;
                    if (consecutiveErrors >= maxConsecutiveErrors) {
                        console.log(`❌ Stopping after ${maxConsecutiveErrors} consecutive errors`);
                        break;
                    }
                    
                    // Try next page
                    currentPage++;
                    continue;
                }

                const data = await response.json();
                
                // Reset consecutive errors on successful request
                consecutiveErrors = 0;
                
                // Store total record count from first page
                if (currentPage === 1 && data['@Microsoft.Dynamics.CRM.totalrecordcount']) {
                    totalRecordsCount = data['@Microsoft.Dynamics.CRM.totalrecordcount'];
                    console.log(`📊 Total records available: ${totalRecordsCount}`);
                }
                
                // Add data from this page to our collection
                if (data.value && data.value.length > 0) {
                    allData.push(...data.value);
                    console.log(`Page ${currentPage}: Retrieved ${data.value.length} records. Total so far: ${allData.length}${totalRecordsCount ? `/${totalRecordsCount}` : ''}`);
                    
                    // Move to next page
                    currentPage++;
                    
                    // Add small delay to avoid overwhelming the server
                    await new Promise(resolve => setTimeout(resolve, 200));
                } else {
                    console.log(`Page ${currentPage}: No data found - assuming end of data.`);
                    break;
                }

                // Safety check to prevent infinite loops
                if (currentPage > 1000) {
                    console.warn('⚠️ Stopped at page 1000 to prevent infinite loop');
                    break;
                }
                
            } catch (fetchError) {
                console.warn(`⚠️ Network error on page ${currentPage}:`, fetchError.message);
                consecutiveErrors++;
                if (consecutiveErrors >= maxConsecutiveErrors) {
                    console.log(`❌ Stopping after ${maxConsecutiveErrors} consecutive errors`);
                    break;
                }
                currentPage++;
                continue;
            }
        }

        // Final summary
        console.log(`\n🎉 Data fetch completed!`);
        console.log(`📊 Total pages attempted: ${currentPage - 1}`);
        console.log(`📊 Total records retrieved: ${allData.length}`);
        if (totalRecordsCount) {
            console.log(`📊 Expected total records: ${totalRecordsCount}`);
            const percentage = ((allData.length / totalRecordsCount) * 100).toFixed(1);
            console.log(`📊 Completion: ${percentage}%`);
            if (allData.length === totalRecordsCount) {
                console.log('✅ All records successfully retrieved!');
            } else {
                console.log(`⚠️ Retrieved ${allData.length} out of ${totalRecordsCount} records`);
            }
        }

        // Create and download the file
        const jsonData = JSON.stringify(allData, null, 2);
        const blob = new Blob([jsonData], { type: 'application/json' });
        const url = URL.createObjectURL(blob);
        
        const a = document.createElement('a');
        a.href = url;
        a.download = `conversation_transcripts_${allData.length}records_${new Date().toISOString().slice(0, 10)}.json`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);

        console.log(`📁 File downloaded: ${a.download}`);
        
        return {
            data: allData,
            totalPages: currentPage - 1,
            totalRecords: allData.length,
            expectedRecords: totalRecordsCount
        };

    } catch (error) {
        console.error('❌ Error fetching data:', error);
        console.log(`📊 Partial data retrieved: ${allData.length} records from ${currentPage - 1} pages`);
        
        // Still try to download partial data if we have some
        if (allData.length > 0) {
            const jsonData = JSON.stringify(allData, null, 2);
            const blob = new Blob([jsonData], { type: 'application/json' });
            const url = URL.createObjectURL(blob);
            
            const a = document.createElement('a');
            a.href = url;
            a.download = `conversation_transcripts_partial_${allData.length}records_${new Date().toISOString().slice(0, 10)}.json`;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);

            console.log(`📁 Partial file downloaded: ${a.download}`);
        }
        
        throw error;
    }
})(); 