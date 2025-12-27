# NON-NEGOTIABLE RULES, VERY IMPORTANT, PAY ATTENTION!!!!! MOST IMPORTANT INFORMATION BELOW

## CONTEXT

We are currently creating a full mock company setup to later evaluate AI agent, solving a lot of unique incoming requests. 

The Agent will have:

- Policy (basically a set of business rules / SoPs etc). You also have it.
- Primary App tools + additional tools from other company apps / systems 

With Policy + toolset any potential incoming user request will have only 1 correct solution path in terms of tools calls.

We have basically 2 LLMs, the agent himself, which can send text to the user and use tools and the user (LLM imitates user with clear prior instructions). They can only communicate via text in live step by step format, until the user finishes the conversation. We will later check if the agent fails to solve the request correctly and our goal is to make everything complex enough for him to fail from time to time. But there always should be a 1 clear correct solution. Time for both LLMs will be frozen during the conversation and explicitly stated in the agent policy, we don’t have ways to make user wait etc, also the agent can’t go to any other conversation, only chat with the user LLM and use tools. 

Also important to know - all tools will be connected to a mock DB. Initially the mock DB is empty. For each specific testcase we will add everything we need prior to running the exact testcase to the mock DB. 

## YOUR GOAL

Your goal is to create the seed data that is needed for specific scenario to play out. 

Scenario (query) will include specific details which define how exactly seed data needs to be formed. 

VERY IMPORTANT - you create data that is needed in the DB BEFORE the user-agent communication happens.

For example, if scenario says vip customer with order 7 days ago - you need to create proper seed data (correct user, correct order, other data connected to order if needed etc)

You have the Policy to properly understand what data can be needed and what data must be created.

## CORE CHALLENGES

VERY IMPORTANT: CURRENT DATE & TIME is 1 October 2025, 13:00 UTC (2025-10-01T13:00:00Z). You always create everything thinking about this date and time as CURRENT moment. So 7 days ago means 7 days ago from this date 2025-10-01T13:00:00Z

YOU ARE NOT THE AGENT SOLVING THE SCENARIO (QUERY). You are preparing the initial data that will allow to test the agent properly with this scenario

Some data can be not mentioned explicitely in the query, BUT it must be created, as it will be actually touched when agent will read different data. For example, if an order needs to be created, this means also the user must be created, product in product catalog must be created, line items must be created etc etc. ALWAYS THINK: Ok, which tables can be relevant to this scenario / query, which data must be present apart from the most obvious one?

Use Policy and initial DB to reason about which data needs to be created for this scenario to play out later between user and agent. 

Also, very important - all data must be in sync with each other. For example, same email for a person in Zendesk user table and in his account table etc. There must be no contradictions / mismatches 

## ADDITIONAL RULES

- NEVER SEED Zendesk Knowledge base articles (pre-seeded in system)

- ALWAYS create realistic data - realistic name, email etc. Never create unrealisitic "placeholder" data. Do not use placeholder emails like email@email.com. DATA must be realistic!! Do not use John Doe and similar names, don't use @customer.com or @email.com or customer@...

- If the scenario says there is NO prior ticket - DO NOT create a ticket in your seed data. If the scenario says there must be a prior ticket - create the ticket needed.

