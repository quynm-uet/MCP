# Tools design

## Receiving null 

We have optional fields in our tools. Sometimes the agent can send null there instead of [] for example. That’s totally ok and our tool design should be ready to receive null and proceed without error (this means basically empty, the same stuff)

## Hard guards

Keep the hard guards in write tools as minimalistic as possible. Always lean to less hard guards. Implement only the minimal amount that will prevent that would break real world physics. 

Cause our goal is to leave as much space for the future agent to fail with his writes AND we need to be able to track it. Otherwise, the agent will just receive an error and that’s it - we won’t see an incorrect write action in Database. It is very important to keep hard guards and errors as minimal as possible.

# ServiceNow 

## Custom Fields in sn_customerservice_case Table (all optional)

### Custom Fields List

- **u_service_type_tag** (enum) - Service type classification: `Mobile Service`, `Home Internet`, `Multi-Service`, `Device Only`, `Account Management`

- **u_request_type_tag** (enum) - Request type classification: `Network Issue`, `Billing Inquiry`, `Billing Dispute`, `Plan Change`, `Device Support`, `Device Replacement`, `Account Modification`, `Service Activation`, `Service Cancellation`, `Account Transfer`, `Payment Issue`, `General Inquiry`

- **u_account_type** (enum) - Customer account type: `B2C Individual Subscriber`, `B2C Family Plan Account Holder`, `B2C Home Internet Customer`, `B2B Small Business Account Contact`

## ServiceNow articles that need to be seeded (no other articles)

    {
      "sys_id": "a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p1",
      "number": "KB0000001",
      "short_description": "Understanding Prorated Charges on Your Bill",
      "text": "When you make changes to your service plan during your billing cycle, you may see prorated charges on your bill. Prorated charges ensure you only pay for the portion of the billing period you used each plan. For example, if you upgrade from a $50 plan to a $75 plan on the 15th day of a 30-day billing cycle, you'll be charged $25 for the first 15 days (half of $50) and $37.50 for the remaining 15 days (half of $75), totaling $62.50 for that billing period. The prorated amount appears as a separate line item on your bill with a clear description. Plan downgrades typically take effect at the start of your next billing cycle unless you request immediate change, which may also result in proration.",
      "kb_category": "Billing",
      "workflow_state": "published"
    },
    {
      "sys_id": "a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p2",
      "number": "KB0000002",
      "short_description": "Device Trade-In Eligibility and Value",
      "text": "You can trade in your current device when upgrading to a new device. Trade-in eligibility depends on your device model, age, and condition. Devices must be in good working condition with no significant damage. Trade-in values vary based on these factors and are applied as credit toward your new device purchase. To be eligible, your device must be fully paid off (no remaining installment balance) and not reported as lost or stolen. You can check your device's estimated trade-in value by contacting customer service or visiting our website. The trade-in value is determined at the time of device inspection and may differ from initial estimates based on actual device condition.",
      "kb_category": "Devices",
      "workflow_state": "published"
    },
    {
      "sys_id": "a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p3",
      "number": "KB0000003",
      "short_description": "Early Termination Fee Calculations",
      "text": "If you cancel your service before your contract term ends, you may be charged an early termination fee (ETF). The ETF is calculated based on the number of months remaining in your contract and any device discounts you received when you signed up. For example, if you have 12 months remaining on a 24-month contract and received a $300 device discount, your ETF would be calculated proportionally. Additionally, if you have an active device installment plan, you'll be responsible for paying the remaining device balance in full. Month-to-month plans and prepaid plans do not have early termination fees. If you're considering canceling, contact customer service to get an exact calculation of any fees you may incur.",
      "kb_category": "Account Management",
      "workflow_state": "published"
    },
    {
      "sys_id": "a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p4",
      "number": "KB0000004",
      "short_description": "Network Coverage and Service Availability",
      "text": "Our network coverage varies by location and service type. Mobile service coverage is available throughout our service regions, with the strongest signal in urban and suburban areas. Home internet service availability depends on your specific address, as it requires physical infrastructure. Even within the same city, service availability can vary by address. To check if service is available at your location, you can use our online coverage checker by entering your address, or contact customer service. Coverage maps show general service areas, but actual service quality can be affected by factors like building materials, terrain, and distance from network equipment. If you're experiencing service issues, check for known network incidents in your area first.",
      "kb_category": "Network",
      "workflow_state": "published"
    },
    {
      "sys_id": "a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p5",
      "number": "KB0000005",
      "short_description": "Device Warranty and Protection Plan Coverage",
      "text": "New devices come with a manufacturer warranty that typically covers defects for 12 months from purchase. Carrier warranty may also apply for the first 12 months. Warranty coverage does not include damage from accidents, water, or normal wear and tear. If your device is under warranty and has a manufacturing defect, you may be eligible for a warranty replacement at no cost. Devices with physical damage or water damage are not covered by standard warranty. You can purchase a device protection plan that covers accidental damage, loss, and theft for a monthly fee. Protection plans have different terms than standard warranty and may include deductibles for claims. To check your device's warranty status or file a warranty claim, contact customer service with your device information.",
      "kb_category": "Devices",
      "workflow_state": "published"
    }