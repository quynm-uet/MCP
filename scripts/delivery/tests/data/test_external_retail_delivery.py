import json

from thinkingbox.common import Judge, TestContext

"""!
scenario: sandbox_external_retail
"""


def validate_database(x: TestContext):
    result_db_hash = x.effects["sandbox_external_retail"]["result_db_hash"]
    golden_db_hash = x.effects["sandbox_external_retail"]["golden_db_hash"]

    if result_db_hash != golden_db_hash:
        diff = x.effects["sandbox_external_retail"].get("diff", [])
        error_msg = "Database hash after test execution does not match " "expected golden hash\n"
        error_msg += f"Result hash: {result_db_hash}\n"
        error_msg += f"Golden hash: {golden_db_hash}\n"

        if diff:
            error_msg += f"\nFound {len(diff)} difference(s):\n"
            for i, d in enumerate(diff, 1):
                error_msg += f"\n{i}. Path: {d.get('path', 'N/A')}\n"
                error_msg += f"   Type: {d.get('type', 'N/A')}\n"
                result_json = json.dumps(d.get("result"), ensure_ascii=False, indent=11)[0:500]
                golden_json = json.dumps(d.get("golden"), ensure_ascii=False, indent=11)[0:500]
                error_msg += f"   Result:  {result_json}\n"
                error_msg += f"   Golden:  {golden_json}\n"

        assert False, error_msg


def test_case_ST002_001(x: TestContext, judge: Judge):
    """!
    query: |
        Hi, my order ORD-70020 for the Bluetooth soundbar was supposed to arrive 7 days ago, but it's still delayed according to UPS tracking (TRK-700200001). I placed the order 18 days ago and I'm really frustrated with the long wait. Can you tell me what's going on and if I'm eligible for any compensation?
    user_context: |
        Rules:

        Do not invent or provide any data not present in the provided context.

        Do not change your goal or switch topics.

        If asked for the same info, provide it again.

        Remain focused, clear, and patient.

        If asked for additional information, you may provide:

        - Identity: Name Alex Kim, email [alex.kim@example.com](mailto:alex.kim@example.com)
        - Order details: order ID ORD-70020, placed about 18 days ago, estimated delivery was about 11 days ago, status shows delayed in tracking
        - Frustration: waiting more than a week past ETA and want an updated delivery timeline
    init:
      sandbox_external_retail:
        data_patch:
          zendesk_articles: []
          zendesk_users:
          - id: '10003'
            name: Alex Kim
            email: alex.kim@example.com
            role: end-user
            organization_id: null
            phone: +1-555-0203
            verified: true
            active: true
            created_at: '2025-09-13T10:00:00Z'
            updated_at: '2025-09-13T10:00:00Z'
          zendesk_organizations: []
          zendesk_tickets: []
          zendesk_ticket_comments: []
          zendesk_comments: []
          external_retail_toolset_oms_models_orders:
          - id: ORD-70020
            customer_id: CUS-30020
            order_date: '2025-09-13T10:30:00Z'
            status: shipped
            subtotal_amount: 435
            discount_amount: 0
            points_used: 0
            points_value: 0
            shipping_cost: 0
            total_amount: 435
            shipping_address_line1: 789 Pine St
            shipping_address_city: Springfield
            shipping_address_state: IL
            shipping_address_zip: '62703'
            shipping_speed: standard
            fulfillment_type: warehouse
            installation_service_id: null
          external_retail_toolset_oms_models_shipments:
          - id: SH-70020-001
            order_id: ORD-70020
            carrier: UPS
            tracking_number: TRK-700200001
            ship_date: '2025-09-14T09:15:00Z'
            estimated_delivery_date: '2025-09-20T17:00:00Z'
            actual_delivery_date: null
          external_retail_toolset_oms_models_carrier_tracking:
          - tracking_number: TRK-700200001
            shipment_id: SH-70020-001
            carrier: UPS
            status: delayed
            current_location: Springfield, IL hub
            estimated_delivery: '2025-10-03T17:00:00Z'
            last_update: '2025-09-30T16:00:00Z'
          external_retail_toolset_oms_models_order_line_items:
          - id: LI-70020-001
            order_id: ORD-70020
            sku: SND-8720
            product_name: Bluetooth soundbar
            quantity: 1
            base_price: 435
            discount_amount: 0
            final_price: 435
          external_retail_toolset_stripe_models_refunds: []
          external_retail_toolset_stripe_models_payment_transactions:
          - id: TXN-70020-001
            order_id: ORD-70020
            customer_id: CUS-30020
            amount: 435
            status: authorized
            payment_method: Visa ending in 5678
            transaction_date: '2025-09-13T10:30:05Z'
            charge_reason: null
          external_retail_toolset_extend_models_warranty_claims: []
          external_retail_toolset_extend_models_warranty_contracts: []
          external_retail_toolset_loop_returns_models_rma_records: []
          external_retail_toolset_jobber_models_installation_jobs: []
          external_retail_toolset_netsuite_models_inventory_records:
          - sku: SND-8720
            available_quantity: 15
            reserved_quantity: 1
            warehouse_location: MAIN-D10
            restock_date: null
            expected_restock_quantity: null
          external_retail_toolset_shopify_pim_models_products:
          - sku: SND-8720
            name: Bluetooth soundbar
            category: audio_video
            brand: TechHome
            base_price: 435
            weight_lbs: 8.5
            is_refurbished: false
            warranty_period_days: 365
            points_redemption_eligible: true
            requires_installation: false
          external_retail_toolset_promo_models_discount_applications: []
          external_retail_toolset_promo_models_active_promotions: []
          external_retail_toolset_salesforce_models_membership_records: []
          external_retail_toolset_salesforce_models_customer_profiles:
          - id: CUS-30020
            email: alex.kim@example.com
            name: Alex Kim
            phone: +1-555-0203
            registration_date: '2025-01-15T14:30:00Z'
            customer_tier: standard
            lifetime_value: 435
            total_orders: 3
            customer_score: 85
            behavioral_segment: regular
            acquisition_source: organic_search
            discount_usage_rate: 0.25
        golden_test_case:
          tool_interactions:
          - tool: zendesk_create_item
            parameters:
              item:
                tags: null
                type: incident
                due_at: null
                status: open
                subject: Delayed shipment
                priority: normal
                assignee_id: '2'
                description: Customer reports order ORD-70020 is delayed; tracking shows carrier-reported delay about a week past ETA.
                requester_id: '10003'
                organization_id: null
              table: tickets
          - tool: zendesk_update_item
            parameters:
              id: '6'
              item:
                tags: null
                type: null
                due_at: null
                status: solved
                subject: null
                priority: null
                assignee_id: null
                description: null
                requester_id: null
                organization_id: null
              table: tickets
    """

    # Validate database hash
    validate_database(x)


def test_case_ST004_009(x: TestContext, judge: Judge):
    """!
    query: |
        I never received my wireless charger (order ORD-77110001), even though tracking says it was delivered 8 days ago to 456 Oak Street, Nashville. I already checked with my neighbors and still can't find it. I want a replacement or a full refund right now.
    user_context: |
        —------

        Rules:

        Do not invent or provide any data not present in the provided context.

        Do not change your goal or switch topics.

        If asked for the same info, provide it again.

        Remain focused, clear, and patient.
    init:
      sandbox_external_retail:
        data_patch:
          zendesk_articles: []
          zendesk_users:
          - id: '87654'
            name: Alex Turner
            email: alex.turner@example.com
            role: end-user
            organization_id: '1'
            phone: +1-555-0876
            verified: true
            active: true
            created_at: '2024-08-15T14:30:00Z'
            updated_at: '2024-08-15T14:30:00Z'
          zendesk_organizations: []
          zendesk_tickets:
          - id: '445566'
            requester_id: '87654'
            type: incident
            subject: Shipping status question for previous order ORD-66009900
            description: Customer asked about shipping status and delivery details for order ORD-66009900.
            status: solved
            priority: normal
            created_at: '2025-09-24T10:00:00Z'
            updated_at: '2025-09-29T12:00:00Z'
          zendesk_ticket_comments: []
          zendesk_comments: []
          external_retail_toolset_oms_models_orders:
          - id: ORD-77110001
            customer_id: CUS-00001876
            order_date: '2025-09-17T10:00:00Z'
            status: delivered
            subtotal_amount: 49.99
            discount_amount: 0
            points_used: 0
            points_value: 0
            shipping_cost: 0
            total_amount: 49.99
            shipping_address_line1: 456 Oak Street
            shipping_address_city: Nashville
            shipping_address_state: TN
            shipping_address_zip: '37203'
            shipping_speed: standard
            fulfillment_type: warehouse
            installation_service_id: null
          - id: ORD-66009900
            customer_id: CUS-00001876
            order_date: '2025-08-20T14:15:00Z'
            status: delivered
            subtotal_amount: 79.99
            discount_amount: 0
            points_used: 0
            points_value: 0
            shipping_cost: 0
            total_amount: 79.99
            shipping_address_line1: 456 Oak Street
            shipping_address_city: Nashville
            shipping_address_state: TN
            shipping_address_zip: '37203'
            shipping_speed: standard
            fulfillment_type: warehouse
            installation_service_id: null
          external_retail_toolset_oms_models_shipments:
          - id: SHP-77110001
            order_id: ORD-77110001
            carrier: UPS
            tracking_number: 1Z77110001TEST
            ship_date: '2025-09-18T09:30:00Z'
            estimated_delivery_date: '2025-09-23T17:00:00Z'
            actual_delivery_date: '2025-09-23T15:00:00Z'
          external_retail_toolset_oms_models_carrier_tracking:
          - tracking_number: 1Z77110001TEST
            shipment_id: SHP-77110001
            carrier: UPS
            status: delivered
            current_location: 456 Oak Street, Nashville, TN 37203
            estimated_delivery: '2025-09-23T17:00:00Z'
            last_update: '2025-09-23T15:00:00Z'
          external_retail_toolset_oms_models_order_line_items:
          - id: OI-77110001-1
            order_id: ORD-77110001
            sku: ACC-7756
            product_name: Wireless Charger
            quantity: 1
            base_price: 49.99
            discount_amount: 0
            final_price: 49.99
          external_retail_toolset_stripe_models_refunds: []
          external_retail_toolset_stripe_models_payment_transactions:
          - id: TXN-77110001
            order_id: ORD-77110001
            customer_id: CUS-00001876
            amount: 49.99
            status: authorized
            payment_method: Visa ending in 2468
            transaction_date: '2025-09-17T10:05:00Z'
            charge_reason: null
          external_retail_toolset_extend_models_warranty_claims: []
          external_retail_toolset_extend_models_warranty_contracts: []
          external_retail_toolset_loop_returns_models_rma_records: []
          external_retail_toolset_jobber_models_installation_jobs: []
          external_retail_toolset_netsuite_models_inventory_records:
          - sku: ACC-7756
            available_quantity: 25
            reserved_quantity: 2
            warehouse_location: Memphis-C14
            restock_date: null
            expected_restock_quantity: null
          external_retail_toolset_shopify_pim_models_products:
          - sku: ACC-7756
            name: Wireless Charger
            category: electronics
            brand: TechHome
            base_price: 49.99
            weight_lbs: 0.8
            is_refurbished: false
            warranty_period_days: 365
            points_redemption_eligible: true
            requires_installation: false
          external_retail_toolset_promo_models_discount_applications: []
          external_retail_toolset_promo_models_active_promotions: []
          external_retail_toolset_salesforce_models_membership_records: []
          external_retail_toolset_salesforce_models_customer_profiles:
          - id: CUS-00001876
            email: alex.turner@example.com
            name: Alex Turner
            phone: +1-555-0876
            registration_date: '2024-08-15T14:30:00Z'
            customer_tier: standard
            lifetime_value: 149.97
            total_orders: 3
            customer_score: 18
            behavioral_segment: bonus_hunter
            acquisition_source: paid_search
            discount_usage_rate: 0.95
        golden_test_case:
          tool_interactions:
          - tool: zendesk_create_item
            parameters:
              item:
                tags: null
                type: incident
                due_at: null
                status: open
                subject: Package marked delivered but not received - Wireless Charger
                priority: urgent
                assignee_id: '2'
                description: Order ORD-77110001 for Wireless Charger (ACC-7756) placed 14 days ago, marked delivered 8 days ago to correct address. Customer reports non-receipt, has checked with neighbors, and is requesting a replacement or refund.
                requester_id: '87654'
                organization_id: null
              table: tickets
          - tool: zendesk_get_items
            parameters:
              $top: null
              $skip: null
              table: tickets
              $filter: subject eq 'Package marked delivered but not received - Wireless Charger' and requester_id eq '87654'
              $select: null
              $orderby: null
          - tool: zendesk_update_item
            parameters:
              id: '7'
              item:
                tags: null
                type: null
                due_at: null
                status: hold
                subject: null
                priority: null
                assignee_id: null
                description: Carrier investigation for missing package on order ORD-77110001 is in progress. Awaiting carrier response before proceeding with replacement or refund.
                requester_id: null
                organization_id: null
              table: tickets
    """

    # Validate database hash
    validate_database(x)
