---
name: multi-agent-skill
description: Help assessing current multi agent architecture and provide suggestions for improvement

## When to use this skill
- Use when asked to analyse the current multi agent pattern adopted 
- When asked to provide suggestion on what other patterns can be adopted to improve the current multi agent architecture

## How to use it

- Analyze what ADK multi agent pattern is currently being used in the code
- Use browser subagent to analyze to review the latest ADK patterns at https://adk.dev/workflows/ and https://adk.dev/graphs/ (e.g., SequentialAgent, LoopAgent, ParallelAgent, Coordinator Dispatcher, Workflow). https://adk.dev/workflows/ and https://adk.dev/graphs/ amongst SequentialAgent, LoopAgent, ParallelAgent, Coordinator Dispatcher, Workflow and others
- Analyze the use case and identify if another pattern can be more efficient such as moving from dynamic routing (like LlmAgent acting as a Coordinator or Supervisor) to more deterministic/static workflows (graphs) 
- Provide suggestion on how to migrate
- Summarize the biggest architectural changes that will need to be made to adopt the new pattern
- Explicitly explain the benefits and tradeoffs of adopting the new pattern
- Use browser subagent to analyze https://github.com/google/adk-python/tree/main/contributing/samples/workflows as a reference to ground your code suggestions