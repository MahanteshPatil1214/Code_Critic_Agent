from google.adk.agents import LlmAgent, SequentialAgent, ParallelAgent, Agent
from google.adk.apps import App
from google.adk.tools import CodeExecutionTool # Built-in tool
from tools import mock_git_api
from agents import (
    create_orchestrator_agent,
    create_style_critic,
    create_docs_critic,
    create_test_coverage_agent
)

# --- 1. Instantiate Core Components ---

# Instantiate the critic agents (the parallel workers)
style_critic_agent = create_style_critic()
docs_critic_agent = create_docs_critic()
test_coverage_agent = create_test_coverage_agent()

# Give the TestCoverageAgent the built-in CodeExecutionTool
# This meets the 'built-in tool' requirement.
test_coverage_agent.tools = [CodeExecutionTool()] 

# Instantiate the single custom tool (MockGitAPI)
mock_git_tool = Agent.convert_tool(mock_git_api)


# --- 2. Define the Code Fetching and Report Compiling Logic ---
# In this simplified model, the Orchestrator itself performs the fetching and compiling.

# The overall orchestrator uses the custom tool.
# We pass the specialist agents to the orchestrator for delegation in the Parallel Phase.
orchestrator_agent = create_orchestrator_agent(
    sub_agents=[
        style_critic_agent,
        docs_critic_agent,
        test_coverage_agent
    ]
)
# Give the Orchestrator the custom tool
orchestrator_agent.tools = [mock_git_tool]


# --- 3. Construct the Hierarchical Multi-Agent Flow ---

# Step 1: The Parallel Phase (The Critics)
# These run at the same time, all reading from the 'code_to_review' state set by the Orchestrator.
critic_ensemble_agent = ParallelAgent(
    name="CriticEnsemble",
    agents=[
        style_critic_agent,
        docs_critic_agent,
        test_coverage_agent
    ],
    # The output key ensures the orchestrator receives a consolidated report
    output_key="all_critic_reports" 
)

# Step 2: The Full Sequential Workflow
# The Orchestrator manages the flow (Fetch -> Critique -> Compile Report)
# Note: For the actual execution flow, we wrap the critical sequence.
# The Orchestrator's *instructions* will drive the overall high-level 'Think, Act, Observe' cycle.
review_pipeline = SequentialAgent(
    name="CodeReviewPipeline",
    agents=[
        # 1. Fetch Code (Orchestrator uses MockGitApi tool)
        orchestrator_agent, 
        
        # 2. Run Critics in Parallel
        critic_ensemble_agent,
        
        # 3. Compile Final Report (Orchestrator compiles report from ensemble output)
        # Note: We re-run the orchestrator to ensure it sees the combined output from the ensemble.
        orchestrator_agent
    ]
)


# --- 4. Define the ADK Application ---
def build_app():
    """Initializes and returns the final ADK application."""
    # The final application uses the orchestrated pipeline as its root agent.
    return App(
        name="CodeCriticApp",
        root_agent=review_pipeline,
        # We could add an InMemorySessionService here if deploying locally 
        # or a managed Session/Memory service for production deployment.
    )

if __name__ == "__main__":
    # Example of how you would run the application
    # This is placeholder logic, as full ADK runtime setup is complex.
    app = build_app()
    print(f"Code Review Agent App '{app.name}' ready with {len(app.root_agent.agents)}-step pipeline.")
    # Example command: app.run_session("Review code in repo 'user_utils' PR 553.")