import json

from src.common.database import Database


class ExternalManufacturingDatabase(Database):
    def __init__(self):
        super().__init__()

    def _recreate_table(self, table_name, create_sql):
        self.execute(f"DROP TABLE IF EXISTS {table_name};")
        self.execute(create_sql)

    def _create_tables(self):
        # Always drop and recreate all tables for a clean in-memory DB
        self._recreate_table(
            "ms_dynamics_pricing_cases",
            """
            CREATE TABLE IF NOT EXISTS ms_dynamics_pricing_cases (
                test_case_id TEXT PRIMARY KEY,
                input_json TEXT,
                output_json TEXT
            )
            """,
        )
        self._recreate_table(
            "sap_orders",
            """
            CREATE TABLE IF NOT EXISTS sap_orders (
                order_id TEXT,
                status TEXT,
                plant_code TEXT,
                creation_date TEXT,
                items TEXT  -- This will store a JSON string of items
            )
            """,
        )
        self._recreate_table(
            "sap_order_history",
            """
            CREATE TABLE IF NOT EXISTS sap_order_history (
                order_id TEXT,
                status TEXT,
                date TEXT
            )
            """,
        )
        self._recreate_table(
            "sap_order_holds",
            """
            CREATE TABLE IF NOT EXISTS sap_order_holds (
                order_id TEXT,
                type TEXT,
                reason TEXT,
                resolution_eta TEXT
            )
            """,
        )
        self._recreate_table(
            "azure_iot_hub_production_progress",
            """
            CREATE TABLE IF NOT EXISTS azure_iot_hub_production_progress (
                order_id TEXT,
                work_center TEXT,
                plant TEXT,
                routing_step TEXT,
                operation TEXT,
                progress_percentage REAL,
                cycle_time_actual REAL,
                cycle_time_standard REAL,
                estimated_completion TEXT,
                bottlenecks TEXT,
                oee_metrics TEXT
            )
            """,
        )
        self._recreate_table(
            "tms_shipment_tracking",
            """
            CREATE TABLE IF NOT EXISTS tms_shipment_tracking (
                order_id TEXT,
                tracking_number TEXT,
                container_id TEXT,
                bol_number TEXT,
                carrier_name TEXT,
                carrier_scac TEXT,
                carrier_mode TEXT,
                status TEXT,
                facility TEXT,
                city TEXT,
                country TEXT,
                lat REAL,
                lng REAL,
                eta TEXT,
                actual_delivery TEXT,
                service_level TEXT,
                weight REAL,
                pieces INTEGER,
                pallets INTEGER,
                pod_signature TEXT,
                pod_timestamp TEXT,
                pod_image_url TEXT,
                customs_status TEXT,
                customs_cleared_date TEXT
            )
            """,
        )
        self._recreate_table(
            "tms_shipment_events",
            """
            CREATE TABLE IF NOT EXISTS tms_shipment_events (
                tracking_number TEXT,
                timestamp TEXT,
                location TEXT,
                status TEXT,
                details TEXT
            )
            """,
        )
        self._recreate_table(
            "servicenow_rma",
            """
            CREATE TABLE IF NOT EXISTS servicenow_rma (
                case_id TEXT TEXT,
                related_order TEXT,
                case_type TEXT,
                amount INTEGER,
                status TEXT,
                requested_at TEXT,
                reason TEXT,
                refund_eta TEXT
            )
            """,
        )
        self._recreate_table(
            "sharepoint_product_catalog",
            """
            CREATE TABLE IF NOT EXISTS sharepoint_product_catalog (
                product_id TEXT,
                product_name TEXT,
                model TEXT,
                type TEXT,
                material TEXT,
                base_part TEXT,
                specifications TEXT,  -- JSON string of specifications
                availability_status TEXT,
                last_updated TEXT,
                catalog_url TEXT
            )
            """,
        )
        self._recreate_table(
            "sharepoint_product_catalog_alternatives",
            """
            CREATE TABLE IF NOT EXISTS sharepoint_product_catalog_alternatives (
                product_id TEXT,
                related_product_id TEXT,
                product_name TEXT,
                model TEXT,
                type TEXT,
                material TEXT,
                base_part TEXT
            )
            """,
        )
        self._recreate_table(
            "sharepoint_product_catalog_cases",
            """
            CREATE TABLE IF NOT EXISTS sharepoint_product_catalog_cases (
                test_case_id TEXT,
                input_json TEXT,
                output_json TEXT,
                PRIMARY KEY (test_case_id, input_json)
            )
            """,
        )
        self._recreate_table(
            "windchill_plm_specifications",
            """
            CREATE TABLE IF NOT EXISTS windchill_plm_specifications (
                test_case_id TEXT,
                input_json TEXT,
                output_json TEXT,
                PRIMARY KEY (test_case_id, input_json)
            )
            """,
        )
        self._recreate_table(
            "qms_compliance_cases",
            """
            CREATE TABLE IF NOT EXISTS qms_compliance_cases (
                test_case_id TEXT PRIMARY KEY,
                part TEXT,
                standard TEXT,
                scope TEXT,
                input_json TEXT,
                output_json TEXT
            )
            """,
        )
        self._recreate_table(
            "labware_lims_certificates",
            """
            CREATE TABLE IF NOT EXISTS labware_lims_certificates (
                test_case_id TEXT PRIMARY KEY,
                lot_number TEXT,
                material_code TEXT,
                test_standards TEXT, -- JSON array
                date_range_from TEXT,
                date_range_to TEXT,
                include_raw_data INTEGER,
                part_number TEXT,
                output_json TEXT
            )
            """,
        )
        self._recreate_table(
            "ms_dynamics_wms_cases",
            """
            CREATE TABLE IF NOT EXISTS ms_dynamics_wms_cases (
                test_case_id TEXT PRIMARY KEY,
                input_json TEXT,
                output_json TEXT
            )
            """,
        )
        self._recreate_table(
            "azure_service_bus_qms_cases",
            """
            CREATE TABLE IF NOT EXISTS azure_service_bus_qms_cases (
                test_case_id TEXT PRIMARY KEY,
                input_json TEXT,
                output_json TEXT
            )
            """,
        )
        self._recreate_table(
            "azure_logic_apps_edi_as2_cases",
            """
            CREATE TABLE IF NOT EXISTS azure_logic_apps_edi_as2_cases (
                test_case_id TEXT PRIMARY KEY,
                input_json TEXT,
                output_json TEXT
            )
            """,
        )
        self._recreate_table(
            "test_cases",
            """
            CREATE TABLE IF NOT EXISTS test_cases (
                test_case_id TEXT PRIMARY KEY,
                input_json TEXT,
                output_json TEXT
            )
            """,
        )
        self._recreate_table(
            "power_bi_reports",
            """
            CREATE TABLE IF NOT EXISTS power_bi_reports (
                test_case_id TEXT PRIMARY KEY,
                report_type TEXT,
                period TEXT,
                metrics TEXT,
                format TEXT,
                data TEXT,
                partner_id TEXT,
                dashboard_access_url TEXT,
                input_json TEXT,
                output_json TEXT
            )
            """,
        )
        self._recreate_table(
            "ms_graph_meetings_cases",
            """
            CREATE TABLE IF NOT EXISTS ms_graph_meetings_cases (
                test_case_id TEXT PRIMARY KEY,
                organizer TEXT,
                participants TEXT,
                start_time TEXT,
                end_time TEXT,
                subject TEXT,
                body TEXT,
                location TEXT,
                is_online_meeting INTEGER,
                input_json TEXT,
                output_json TEXT
            )
            """,
        )
        self._recreate_table(
            "internal_logistics_disruption_cases",
            """
            CREATE TABLE IF NOT EXISTS internal_logistics_disruption_cases (
                test_case_id TEXT PRIMARY KEY,
                region TEXT,
                shipping_mode TEXT,
                product_ids TEXT,
                urgency_level TEXT,
                input_json TEXT,
                output_json TEXT
            )
            """,
        )
        self._recreate_table(
            "finance_payments_cases",
            """
            CREATE TABLE IF NOT EXISTS finance_payments_cases (
                test_case_id TEXT PRIMARY KEY,
                order_id TEXT,
                customer_id TEXT,
                input_json TEXT,
                output_json TEXT
            )
            """,
        )
        self._recreate_table(
            "tms_shipment_container_map",
            """
            CREATE TABLE IF NOT EXISTS tms_shipment_container_map (
                container_id TEXT,
                tracking_number TEXT
            )
            """,
        )

    def _load_data(self):
        """Load data into the database."""

        with open("src/data/power_bi_reports_data.json") as f:
            data = json.load(f)

        for entry in data:
            self.execute(
                """
                INSERT INTO test_cases (test_case_id, input_json, output_json) VALUES (?, ?, ?)
                """,
                (
                    entry["test_case_id"],
                    json.dumps(entry["input"]),
                    json.dumps(entry["output"]) if entry.get("output") else None,
                ),
            )

        with open("src/data/sap_orders_data.json") as f:
            data = json.load(f)

        for entry in data:
            order = entry["output"]
            self.execute(
                """
                INSERT INTO sap_orders (order_id, status, plant_code, creation_date, items) VALUES (?, ?, ?, ?, ?)
            """,
                (
                    order["order_id"],
                    order["status"],
                    entry["input"].get("plant_code", ""),
                    order["creation_date"],
                    json.dumps(order["items"]),
                ),
            )

            for hold in order["holds"]:
                self.execute(
                    """
                    INSERT INTO sap_order_holds (order_id, type, reason, resolution_eta) VALUES (?, ?, ?, ?)
                """,
                    (
                        order["order_id"],
                        hold["type"],
                        hold["reason"],
                        hold["resolution_eta"],
                    ),
                )

            # Assuming history data is not available in the current JSON, but structure is prepared
            # self.execute('''
            #     INSERT INTO sap_order_history
            #     (order_id, status, date) VALUES (?, ?, ?)
            # ''', (order['order_id'], "status_placeholder", "date_placeholder"))

        with open("src/data/azure_iot_hub_production_progress_data.json") as f:
            data = json.load(f)

        for entry in data:
            input_data = entry["input"]
            output = entry["output"]
            self.execute(
                """
                INSERT INTO azure_iot_hub_production_progress (
                    order_id, work_center, plant, routing_step, operation, progress_percentage,
                    cycle_time_actual, cycle_time_standard, estimated_completion, bottlenecks, oee_metrics
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    input_data.get("order_id", ""),
                    input_data.get("work_center", "") or "",
                    input_data.get("plant", "") or "",
                    output.get("routing_step", ""),
                    output.get("operation", ""),
                    output.get("progress_percentage", None),
                    output.get("cycle_time_actual", 0),
                    output.get("cycle_time_standard", 0),
                    output.get("estimated_completion", ""),
                    json.dumps(output.get("bottlenecks", [])),
                    json.dumps(output.get("oee_metrics", {})),
                ),
            )

        with open("src/data/tms_shipment_tracking_data.json") as f:
            data = json.load(f)

        for entry in data:
            input_data = entry["input"]
            shipment = entry["output"]
            reference = input_data.get("reference", {})
            ref_type = reference.get("type", "")
            ref_value = reference.get("value", "")
            order_id = ""
            tracking_number = ""
            container_id = ""
            bol_number = ""
            # Determine identifiers based on reference type
            if ref_type == "order":
                order_id = ref_value
            elif ref_type == "tracking":
                tracking_number = ref_value
            elif ref_type == "container":
                # value can be either string or array
                if isinstance(ref_value, list):
                    for cid in ref_value:
                        self.execute(
                            """
                            INSERT INTO tms_shipment_container_map (container_id, tracking_number) VALUES (?, ?)
                            """,
                            (cid, shipment["tracking_number"]),
                        )
                    container_id = ref_value[0] if ref_value else ""
                elif isinstance(ref_value, str):
                    self.execute(
                        """
                        INSERT INTO tms_shipment_container_map (container_id, tracking_number) VALUES (?, ?)
                        """,
                        (ref_value, shipment["tracking_number"]),
                    )
                    container_id = ref_value
            elif ref_type == "bol":
                bol_number = ref_value
            # tracking_number should always be in output
            if not tracking_number:
                tracking_number = shipment.get("tracking_number", "")
            self.execute(
                """
                INSERT INTO tms_shipment_tracking 
                (
                    order_id, 
                    tracking_number, 
                    container_id,
                    bol_number,
                    carrier_name, 
                    carrier_scac, 
                    carrier_mode, 
                    status, 
                    facility, 
                    city, 
                    country, 
                    lat, 
                    lng, 
                    eta, 
                    actual_delivery, 
                    service_level, 
                    weight, 
                    pieces, 
                    pallets, 
                    pod_signature, 
                    pod_timestamp, 
                    pod_image_url, 
                    customs_status, 
                    customs_cleared_date
                ) 
                VALUES 
                (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    order_id,
                    tracking_number,
                    container_id,
                    bol_number,
                    shipment["carrier"]["name"] if shipment.get("carrier") else None,
                    shipment["carrier"]["scac"] if shipment.get("carrier") else None,
                    shipment["carrier"]["mode"] if shipment.get("carrier") else None,
                    shipment.get("status"),
                    shipment["current_location"]["facility"] if shipment.get("current_location") else None,
                    shipment["current_location"]["city"] if shipment.get("current_location") else None,
                    shipment["current_location"]["country"] if shipment.get("current_location") else None,
                    shipment["current_location"]["coordinates"]["lat"] if shipment.get("current_location") and shipment["current_location"].get("coordinates") else None,
                    shipment["current_location"]["coordinates"]["lng"] if shipment.get("current_location") and shipment["current_location"].get("coordinates") else None,
                    shipment.get("eta"),
                    shipment.get("actual_delivery"),
                    shipment.get("service_level"),
                    shipment["dimensions"]["weight"] if shipment.get("dimensions") else None,
                    shipment["dimensions"]["pieces"] if shipment.get("dimensions") else None,
                    shipment["dimensions"]["pallets"] if shipment.get("dimensions") else None,
                    shipment["pod"]["signature"] if shipment.get("pod") else None,
                    shipment["pod"]["timestamp"] if shipment.get("pod") else None,
                    shipment["pod"]["image_url"] if shipment.get("pod") else None,
                    shipment["customs"]["status"] if shipment.get("customs") else None,
                    shipment["customs"]["cleared_date"] if shipment.get("customs") else None,
                ),
            )
            for event in shipment.get("events", []):
                self.execute(
                    """
                    INSERT INTO tms_shipment_events 
                    (tracking_number, timestamp, location, status, details) 
                    VALUES (?, ?, ?, ?, ?)
                """,
                    (
                        tracking_number,
                        event.get("timestamp"),
                        event.get("location"),
                        event.get("status"),
                        event.get("details"),
                    ),
                )

        with open("src/data/servicenow_rma_data.json") as f:
            data = json.load(f)
        for entry in data:
            input_data = entry.get("input", {})
            output = entry.get("output", {})
            if not isinstance(output, dict):
                output = {}
            # case_id: from output, then input, then surrogate
            case_id = output.get("case_id") or input_data.get("case_id") or f"{input_data.get('related_order', '')}_{input_data.get('case_type', '')}"
            related_order = input_data.get("related_order") or input_data.get("order_id", "")
            case_type = input_data.get("case_type", "")
            amount = output.get("amount")
            status = output.get("status")
            requested_at = output.get("requested_at")
            reason = input_data.get("reason") or output.get("reason")
            refund_eta = output.get("refund_eta")
            self.execute(
                """
                INSERT INTO servicenow_rma (case_id, related_order, case_type, amount, status, requested_at, reason, refund_eta)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    case_id,
                    related_order,
                    case_type,
                    amount,
                    status,
                    requested_at,
                    reason,
                    refund_eta,
                ),
            )

        # Load SharePoint Product Catalog mock cases
        with open("src/data/sharepoint_product_catalog_data.json") as f:
            data = json.load(f)
        for entry in data:
            test_case_id = entry.get("test_case_id", entry.get("tool_name", ""))
            input_json = json.dumps(entry.get("input", {}))
            output_json = json.dumps(entry.get("output", {})) if entry.get("output") is not None else None
            self.execute(
                """
                INSERT INTO sharepoint_product_catalog_cases (test_case_id, input_json, output_json)
                VALUES (?, ?, ?)
                """,
                (
                    test_case_id,
                    input_json,
                    output_json,
                ),
            )

        with open("src/data/windchill_plm_recommendations_data.json") as f:
            data = json.load(f)

        for entry in data:
            input_json = json.dumps(entry.get("input", {}))
            output_json = json.dumps(entry.get("output", {}))
            test_case_id = entry.get("test_case_id", entry.get("tool_name", ""))
            self.execute(
                """
                INSERT INTO windchill_plm_specifications (test_case_id, input_json, output_json)
                VALUES (?, ?, ?)
                """,
                (
                    test_case_id,
                    input_json,
                    output_json,
                ),
            )

        with open("src/data/azure_cosmos_db_qms_data.json") as f:
            data = json.load(f)
        for entry in data:
            test_case_id = entry.get("test_case_id")
            input_data = entry.get("input", {})
            output_data = entry.get("output", None)
            part = input_data.get("part")
            standard = input_data.get("standard")
            scope = input_data.get("scope")
            # Normalize part/standard to JSON string for filtering
            part_json = json.dumps(part) if part is not None else None
            standard_json = json.dumps(standard) if standard is not None else None
            scope_str = scope if scope is not None else None
            self.execute(
                """
                INSERT INTO qms_compliance_cases (test_case_id, part, standard, scope, input_json, output_json)
                VALUES (?, ?, ?, ?, ?, ?)
            """,
                (
                    test_case_id,
                    part_json,
                    standard_json,
                    scope_str,
                    json.dumps(input_data),
                    json.dumps(output_data) if output_data is not None else None,
                ),
            )

        # Load labware LIMS certificates data
        with open("src/data/labware_lims_certificates_data.json") as f:
            data = json.load(f)
        for entry in data:
            test_case_id = entry.get("test_case_id", "")
            input_data = entry.get("input", {})
            lot_number = input_data.get("lot_number", "") or ""
            material_code = input_data.get("material_code", "") or ""
            test_standards = json.dumps(input_data.get("test_standards", []))
            date_range = input_data.get("date_range", {}) or {}
            date_range_from = date_range.get("from", "") if date_range else ""
            date_range_to = date_range.get("to", "") if date_range else ""
            include_raw_data = int(input_data.get("include_raw_data", False))
            part_number = input_data.get("part_number", "") or ""
            output_json = json.dumps(entry.get("output", {})) if entry.get("output") is not None else None
            self.execute(
                """
                INSERT INTO labware_lims_certificates (
                    test_case_id, 
                    lot_number, 
                    material_code, 
                    test_standards, 
                    date_range_from, 
                    date_range_to, 
                    include_raw_data, 
                    part_number, 
                    output_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    test_case_id,
                    lot_number,
                    material_code,
                    test_standards,
                    date_range_from,
                    date_range_to,
                    include_raw_data,
                    part_number,
                    output_json,
                ),
            )

        # Load ms_dynamics WMS test data
        with open("src/data/ms_dynamics_wms_data.json") as f:
            data = json.load(f)
        for entry in data:
            test_case_id = entry.get("test_case_id", "")
            input_json = json.dumps(entry.get("input", {}))
            output_json = json.dumps(entry.get("output", {}))
            self.execute(
                """
                INSERT INTO ms_dynamics_wms_cases (test_case_id, input_json, output_json)
                VALUES (?, ?, ?)
                """,
                (test_case_id, input_json, output_json),
            )

        # Load ms_dynamics pricing test data (standard schema only)
        with open("src/data/ms_dynamics_pricing_data.json") as f:
            data = json.load(f)
        for entry in data:
            test_case_id = entry.get("test_case_id", "")
            input_data = entry.get("input", {})
            output_data = entry.get("output", {})
            self.execute(
                """
                INSERT INTO ms_dynamics_pricing_cases (test_case_id, input_json, output_json)
                VALUES (?, ?, ?)
                """,
                (test_case_id, json.dumps(input_data), json.dumps(output_data)),
            )

        # Load QMS Non-Conformance test data (standard schema only)
        with open("src/data/azure_service_bus_reports_data.json") as f:
            data = json.load(f)
        for entry in data:
            output = entry.get("output", {})
            input_data = entry.get("input", {})
            if isinstance(input_data, str):
                try:
                    input_data = json.loads(input_data)
                except Exception:
                    continue  # skip if not valid JSON
            self.execute(
                """
                INSERT INTO azure_service_bus_qms_cases (test_case_id, input_json, output_json)
                VALUES (?, ?, ?)
                """,
                (
                    entry.get("test_case_id", ""),
                    json.dumps(input_data),
                    json.dumps(output),
                ),
            )

        # Load EDI/AS2 connection test data (load all cases, no skipping)
        with open("src/data/azure_logic_apps_edi_as2_connections_data.json") as f:
            data = json.load(f)
        for entry in data:
            test_case_id = entry.get("test_case_id", entry.get("tool_name", ""))
            input_data = entry.get("input", {})
            output_data = entry.get("output", {})
            self.execute(
                """
                INSERT INTO azure_logic_apps_edi_as2_cases (test_case_id, input_json, output_json)
                VALUES (?, ?, ?)
                """,
                (
                    entry.get("test_case_id", ""),
                    json.dumps(input_data),
                    json.dumps(output_data),
                ),
            )

        with open("src/data/power_bi_reports_data.json") as f:
            data = json.load(f)
        for entry in data:
            test_case_id = entry.get("test_case_id", "")
            input_data = entry.get("input", {})
            # Parse stringified JSON if needed
            if isinstance(input_data, str):
                try:
                    input_data = json.loads(input_data)
                except Exception:
                    input_data = {}
            report_type = input_data.get("report_type", "")
            period = input_data.get("period", "")
            metrics = json.dumps(input_data.get("metrics", []))
            format_ = input_data.get("format", "")
            data_field = input_data.get("data", "")
            partner_id = input_data.get("partner_id", "")
            dashboard_access_url = input_data.get("dashboard_access_url", "")
            self.execute(
                """
                INSERT INTO power_bi_reports (
                    test_case_id, report_type, period, metrics, format, data, partner_id, dashboard_access_url, input_json, output_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    test_case_id,
                    report_type,
                    period,
                    metrics,
                    format_,
                    data_field,
                    partner_id,
                    dashboard_access_url,
                    json.dumps(input_data),
                    json.dumps(entry.get("output", {})),
                ),
            )

        with open("src/data/ms_graph_meetings_data.json") as f:
            data = json.load(f)
        for entry in data:
            test_case_id = entry.get("test_case_id")
            input_data = entry.get("input", {})
            if isinstance(input_data, str):
                input_data = json.loads(input_data)
            organizer = input_data.get("organizer", "")
            participants = json.dumps(input_data.get("participants", []))
            start_time = input_data.get("start_time", "")
            end_time = input_data.get("end_time", "")
            subject = input_data.get("subject", "")
            body = input_data.get("body", "")
            location = input_data.get("location", "")
            is_online_meeting = int(input_data.get("is_online_meeting", False))
            self.execute(
                """
                INSERT INTO ms_graph_meetings_cases (
                    test_case_id, organizer, participants, start_time, end_time, subject, body, location, is_online_meeting, input_json, output_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    test_case_id,
                    organizer,
                    participants,
                    start_time,
                    end_time,
                    subject,
                    body,
                    location,
                    is_online_meeting,
                    json.dumps(input_data),
                    json.dumps(entry.get("output", {})),
                ),
            )

        with open("src/data/internal_logistics_disruption_data.json") as f:
            data = json.load(f)
        for entry in data:
            # Use test_case_id if present, else empty string, but do not rely on uniqueness
            test_case_id = entry.get("test_case_id", "")
            input_data = entry.get("input", {})
            if isinstance(input_data, str):
                input_data = json.loads(input_data)
            region = input_data.get("region", "")
            shipping_mode = input_data.get("shipping_mode", "") or ""
            product_ids = json.dumps(input_data.get("product_ids", []))
            urgency_level = input_data.get("urgency_level", "") or ""
            output = entry.get("output", {})
            if isinstance(output, str):
                output = json.loads(output)
            self.execute(
                """
                INSERT INTO internal_logistics_disruption_cases (
                    test_case_id, region, shipping_mode, product_ids, urgency_level, input_json, output_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    test_case_id,
                    region,
                    shipping_mode,
                    product_ids,
                    urgency_level,
                    json.dumps(input_data),
                    json.dumps(output),
                ),
            )

        with open("src/data/finance_payments_data.json") as f:
            data = json.load(f)
        for entry in data:
            test_case_id = entry.get("test_case_id", "")
            input_data = entry.get("input", {})
            if isinstance(input_data, str):
                input_data = json.loads(input_data)
            order_id = input_data.get("order_id", "")
            customer_id = input_data.get("customer_id", "") or ""
            output = entry.get("output", {})
            if isinstance(output, str):
                output = json.loads(output)
            self.execute(
                """
                INSERT INTO finance_payments_cases (
                    test_case_id, order_id, customer_id, input_json, output_json
                ) VALUES (?, ?, ?, ?, ?)
                """,
                (
                    test_case_id,
                    order_id,
                    customer_id,
                    json.dumps(input_data),
                    json.dumps(output),
                ),
            )


database = ExternalManufacturingDatabase()
