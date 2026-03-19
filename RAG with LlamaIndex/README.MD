🤖 DevDocs Agentic RAG
Hybrid Knowledge Layer for Agentic Coding Workflows
📖 Overview
In modern development, AI agents like Cursor, Claude Code, and Kiro generate a wealth of documentation (.md files) across different directories. As a project grows, keeping track of technical decisions, UI rules, and system constraints becomes a challenge.

DevDocs Agentic RAG is a sophisticated system that aggregates documentation from multiple AI coding tools into a single, queryable intelligence layer. It doesn't just "search" — it understands the difference between a general question and a strict technical rule.

🏗️ Architecture & Features
1. Event-Driven Workflow
The system is built using LlamaIndex Workflows, moving away from linear chains to a stateful, event-driven architecture.

Modular Steps: Each stage (Loading, Indexing, Routing) is a discrete step triggered by events.

Validation: Built-in checks for low-confidence results or empty contexts to ensure reliability.

2. Hybrid Retrieval (Semantic + Structured)
Most RAG systems fail at listing all decisions or finding time-specific data. This project solves that via:

Vector Search: Using Cohere Embeddings and Pinecone for contextual questions (e.g., "How does the auth work?").

Structured Extraction: A specialized pipeline that extracts Decisions, Rules, and Warnings into a structured JSON/DB format for precise querying (e.g., "List all DB changes from last week").

3. Smart Routing
A Router Agent analyzes the user's intent to decide whether to perform a semantic vector search or a structured data retrieval, ensuring the most accurate response type.

🛠️ Tech Stack
Orchestration: LlamaIndex & LlamaAgents

Embeddings: Cohere AI

Vector Store: Pinecone

Database: MongoDB (for extracted structured data)

UI: Gradio

Language: Python

🚀 Getting Started
Prerequisites
Python 3.10+

API Keys for Cohere, Pinecone, and your chosen LLM (OpenAI/Anthropic).

Installation
Bash
git clone https://github.com/your-username/devdocs-rag.git
cd devdocs-rag
pip install -r requirements.lock
Usage
Place your .cursor, .claude, or .kiro folders in the data/ directory.

Run the indexing pipeline: python indexer.py

Launch the UI: python app.py

📊 Example Queries
Semantic: "What is the general philosophy behind our UI components?"

List-based: "Give me a list of all technical decisions made regarding the database."

Time-based: "What warnings were added in the last 7 days?"

🔍 Reflection & Future Work
Current Limitation: Real-time syncing with file changes (planned for v2).

Next Steps: Implementing a "Re-ranking" step to further improve semantic search precision.