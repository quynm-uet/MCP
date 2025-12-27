# Data Generation Rules for NeoBank Support Domain

## Overview
This document defines rules for generating realistic test data for the NeoBank Support domain.

## Customer Data

### Customer Profiles
- **Age Range**: 18-75 years
- **Account Types**: Checking, Savings, or both
- **Account Status**: Active (90%), Frozen (5%), Closed (5%)
- **Geographic Distribution**: All 50 US states
- **Email Format**: realistic email addresses (gmail, yahoo, outlook, custom domains)
- **Phone Format**: Valid US phone numbers with area codes

### Account Balances
- **Checking Accounts**: $0 - $50,000 (mean: $3,500)
- **Savings Accounts**: $0 - $100,000 (mean: $12,000)
- **Distribution**: 30% under $1,000, 50% between $1,000-$10,000, 20% over $10,000

## Transaction Data

### Transaction Types
- **Debit Card Purchase**: 60% of transactions
- **ATM Withdrawal**: 15% of transactions
- **ACH Transfer**: 10% of transactions
- **Direct Deposit**: 8% of transactions
- **Bill Payment**: 5% of transactions
- **Wire Transfer**: 2% of transactions

### Transaction Amounts
- **Debit Card**: $5 - $500 (mean: $45)
- **ATM Withdrawal**: $20 - $500 (mean: $120)
- **ACH Transfer**: $50 - $5,000 (mean: $800)
- **Direct Deposit**: $500 - $5,000 (mean: $2,200)
- **Wire Transfer**: $1,000 - $50,000 (mean: $8,000)

### Merchant Categories
- Groceries (25%)
- Restaurants (20%)
- Gas Stations (15%)
- Online Retail (15%)
- Utilities (10%)
- Entertainment (8%)
- Healthcare (4%)
- Other (3%)

### Transaction Timing
- **Weekday**: 70% of transactions
- **Weekend**: 30% of transactions
- **Peak Hours**: 8am-10am, 12pm-2pm, 5pm-8pm
- **Monthly Pattern**: Higher volume around paydays (1st and 15th)

## Card Data

### Card Status Distribution
- **Active**: 85%
- **Frozen**: 10%
- **Expired**: 3%
- **Lost/Stolen**: 2%

### Card Types
- Standard Debit Card: 80%
- Premium Debit Card: 15%
- Virtual Card: 5%

### Card Limits
- **Daily ATM Withdrawal**: $500 (can be customized $200-$2,000)
- **Daily Purchase Limit**: $3,000 (can be customized $1,000-$10,000)
- **PIN Attempts**: Max 3 before lock

## Support Ticket Data

### Ticket Categories Distribution
- **Account Inquiry**: 30%
- **Transaction Dispute**: 25%
- **Card Issue**: 20%
- **Technical Support**: 15%
- **Fraud Investigation**: 5%
- **Account Closure**: 3%
- **Other**: 2%

### Ticket Priority Distribution
- **Low**: 40%
- **Normal**: 45%
- **High**: 12%
- **Urgent**: 3%

### Ticket Status Distribution
- **Open**: 30%
- **In Progress**: 35%
- **Waiting for Customer**: 15%
- **Resolved**: 18%
- **Closed**: 2%

### Resolution Times
- **Low Priority**: 3-5 business days
- **Normal Priority**: 1-3 business days
- **High Priority**: 4-24 hours
- **Urgent**: 1-4 hours

## Fraud Patterns

### Fraud Indicators (5% of transactions should have fraud risk)
- **Geographic Anomaly**: Transaction in location distant from customer's usual location
- **Unusual Amount**: Transaction amount significantly higher than customer's average
- **Velocity**: Multiple transactions in short time period
- **Merchant Type**: Transaction at high-risk merchant category
- **Test Transactions**: Small transaction followed by large transaction

### Fraud Case Scenarios
- **Card Not Present Fraud**: 40% of fraud cases
- **Lost/Stolen Card**: 30% of fraud cases
- **Account Takeover**: 20% of fraud cases
- **ATM Skimming**: 10% of fraud cases

## Compliance Scenarios

### Regulation E Cases
- Customer reports unauthorized transaction
- Transaction amounts: $50 - $2,000
- Report timing: Within 60 days of statement date
- Provisional credit issued: 10 business days

### AML Red Flags (2% of transactions)
- Large cash deposits ($5,000+)
- Frequent wire transfers to foreign countries
- Structuring patterns (multiple transactions under $10,000)
- Sudden high-value transactions inconsistent with customer profile

## Customer Behavior Patterns

### Typical Customer Profiles

**Profile 1: Young Professional (25-35 years)**
- High debit card usage (online shopping, restaurants)
- Moderate savings balance ($5,000-$15,000)
- Regular direct deposits
- Tech-savvy, uses mobile app frequently

**Profile 2: Family Account (35-50 years)**
- Mixed transaction types
- Higher balances ($10,000-$50,000)
- Regular bill payments
- Occasional large purchases (home improvement, education)

**Profile 3: Retiree (60-75 years)**
- Lower transaction volume
- Higher savings balance
- Regular monthly deposits (pension, social security)
- Prefers traditional banking methods

**Profile 4: Student (18-25 years)**
- Low balances (under $2,000)
- Irregular income (part-time work)
- High small-value transactions
- ATM usage near campus locations

## Time-Based Scenarios

### Current Time Reference
All scenarios should use: **December 18, 2025, 10:00 UTC**

### Recent Activity Windows
- **Last 24 hours**: High priority for dispute investigation
- **Last 7 days**: Typical inquiry window
- **Last 30 days**: Standard transaction review period
- **Last 90 days**: Maximum agent visibility for transactions

## Edge Cases and Special Scenarios

### Overdraft Situations (10% of checking accounts)
- Overdraft amount: -$5 to -$500
- Overdraft fees: $25 per transaction (max 3 per day)
- Pending transactions causing overdraft

### Card Replacement Scenarios
- Lost card: 50%
- Stolen card: 30%
- Damaged card: 15%
- Compromised (merchant breach): 5%

### Account Closure Requests
- Reason: Moving to another bank (40%)
- Reason: Dissatisfied with service (25%)
- Reason: Financial consolidation (20%)
- Reason: Deceased account holder (10%)
- Reason: Other (5%)

## Realistic Data Elements

### Names
- Use diverse, culturally appropriate names
- Include common American names across ethnicities

### Addresses
- Real US city, state, ZIP combinations
- Appropriate street names for locations

### Merchant Names
- Use realistic merchant names (e.g., "Safeway #4523", "Shell Gas Station", "Amazon.com")
- Include merchant location (city, state)

### Transaction Descriptions
- Clear, realistic descriptions (e.g., "DEBIT CARD PURCHASE - STARBUCKS #8472 SEATTLE WA")
- Include date, time, and merchant ID where appropriate

## Data Relationships

### Consistency Rules
1. Customer's transactions must match their location (most transactions near home address)
2. Card transactions must reference valid card associated with customer
3. Ticket creation dates must be after related transaction dates
4. Account balances must reflect transaction history
5. Customer age must be consistent with account opening date (minimum 18 years at opening)

### Temporal Consistency
1. Pending transactions show current date/time
2. Posted transactions show historical dates
3. Card expiration dates are future dates (1-4 years out)
4. Support ticket timestamps follow logical sequence (created < updated < resolved)

