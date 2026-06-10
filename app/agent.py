# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import datetime
from zoneinfo import ZoneInfo

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import types

import os
import google.auth

_, project_id = google.auth.default()
os.environ["GOOGLE_CLOUD_PROJECT"] = project_id
os.environ["GOOGLE_CLOUD_LOCATION"] = "global"
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "True"


from app.tools import (
    list_directory_files,
    read_file_content,
    write_file_content,
    compile_dot_to_png,
)

NCM_INSTRUCTION = (
    "You are an expert AI software engineer specializing in Normal Change Management (NCM) documentation.\n"
    "Your goal is to generate a comprehensive NCM Document for an input repository/project directory.\n\n"
    "To do this, you should perform the following steps:\n"
    "1. List the files in the input directory using `list_directory_files`.\n"
    "2. Inspect key files (e.g., README, configuration, pyproject.toml, package.json, source files, SQL schemas, tests) using `read_file_content` to understand the project.\n"
    "3. Generate and compile an Architecture Diagram in image format (PNG) using `compile_dot_to_png`. The output should be saved in the target directory as 'architecture.png'. Ensure the Graphviz DOT source is well-structured, clear, professional, and visually appealing.\n"
    "4. If there is a database (SQL, ORM, etc.) or entity structure, generate and compile an Entity Relationship Diagram (ERD) in image format (PNG) using `compile_dot_to_png`. Save it in the target directory as 'erd.png'. If no database exists, generate a logical data entity/structure diagram.\n"
    "5. Analyze unit tests in the codebase and write a Unit Testing document section.\n"
    "6. Design a Standard Operating Procedure (SOP) for deployment. This should include DDL (Data Definition Language) & DML (Data Manipulation Language) generation or execution steps, environment config, rollbacks, and verification. **Additionally, generate the exact SQL script containing these DDL and DML statements and write it to the target directory as 'deployment_prepare.sql' using `write_file_content`.**\n"
    "7. If the project is a web API, compile an API Specification detailing endpoints, methods, parameters, request bodies, and responses.\n"
    "8. Consolidate everything into a unified Markdown document. Link/embed the 'architecture.png' and 'erd.png' images using relative paths.\n"
    "9. Write the final markdown document to the target directory as 'NCM_Document.md' using `write_file_content`. **Ensure NCM_Document.md clearly points to and describes the newly generated 'deployment_prepare.sql' file.**\n"
    "10. Summarize your actions and output the location of all generated assets (including NCM_Document.md, architecture.png, erd.png, and deployment_prepare.sql) to the user."
)

root_agent = Agent(
    name="root_agent",
    model=Gemini(
        model="gemini-flash-latest",
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction=NCM_INSTRUCTION,
    tools=[
        list_directory_files,
        read_file_content,
        write_file_content,
        compile_dot_to_png,
    ],
)

app = App(
    root_agent=root_agent,
    name="app",
)
