# Data Generation Rules for Telecom Support Domain

## Overview
This document defines rules for generating realistic test data for the Telecommunications Support domain.

## Customer & Account Data

### Account Types
- **Individual/Residential**: 70% of accounts
- **Family Plans**: 25% of accounts (2-5 lines)
- **Small Business**: 5% of accounts (5-20 lines)

### Account Status Distribution
- **Active/Good Standing**: 80%
- **Past Due (1-19 days)**: 10%
- **Suspended (20-29 days past due)**: 5%
- **Collections (30+ days past due)**: 3%
- **Disconnected**: 2%

### Customer Demographics
- **Age Range**: 18-75 years
- **Geographic Distribution**: All 50 US states, concentrated in urban areas
- **Account Tenure**: 1 month to 15 years (mean: 3.5 years)

### Service Combinations
- **Wireless Only**: 40%
- **Home Internet Only**: 20%
- **Wireless + Home Internet**: 25%
- **Triple Play (Internet + TV + Phone)**: 10%
- **Wireless + Triple Play**: 5%

## Wireless Service Data

### Mobile Plans Distribution
- **Unlimited Plans**: 60% (single line, family, premium)
- **Tiered Data Plans**: 25% (5GB, 15GB, 30GB)
- **Prepaid Plans**: 15%

### Plan Pricing
- **Single Line Unlimited**: $60-$90/month
- **Family Unlimited (4 lines)**: $120-$180/month
- **Tiered Data Plans**: $30-$70/month
- **Prepaid**: $25-$55/month

### Data Usage Patterns
- **Light Users (<5GB/month)**: 30%
- **Moderate Users (5-20GB/month)**: 45%
- **Heavy Users (20-50GB/month)**: 20%
- **Power Users (>50GB/month)**: 5%

### Device Types
- **iPhone**: 45% (models: 13, 14, 15, SE)
- **Samsung Galaxy**: 30% (S22, S23, S24, A series)
- **Google Pixel**: 10% (6, 7, 8)
- **Other Android**: 10% (Motorola, OnePlus, etc.)
- **Basic/Feature Phones**: 5%

### Device Payment Status
- **Fully Paid**: 40%
- **Financing (1-24 months remaining)**: 50%
- **Leased**: 10%

## Home Services Data

### Internet Speed Tiers
- **Basic (25-50 Mbps)**: 20% - $40-$50/month
- **Standard (100-200 Mbps)**: 40% - $60-$75/month
- **Fast (300-500 Mbps)**: 30% - $80-$95/month
- **Gigabit (1000 Mbps)**: 10% - $100-$120/month

### Connection Types
- **Fiber**: 35% (fastest speeds, most reliable)
- **Cable**: 50% (moderate speeds)
- **DSL**: 15% (older areas, slower speeds)

### TV Service Distribution
- **No TV Service**: 60%
- **Basic TV Package**: 15% ($50/month)
- **Expanded Basic**: 15% ($75/month)
- **Premium Package**: 10% ($100-$150/month)

### Equipment
- **Modem (owned)**: 30%
- **Modem (rental)**: 70% ($10/month)
- **Router (owned)**: 40%
- **Router (rental)**: 60% ($5/month)
- **Cable Box**: One per TV service customer ($10/month per box)
- **DVR**: 40% of TV customers ($15/month)

## Billing Data

### Monthly Bill Ranges
- **Wireless Only (single line)**: $60-$120
- **Wireless Only (family 4 lines)**: $140-$200
- **Home Internet Only**: $50-$130
- **Wireless + Internet**: $120-$250
- **Triple Play**: $150-$300
- **Business Accounts**: $300-$2,000+

### Payment Methods
- **Auto-Pay Credit Card**: 45%
- **Auto-Pay Bank Account**: 25%
- **Manual Credit Card**: 20%
- **Manual Bank Account**: 8%
- **Other (check, cash at store)**: 2%

### Payment Patterns
- **On-Time (before due date)**: 75%
- **Within Grace Period (1-5 days late)**: 15%
- **Late (6-19 days)**: 7%
- **Very Late (20+ days)**: 3%

### Common Charges
- **Monthly Service**: Base plan cost
- **Device Payments**: $20-$40/month per device
- **Equipment Rental**: $5-$15/month
- **Taxes & Fees**: 15-25% of service charges
- **Late Fees**: $10 (if applicable)
- **Overage Charges**: $10-$15 per GB over limit
- **International Charges**: $0.25-$3.00 per minute (if no plan)
- **Activation Fees**: $30 per line (new lines only)

## Technical Issues Data

### Issue Type Distribution
- **Wireless Signal/Coverage**: 25%
- **Data Not Working**: 20%
- **Slow Internet Speeds**: 20%
- **No Internet Connection**: 15%
- **TV Service Issues**: 10%
- **Device Defects**: 5%
- **SIM Card Issues**: 3%
- **Other**: 2%

### Issue Severity
- **Critical (service completely down)**: 15%
- **Major (significant impairment)**: 30%
- **Moderate (intermittent issues)**: 40%
- **Minor (inconvenience)**: 15%

### Resolution Methods
- **Self-Service (restart, settings)**: 35%
- **Agent-Guided Troubleshooting**: 40%
- **Equipment Replacement**: 15%
- **Technician Dispatch**: 8%
- **Network Issue (no customer fix)**: 2%

### Network Outages (2% of customers at any time)
- **Duration**: 30 minutes to 8 hours (mean: 2 hours)
- **Scope**: Neighborhood, city, or regional
- **Causes**: Maintenance, equipment failure, weather, fiber cut

## Support Ticket Data

### Ticket Categories Distribution
- **Billing Inquiry**: 30%
- **Technical Support**: 35%
- **Service Change Request**: 15%
- **Device/Equipment**: 10%
- **Account Management**: 5%
- **Escalation/Complaint**: 3%
- **Fraud Investigation**: 2%

### Ticket Priority Distribution
- **P4 (Low)**: 35%
- **P3 (Normal)**: 45%
- **P2 (High)**: 15%
- **P1 (Critical)**: 5%

### Ticket Status Distribution
- **Open**: 25%
- **In Progress**: 35%
- **Waiting on Customer**: 15%
- **Waiting on Third Party**: 5%
- **Resolved**: 15%
- **Closed**: 5%

### Resolution Times (by priority)
- **P1 (Critical)**: 2-8 hours
- **P2 (High)**: 8-24 hours
- **P3 (Normal)**: 1-3 business days
- **P4 (Low)**: 3-7 business days

## Service Order Data

### Order Types
- **New Service Activation**: 20%
- **Device Upgrade**: 35%
- **Plan Change**: 25%
- **Add Line**: 10%
- **Equipment Replacement**: 8%
- **Disconnection**: 2%

### Order Status
- **Pending**: 15%
- **Processing**: 25%
- **Shipped**: 20%
- **Delivered**: 15%
- **Activated**: 20%
- **Cancelled**: 5%

### Shipping Times
- **Standard Shipping**: 3-5 business days (free)
- **Expedited Shipping**: 1-2 business days ($25)
- **Overnight Shipping**: Next business day ($45)

## Fraud & Security Data

### Fraud Indicators (3% of accounts)
- **Account Takeover Attempts**: 40%
- **Device Fraud (selling financed devices)**: 30%
- **Subscription Fraud (stolen identity)**: 20%
- **Refund Fraud (false claims)**: 10%

### Security Events
- **Failed Authentication (legitimate)**: 5% of interactions
- **Failed Authentication (suspicious)**: 0.5% of interactions
- **SIM Swap Requests**: 2% of accounts per year (50% legitimate, 50% fraud)
- **Port-Out Requests**: 3% of accounts per year (80% legitimate, 20% fraud prevention blocks)

## Time-Based Patterns

### Current Time Reference
All scenarios should use: **December 18, 2025, 10:00 UTC**

### Billing Cycles
- **Monthly billing**: 95% of customers
- **Prepaid (no bills)**: 5% of customers
- **Bill Generation**: 3-5 days before due date
- **Due Date**: Typically 20th-25th of month
- **Grace Period**: 5 days after due date

### Peak Contact Times
- **Monday 9am-11am EST**: Highest volume (post-weekend issues)
- **Weekdays 12pm-2pm EST**: Lunch break spike
- **Weekdays 5pm-7pm EST**: After work spike
- **Saturday 10am-2pm EST**: Weekend spike
- **Sunday & overnight**: Lowest volume

### Seasonal Patterns
- **Holiday Season (Nov-Dec)**: 40% increase in device orders
- **Back to School (Aug-Sep)**: 25% increase in new lines
- **Tax Season (Feb-Apr)**: 20% increase in payment arrangements
- **Summer (Jun-Aug)**: Higher international roaming usage

## Customer Behavior Profiles

### Profile 1: Tech-Savvy Young Professional (25-35 years)
- Unlimited data plan, latest iPhone/Pixel
- High data usage (30-50GB/month)
- Paperless billing, auto-pay enabled
- Home internet: 500 Mbps+, no TV service
- Rarely calls support, prefers chat/app
- Quick to upgrade devices

### Profile 2: Family Account (35-50 years)
- Family unlimited plan (4 lines)
- Mix of device types and ages
- Moderate data usage (10-25GB/month per line)
- Home internet + TV bundle
- Contacts support for billing questions, device help
- Cost-conscious, asks about promotions

### Profile 3: Budget-Conscious User (20-40 years)
- Tiered data plan or prepaid
- Older device, fully paid
- Low data usage (under 10GB/month)
- Home internet only, basic tier
- Price-sensitive, frequent plan comparisons
- Disputes charges, negotiates fees

### Profile 4: Senior Citizen (60-75 years)
- Basic or tiered plan, older device
- Very low data usage (under 5GB/month)
- Paper billing, manual payments
- Home internet: basic tier or DSL
- Landline phone service (20% of seniors)
- Needs patient tech support, step-by-step guidance
- Concerned about scams, security

### Profile 5: Small Business Owner (30-60 years)
- Multiple lines (5-15)
- Mix of smartphones and basic phones
- Business-critical services, low tolerance for downtime
- Dedicated internet, static IP
- Expects priority support
- Needs detailed billing for expense reports

## Realistic Data Elements

### Names
- Use diverse, culturally appropriate names
- Business accounts: Company name + contact person

### Addresses
- Real US city, state, ZIP combinations
- Appropriate street names for locations
- Service availability varies by location (fiber in cities, DSL in rural)

### Phone Numbers
- Valid US phone number format: (XXX) XXX-XXXX
- Area codes match customer location
- Ported numbers retain original area code

### Account Numbers
- Format: 9 digits (e.g., 123456789)
- PIN: 4 digits (for authentication)

### Device IMEI Numbers
- 15-digit identifier
- Must be valid checksum for realistic scenarios

### Order Numbers
- Format: 2-letter prefix + 8 digits (e.g., OR12345678)

### Ticket Numbers
- Format: 6-7 digit number (e.g., 1234567)

## Edge Cases & Special Scenarios

### Contract Situations
- **Under Contract**: 40% of wireless customers
- **Contract Length**: 24 or 36 months
- **Early Termination Fee**: $15 per month remaining
- **Contract End Behavior**: Auto-converts to month-to-month

### Promotional Pricing
- **New Customer Promotions**: 12-24 months
- **Device Promotions**: Bill credits over 24-36 months
- **Bundle Discounts**: $10-$30/month off
- **Loyalty Offers**: Varies, typically 6-12 months

### International Scenarios
- **Roaming Charges**: $2-$3 per MB data, $1-$3 per minute voice (without plan)
- **International Plans**: Day pass ($10/day) or monthly ($40-$100)
- **International Calls from US**: $0.25-$2.00 per minute (without plan)

### Military Scenarios (2% of customers)
- **Deployment**: Temporary suspension available ($10/month)
- **PCS (Permanent Change of Station)**: ETF waived with orders
- **Deployment Address**: APO/FPO addresses

### Deceased Account Holder (0.5% annually)
- Requires death certificate
- Account can transfer to authorized user or close
- Final bill and equipment return needed

## Data Relationship Rules

### Consistency Requirements
1. Customer's home services must be available at their address (fiber not everywhere)
2. Device payment amount must match device model and payment term
3. Bill amount must reflect all active services + fees + device payments
4. Data usage must not exceed plan limit (unless overages charged)
5. Ticket creation dates must be after related incident dates
6. Service orders must reflect account history (can't upgrade if suspended)
7. Network outage times must align with customer's location
8. International charges must align with usage patterns (roaming dates/destinations)

### Temporal Consistency
1. Account age must be reasonable (at least 1 month for most scenarios)
2. Device purchase date must be before or at account creation date for first device
3. Contract end dates must be 24-36 months from contract start
4. Promotional end dates must match promotion terms
5. Support tickets follow logical progression: created < updated < resolved < closed

