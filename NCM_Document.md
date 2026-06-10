# Normal Change Management (NCM) Document: k73 Agent Service

**Project Name:** k73 Agent Service
**Version:** 0.1.0
**Date:** 2024-05-24 (Generated)
**Scope:** Deployment and Operational Procedures for the FastAPI-based AI Agent service.

---

## 1. Project Overview

The k73 service is a containerized Python application built using FastAPI and the Google Agent Development Kit (ADK). Its primary function is to serve an AI Agent, handling conversational requests and logging user feedback. It utilizes Google Cloud Logging for persistence of feedback data and OpenTelemetry for monitoring.

## 2. Architecture Diagram

The system operates within a cloud environment, utilizing managed services for core infrastructure.

**Visual Representation:**

![Architecture Diagram](architecture.png)

**Key Components:**
*   **FastAPI App (k73 Service):** The entry point, handling API routing and managing the agent lifecycle via ADK integration.
*   **ADK Agent Core:** Contains the core business logic, tool definitions, and interaction patterns with the Large Language Model (LLM).
*   **Google GenAI:** The external LLM service providing the intelligence for the agent.
*   **Cloud Logging (GCL):** Used specifically to persist structured data from the `/feedback` endpoint.
*   **Cloud Storage (GCS):** Used for storing agent artifacts, logs, and state data.

## 3. Data Model and Entity Relationship Diagram (ERD)

The application does not use a traditional relational database for primary operations. Data persistence is handled via Google Cloud Logging for user feedback.

The primary data entity is the **Feedback Log**.

**Visual Representation:**

![Entity Relationship Diagram (Conceptual)](erd.png)

**Entity Details: Feedback Log**
This structure is captured and logged upon a successful POST request to the `/feedback` endpoint.

| Field Name | Data Type | Description | Source |
| :--- | :--- | :--- | :--- |
| `score` | FLOAT / INT | Numerical rating provided by the user (e.g., 1-5). | Request Body |
| `text` | VARCHAR | Optional text commentary from the user. | Request Body |
| `user_id` | UUID | Unique identifier for the user. | Auto-generated |
| `session_id` | UUID | Unique identifier for the conversation session. | Auto-generated |
| `log_type` | LITERAL | Fixed value: "feedback". | Static |
| `service_name`| LITERAL | Fixed value: "k73". | Static |

**Database Preparation Script:**
The file `deployment_prepare.sql` contains the DDL to create a conceptual `feedback_logs` table, which can be used to mirror this logged data into a relational database for advanced analytics if required. **This script must be executed manually against any target analytical database during deployment preparation.**

## 4. API Specification

The service exposes endpoints primarily inherited from the ADK framework, plus one custom endpoint for feedback collection.

### Base ADK Endpoints

| Path | Method | Description |
| :--- | :--- | :--- |
| `/run` | POST | Executes the agent synchronously. |
| `/stream` | POST | Executes the agent asynchronously, streaming the response. |
| `/manifest`| GET | Returns metadata and tool definitions for the agent. |

### Custom Endpoint: Feedback Collection

| Path | Method | Description |
| :--- | :--- | :--- |
| `/feedback` | POST | Logs structured user feedback into Google Cloud Logging. |

**Request Body (JSON, type `Feedback`)**
| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `score` | float or int | Yes | The user's rating. |
| `text` | string | No | Optional detailed feedback. |
| `user_id` | string (UUID) | No | Unique ID of the user. |
| `session_id` | string (UUID) | No | Unique ID of the session. |

**Response (200 OK)**
```json
{
  "status": "success"
}
```

## 5. Unit Testing Document

The project uses `pytest` for executing tests, configured via `pyproject.toml`.

**Test Structure & Scope:**
| Directory/File | Type | Purpose |
| :--- | :--- | :--- |
| `tests/unit/` | Unit | Isolates and verifies small code components (e.g., utility functions, data models). |
| `tests/integration/test_agent.py` | Integration | Tests the core agent logic, verifying its ability to correctly route requests, use tools, and interact with the GenAI framework. |
| `tests/integration/test_server_e2e.py` | End-to-End | Tests the FastAPI server setup, ensuring endpoints are reachable, and the ADK/FastAPI interaction is correct (e.g., testing `/run` or `/feedback`). |

**Test Execution SOP:**
1.  Ensure all development dependencies (listed in `pyproject.toml` dev group) are installed.
2.  Run the test suite using `pytest`.
3.  All tests must pass before merging to the main branch or deploying.

## 6. Standard Operating Procedure (SOP) for Deployment

This SOP assumes deployment to a container orchestration service like Google Cloud Run or GKE, using a CI/CD pipeline triggered by a Git merge.

| Step | Action | Tool/Artifact | Verification | Rollback Strategy |
| :--- | :--- | :--- | :--- | :--- |
| **1. Preparation** | Code is reviewed and merged to the main branch. | Git repository | CI/CD build pipeline initiated. | N/A |
| **2. Build Container** | Build the Docker image from the `Dockerfile` and push to the container registry. | `Dockerfile` | Image is available in the registry with a new version tag (e.g., `v0.1.1`). | Use previous stable image tag. |
| **3. DB Prep (Optional)**| **If setting up a mirror database for analytics:** Execute the DDL script to ensure the `feedback_logs` table exists. | `deployment_prepare.sql` | `feedback_logs` table is present in the target database. | Drop the newly created table if necessary. |
| **4. Deploy Service** | Deploy the new container image to the staging/production environment. | Deployment manifest (e.g., Kubernetes YAML, Cloud Run config) | Deployment status reports success (e.g., 100% traffic shifted). | Traffic is immediately shifted back to the previous stable version. |
| **5. Configure Env** | Ensure critical environment variables are correctly set for the new revision. | Environment Variables | `LOGS_BUCKET_NAME` is set; `ALLOW_ORIGINS` is configured. | N/A (requires hotfix deployment if wrong). |
| **6. Verification (Health)**| Verify service health and endpoint responsiveness. | Liveness/Readiness probes | Root path or `/manifest` returns HTTP 200 OK. | Rollback (Step 4). |
| **7. Verification (Function)**| Test core agent functionality and custom logging. | API client (cURL/Postman) | 1. `/run` request processes successfully. 2. `/feedback` POST request returns `{"status": "success"}` and a corresponding entry appears in Google Cloud Logging. | Rollback (Step 4). |

---
**Deployment Artifacts Summary:**
*   **Container Image:** Generated from `Dockerfile`.
*   **Database Schema:** Defined in `/home/student20/k73/deployment_prepare.sql`.
*   **Configuration:** Relies on environment variables (e.g., `LOGS_BUCKET_NAME`).
