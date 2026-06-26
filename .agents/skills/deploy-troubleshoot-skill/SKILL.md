---
name: deploy-troubleshoot-skill
description: Deploy an ADK agent in GCP Agent Runtime following best practices and troubleshoot issues with the deployment
---

## When to use this skill
- When ask to deploy the current code
- When asked to troubleshoot issues with the deployment

## How to use it
1. Create a Cloud Build pipeline defintion to deploy the current agent in GCP Agent Runtime:
  - The Cloud Build pipeline shoud the current agent using "adk deploy" command and follow the best practices to deploy an agent in GCP Agent Runtime.
  - If this agent has been deployed previously, ensure you add the correct flags/arguments to UPDATE the current deployment rather than creating a duplicate resource.
2. Add missing configuration as flags to deploy command or inside the code to follow the best practices to deploy an agent in GCP Agent Runtime: 
  - Use Agent Identity instead of Service Account for authentication
  - If an agent was already deployed in Agent Runtime, add flags to update the current deployment instead of creating a new one
  - Control Costs with max_instances
  - If the agent executes code, ensure Agent Runtime Code Execution is enabled
  - Ensure Agent Platform Sessions are enabled when deploying in Agent Runtime but keep in memory sessions during local run
  - Ensure distributed tracing is enabled for the agent
3. Run the deployment using Cloud Build pipeline
4. If the deployment fails:
   - Do not guess the error. Use google-cloud-logging MCP server to fetch the exact error trace from Cloud Logging.
   - Analyze the root cause based on the logs.
   - Apply the necessary code or configuration fixes.
   - Re-run the deployment and confirm success.