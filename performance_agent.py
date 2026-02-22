import asyncio
import os

from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.messages import TextMessage
from autogen_ext.models.openai import OpenAIChatCompletionClient
from dotenv import load_dotenv
import os
import asyncio
from dotenv import load_dotenv
import os


INPUT_DIR = "input"
OUTPUT_DIR = "output"

os.makedirs(INPUT_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)


async def performance_planning_agent(model_client, requirement_text):

    agent = AssistantAgent(
        name="PerformancePlanningAgent",
        model_client=model_client,
        system_message="""
        You are a Senior Performance Architect.

        Analyze the requirement and extract:

        1. Performance SLAs (response time, TPS)
        2. Peak user load assumptions
        3. Critical transactions
        4. Data volume considerations
        5. Risk areas
        6. Environment requirements

        Provide structured output.
        """
    )

    message = TextMessage(content=requirement_text, source="user")
    result = await agent.run(task=message)

    return result.messages[-1].content

async def workload_modeling_agent(model_client, planning_output):

    agent = AssistantAgent(
        name="WorkloadModelingAgent",
        model_client=model_client,
        system_message="""
        You are a Performance Test Designer.

        Based on performance planning input:

        Create:
        - Load test model
        - Stress test model
        - Soak test model
        - Spike test model

        Define:
        - Users
        - Ramp-up
        - Duration
        - Think time
        - Pass/Fail criteria
        """
    )

    message = TextMessage(content=planning_output, source="planner")
    result = await agent.run(task=message)

    return result.messages[-1].content

async def script_generator_agent(model_client, workload_model):

    agent = AssistantAgent(
        name="ScriptGeneratorAgent",
        model_client=model_client,
        system_message="""
        You are a Performance Automation Engineer.

        Generate a k6 script based on workload model.

        Include:
        - Proper thresholds
        - Sleep/think time
        - Dynamic data handling
        - Proper grouping
        """
    )

    message = TextMessage(content=workload_model, source="designer")
    result = await agent.run(task=message)

    return result.messages[-1].content

async def performance_analysis_agent(model_client, result_summary):

    agent = AssistantAgent(
        name="PerformanceAnalysisAgent",
        model_client=model_client,
        system_message="""
        You are a Performance Analysis Expert.

        Analyze the test results and provide:

        - SLA validation
        - Bottleneck identification
        - Error pattern analysis
        - Resource usage correlation
        - Root cause hypothesis
        - Recommendations
        """
    )

    message = TextMessage(content=result_summary, source="executor")
    result = await agent.run(task=message)

    return result.messages[-1].content




async def main():

    # --------------------------------------------------
    # STEP 1: Save Requirement to File
    # --------------------------------------------------

    load_dotenv()

    model_client = OpenAIChatCompletionClient(
        model="gpt-4o",
        api_key=os.getenv("OPENAI_API_KEY")  # Explicit pass
    )

    requirement_text = """
    The system is an e-commerce platform.
    Expected 10,000 concurrent users during peak sale.
    Login and Checkout must respond within 2 seconds.
    """

    requirement_file = os.path.join(INPUT_DIR, "requirement.txt")

    with open(requirement_file, "w") as f:
        f.write(requirement_text)

    print("📄 Requirement saved.")


    # --------------------------------------------------
    # STEP 2: Read Requirement & Run Planning Agent
    # --------------------------------------------------
    with open(requirement_file, "r") as f:
        requirement_content = f.read()

    planning_output = await performance_planning_agent(
        model_client,
        requirement_content
    )

    planning_file = os.path.join(OUTPUT_DIR, "planning_output.txt")

    with open(planning_file, "w") as f:
        f.write(planning_output)

    print("📊 Planning Output saved.")


    # --------------------------------------------------
    # STEP 3: Read Planning File & Run Workload Agent
    # --------------------------------------------------
    with open(planning_file, "r") as f:
        planning_content = f.read()

    workload_model = await workload_modeling_agent(
        model_client,
        planning_content
    )

    workload_file = os.path.join(OUTPUT_DIR, "workload_model.txt")

    with open(workload_file, "w") as f:
        f.write(workload_model)

    print("📈 Workload Model saved.")


    # --------------------------------------------------
    # STEP 4: Read Workload File & Generate Script
    # --------------------------------------------------
    with open(workload_file, "r") as f:
        workload_content = f.read()

    script = await script_generator_agent(
        model_client,
        workload_content
    )

    script_file = os.path.join(OUTPUT_DIR, "performance_test.jmx")

    with open(script_file, "w") as f:
        f.write(script)

    print("📜 k6 Script saved.")
    print("🚀 Performance pipeline completed successfully.")


asyncio.run(main())