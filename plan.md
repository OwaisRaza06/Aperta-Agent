# Open Source Onboarding Agent

### AI Mentor for First-Time Open Source Contributors

---

# Overview

The **Open Source Onboarding Agent** is an AI-powered mentor designed to guide developers from **zero knowledge of a repository** to their **first successful open-source contribution**.

Unlike code-generation copilots, this system acts as a **teacher and mentor**, helping users understand repositories, identify beginner-friendly issues, and learn how to contribute independently.

---

# Core Technology Stack

| Layer            | Technology                        |
| ---------------- | --------------------------------- |
| Frontend         | Streamlit                         |
| Backend Logic    | Pure Python                       |
| LLM              | Mistral Nemo (via OpenRouter API) |
| Data Source      | GitHub REST API                   |
| State Management | Streamlit Session State           |
| HTTP Requests    | Python Requests Library           |

---

# Context Optimization & Repository Filtering

## Problem

Blindly injecting an entire repository into an LLM rapidly consumes context window capacity and reduces reasoning quality.

Before sending repository information to Mistral Nemo, the system must perform aggressive filtering to remove irrelevant files and directories.

---

## Files to Exclude

### Dependency Lock Files

```text
package-lock.json
yarn.lock
poetry.lock
```

### Media & Binary Assets

```text
*.png
*.jpg
*.jpeg
*.gif
*.svg
*.mp4
*.mov
*.exe
*.dll
*.bin
```

### Environment & Hidden Files

```text
.env
.gitignore
.git/
.vscode/
```

### Build & Generated Directories

```text
node_modules/
dist/
build/
__pycache__/
coverage/
```

---

## Repository Processing Flow

```text
Repository URL
      ↓
Fetch File Tree
      ↓
Apply Filtering Rules
      ↓
Generate Lightweight Structure
      ↓
Extract README.md
      ↓
Send Context to Mistral Nemo
      ↓
Generate Onboarding Report
```

---

# Application Architecture

---

## State Management

Use:

```python
st.session_state
```

to persist:

* User skill profile
* Selected repository
* Repository analysis
* Active issue
* Chat history
* Generated onboarding reports

---

## Navigation

Use one of:

```python
st.navigation()
```

or

```python
st.sidebar.radio()
```

for seamless navigation between:

1. Home
2. Dashboard
3. Chat

Navigation must preserve all session state data.

---

## GitHub Integration

### Repository Discovery

Use:

```http
GET /search/repositories
```

to discover repositories.

### Issue Retrieval

Use:

```http
GET /repos/{owner}/{repo}/issues
```

to fetch open issues.

Implementation:

```python
requests.get(...)
```

---

# Page 1 — Home

## Objective

Provide immediate value by showcasing trending repositories.

---

## Functionality

Fetch the **Top 10 Most Starred Repositories**

Criteria:

* Created within the last 24 hours OR
* Updated within the last 24 hours

Source:

```http
GitHub Search API
```

---

## UI Components

### Option 1: DataFrame

```python
st.dataframe(...)
```

Display:

| Repository | Stars | Language |
| ---------- | ----- | -------- |

---

### Option 2: Metric Cards

Using:

```python
st.columns(...)
```

Show:

* Repository Name
* Star Count
* Primary Language

---

# Page 2 — Dashboard

## Objective

Evaluate the user and identify repositories suited to their current skill level.

---

## Section 1: Skill Evaluation

### User Questionnaire

Collect information such as:

* Primary programming language
* Experience level
* Git knowledge
* Open source experience

---

### Example Output

```text
Beginner Python Developer
```

or

```text
Intermediate JavaScript Developer
```

Store result in:

```python
st.session_state.skill_level
```

---

## Section 2: Repository Recommendations

Based on:

* Preferred language
* Experience level

Query GitHub API and display:

```text
3 curated repositories
```

that are suitable for the user's skill level.

---

## Section 3: Custom Repository Ingestion

### Input

```python
st.text_input()
```

Allow users to paste:

```text
https://github.com/owner/repository
```

---

## Section 4: Repository Analysis

When a repository URL is submitted:

### Step 1

Fetch repository structure.

### Step 2

Apply filtering strategy.

### Step 3

Provide cleaned repository context to Mistral Nemo.

### Step 4

Generate a detailed onboarding report.

---

## Getting Started Report

The generated report should include:

### Repository Purpose

* What the project does
* Target users

### Architecture Overview

* Main folders
* Key modules
* Entry points

### Development Setup

* Installation steps
* Running locally

### Contribution Workflow

* Branching strategy
* Pull request process

### Suggested Learning Path

Recommended files to read in order.

### First Contribution Guide

A step-by-step path to making the first contribution.

---

## Section 5: Issue Difficulty Ranking

### Workflow

1. Fetch open issues.
2. Send issues to Mistral Nemo.
3. Include user skill level.
4. Rank issues by difficulty.

---

### Output Format

| Rank | Issue              | Difficulty | Reason                      |
| ---- | ------------------ | ---------- | --------------------------- |
| 1    | Fix typo in docs   | Easy       | Documentation-only          |
| 2    | Improve validation | Medium     | Requires code understanding |
| 3    | Refactor API layer | Hard       | Cross-module changes        |

---

### Interaction

Each issue row should contain:

```python
st.button("Work On This Issue")
```

Selecting an issue stores it in session state.

---

# Page 3 — AI Mentor Chat

## Objective

Provide an interactive coding mentor that teaches contributors how to solve issues without directly writing solutions.

---

## Design Philosophy

The assistant acts as:

✅ Mentor

✅ Teacher

✅ Guide

❌ Code Generator

❌ Copy-Paste Solution Provider

---

## Chat UI

Use Streamlit chat components:

```python
st.chat_message()
```

```python
st.chat_input()
```

---

# Context Loading Strategy

Before the first message:

Load the following into the system prompt:

### Repository README

Provides project understanding.

### Repository Structure

Provides architectural awareness.

### Contribution Guidelines

If available.

### Ethics Guardrails

Strict rules preventing direct code generation.

---

## Guardrails

The assistant must:

### Allowed

* Explain concepts
* Explain repository architecture
* Suggest debugging strategies
* Guide investigation steps
* Recommend files to inspect
* Ask leading questions
* Teach Git workflows

### Forbidden

* Writing complete solutions
* Producing copy-paste patches
* Generating full implementations
* Solving issues on behalf of the user

---

# Dynamic Issue Context Injection

## Trigger

User clicks:

```python
Work On This Issue
```

on the Dashboard.

---

## Process

### Step 1

Fetch:

* Issue title
* Issue description
* Issue comments

---

### Step 2

Append content to:

```python
st.session_state.chat_history
```

---

### Step 3

Mark issue as:

```python
st.session_state.active_issue
```

---

## Result

The next user message automatically includes:

* Repository context
* Issue details
* Discussion history
* User skill profile

allowing the AI mentor to provide highly contextual guidance.

---

# End-to-End User Flow

```text
Open Application
       ↓
View Trending Repositories
       ↓
Complete Skill Assessment
       ↓
Receive Repository Recommendations
       ↓
Select or Paste Repository
       ↓
Repository Analysis Generated
       ↓
Issue Difficulty Ranking Produced
       ↓
Choose an Issue
       ↓
Launch AI Mentor Chat
       ↓
Receive Guided Assistance
       ↓
Submit First Pull Request
```

---

# Success Criteria

The project succeeds when a developer can:

1. Discover a suitable repository.
2. Understand repository structure.
3. Identify beginner-friendly issues.
4. Learn contribution workflows.
5. Complete their first pull request.
6. Gain confidence contributing to open source independently.

The AI should function as a **mentor that teaches contributors how to solve problems**, rather than a copilot that solves them automatically.
