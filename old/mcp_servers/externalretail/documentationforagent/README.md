# Agent Documentation Directory

This directory contains reference documentation that an AI agent would have access to when helping customers with retail operations.

## Purpose

When customers use natural language to describe locations, products, or services, agents need to map these descriptions to internal system codes and identifiers. This documentation provides the necessary reference materials.

## Contents

- **store_locations_mapping.md** - Maps customer-facing store descriptions to internal store codes
- Additional reference materials may be added as needed

## Usage

Agents should consult these documents when:
1. Customers mention store locations using descriptive terms
2. Inventory searches require specific store codes
3. Mapping natural language to system identifiers is needed

## Example Workflow

```
Customer: "I'm shopping at your downtown store"
Agent: Check store_locations_mapping.md → "downtown store" = STORE-DTN-001
Agent: Use STORE-DTN-001 in inventory search tools
```

This approach ensures consistent and accurate mapping between customer language and system operations. 