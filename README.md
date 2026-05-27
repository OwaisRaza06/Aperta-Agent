![Aperta Agent Logo](banner.png)

**Aperta is an AI-powered Open Source Onboarding Agent that helps developers discover repositories, understand unfamiliar codebases, find beginner-friendly issues, and make their first open-source contribution with confidence.**

Instead of generating solutions, Aperta acts as a mentor—guiding developers through repository architecture, contribution workflows, and issue-solving strategies while helping them learn along the way.

---

## 🎯 Why Aperta?

Getting started with open source is often difficult because developers struggle to:

* Find projects that match their skill level
* Understand large and unfamiliar codebases
* Identify beginner-friendly issues
* Know where to start reading the code
* Understand contribution workflows
* Gain confidence before submitting their first PR

Aperta solves these challenges by providing an AI-guided onboarding experience tailored to the developer's experience level.

---

## ✨ Features

### 🔍 Discover Trending Open Source Projects

Browse trending GitHub repositories and discover active projects looking for contributors.

### 🧠 Skill-Based Repository Recommendations

Complete a short assessment and receive repository recommendations based on:

* Programming language
* Experience level
* Open source familiarity

### 📂 Repository Analysis

Paste any GitHub repository URL and Aperta will:

* Analyze repository structure
* Filter irrelevant files
* Understand project architecture
* Generate a beginner-friendly onboarding report

### 📖 AI-Generated Getting Started Guide

Receive a personalized report covering:

* Project purpose
* Architecture overview
* Important files and folders
* Development setup
* Contribution workflow
* Recommended learning path

### 🏷️ Issue Difficulty Ranking

Aperta evaluates repository issues and ranks them from:

* Easy
* Medium
* Hard

based on your skill level.

### 💬 Context-Aware AI Mentor

The built-in AI mentor:

* Understands the repository context
* Understands selected GitHub issues
* Explains concepts and architecture
* Suggests debugging approaches
* Guides investigation

without directly solving the problem for you.

---

## 🏗️ Architecture

```text
User
 │
 ▼
Streamlit Frontend
 │
 ├── Skill Assessment
 ├── Repository Discovery
 ├── Issue Selection
 └── AI Mentor Chat
 │
 ▼
Python Backend
 │
 ├── GitHub API Integration
 ├── Repository Filtering
 ├── Context Preparation
 └── Session Management
 │
 ▼
Mistral Nemo (OpenRouter)
 │
 ├── Repository Analysis
 ├── Onboarding Reports
 ├── Issue Ranking
 └── Guided Mentoring
```

---

## ⚙️ Tech Stack

| Component        | Technology              |
| ---------------- | ----------------------- |
| Frontend         | Streamlit               |
| Backend          | Python                  |
| LLM              | Mistral Nemo            |
| API Provider     | OpenRouter              |
| Repository Data  | GitHub REST API         |
| State Management | Streamlit Session State |

---

## 🧹 Repository Context Optimization

Large repositories can overwhelm language models.

Aperta intelligently filters irrelevant files before sending repository information to the AI model.

### Excluded Files

#### Dependency Lock Files

```text
package-lock.json
yarn.lock
poetry.lock
```

#### Media & Binary Assets

```text
*.png
*.jpg
*.jpeg
*.gif
*.mp4
*.exe
*.dll
```

#### Environment Files

```text
.env
.gitignore
.git/
.vscode/
```

#### Generated Directories

```text
node_modules/
build/
dist/
__pycache__/
```

This allows the AI to focus on meaningful source code and documentation.

---

## 📸 Application Workflow

```text
Assess Skills
      │
      ▼
Get Repository Recommendations
      │
      ▼
Select or Paste Repository URL
      │
      ▼
Repository Analysis
      │
      ▼
Generate Getting Started Guide
      │
      ▼
Rank Open Issues
      │
      ▼
Choose an Issue
      │
      ▼
Launch AI Mentor
      │
      ▼
Submit First Contribution
```

---

## 🚀 Installation

### Clone Repository

```bash
git clone https://github.com/OwaisRaza06/Aperta-Agent.git

cd Aperta-Agent
```

### Create Virtual Environment

```bash
python -m venv venv
```

#### Windows

```bash
venv\Scripts\activate
```

#### Linux / macOS

```bash
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Configure Environment Variables

Create a `.env` file:

```env
OPENROUTER_API_KEY=your_openrouter_api_key
GITHUB_TOKEN=your_github_token
```

### Run Application

```bash
streamlit run app.py
```

---

## 🎮 Usage

### Step 1

Complete the developer skill assessment.

### Step 2

Select one of the recommended repositories or provide a GitHub repository URL.

### Step 3

Review the generated onboarding report.

### Step 4

Choose an issue recommended for your experience level.

### Step 5

Use the AI Mentor to understand:

* Project architecture
* Relevant files
* Debugging approaches
* Contribution workflow

### Step 6

Create and submit your first pull request.

---

## 🛡️ Educational Guardrails

Aperta is designed as a mentor rather than a coding copilot.

### ✅ Aperta Will

* Explain concepts
* Explain repository architecture
* Suggest investigation strategies
* Help understand issues
* Recommend files to inspect
* Teach Git and GitHub workflows

### ❌ Aperta Will Not

* Generate complete solutions
* Produce copy-paste fixes
* Write entire pull requests
* Solve issues on your behalf

The goal is to help developers learn and contribute independently.

---

## 🎯 Future Improvements

* Multi-language repository recommendations
* GitHub authentication
* Pull request review assistance
* Personalized learning paths
* Contributor progress tracking
* Team onboarding support
* Repository health analysis

---

## 🤝 Contributing

Contributions are welcome.

If you'd like to improve Aperta:

1. Fork the repository
2. Create a feature branch

```bash
git checkout -b feature/amazing-feature
```

3. Commit your changes

```bash
git commit -m "Add amazing feature"
```

4. Push to your branch

```bash
git push origin feature/amazing-feature
```

5. Open a Pull Request

---

## 📜 License

This project is licensed under the MIT License.

---

## 👨‍💻 Author

**Syed Muhammad Owais Raza**

Building tools that help developers learn faster, contribute confidently, and leverage AI effectively.

If Aperta helped you make your first open-source contribution, consider giving the repository a ⭐.
