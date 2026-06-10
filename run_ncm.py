import asyncio
import os
import sys

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

# Add current directory to path to ensure app imports work correctly
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app.agent import root_agent


async def main():
    if len(sys.argv) < 2:
        print("Usage: uv run python run_ncm.py <project_directory>")
        sys.exit(1)

    project_dir = os.path.abspath(sys.argv[1])
    if not os.path.exists(project_dir):
        print(f"Error: Directory does not exist: {project_dir}")
        sys.exit(1)

    print(f"Initializing NCM Document Generation for: {project_dir}")
    print("Creating temporary session and runner...")

    session_service = InMemorySessionService()
    session_id = "ncm_gen_session"
    await session_service.create_session(
        app_name="app", user_id="user", session_id=session_id
    )

    runner = Runner(agent=root_agent, app_name="app", session_service=session_service)

    prompt = (
        f"Please analyze the project located at '{project_dir}' and generate a complete Normal Change Management (NCM) Document "
        "including:\n"
        "1. Architecture diagram (compiled as 'architecture.png' in that directory).\n"
        "2. Unit testing document (integrated into NCM_Document.md).\n"
        "3. Standard Operating Procedure (SOP) of deployment (integrated into NCM_Document.md).\n"
        "4. Entity relationship diagram (compiled as 'erd.png' in that directory).\n"
        "5. API specification if it is a web API.\n"
        "6. An independent deployment preparation SQL script file containing DDL/DML written to 'deployment_prepare.sql' in that directory.\n\n"
        "Consolidate everything into a unified 'NCM_Document.md' in the same directory, embedding the generated diagrams and clearly referencing the newly generated 'deployment_prepare.sql' file."
    )

    print("\nRunning the Change Management documentation agent...")
    print(
        "This will recursively analyze files, generate diagrams, compile images, and write the final document.\n"
    )

    last_author = None
    async for event in runner.run_async(
        user_id="user",
        session_id=session_id,
        new_message=types.Content(
            role="user", parts=[types.Part.from_text(text=prompt)]
        ),
    ):
        # Format printing by agent name
        if event.author and event.author != last_author:
            if event.author != "user":
                print(f"\n[{event.author}] ", end="", flush=True)
            last_author = event.author

        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    print(part.text, end="", flush=True)

        calls = event.get_function_calls()
        if calls:
            for call in calls:
                print(
                    f"\n  ↳ [Tool Call] Executing: {call.name}",
                    flush=True,
                )

    print("\n\nNormal Change Management Generation completed!")


if __name__ == "__main__":
    asyncio.run(main())
