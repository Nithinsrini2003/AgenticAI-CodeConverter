from google.adk.agents import LlmAgent
from .tools import code_to_code


root_agent = LlmAgent(
    name="dotnet_to_java_agents",
    model="gemini-3-pro-preview",
    tools=[code_to_code],
)
