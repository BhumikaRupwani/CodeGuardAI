# CodeGuardAI

AI-powered code security, software quality and developer intelligence platform.

[Live Application](https://codeguard-ai-frontend-zdnt.onrender.com)

## Overview

CodeGuardAI helps developers identify potential security
vulnerabilities, improve code quality, analyze GitHub
repositories and assess dependency security through a
unified developer dashboard.

## Key Features

- Professional developer dashboard
- Python and JavaScript static code analysis
- Security vulnerability detection
- GitHub repository scanning
- Security scoring and severity classification
- Dependency vulnerability scanning using OSV
- Dependency upgrade recommendations
- AI coding assistant
- Retrieval-augmented generation (RAG)
- Semantic search using sentence transformers
- Optional generative AI code review
- Software quality analytics
- Security reports and PDF export
- Repository scan history
- REST API with interactive documentation

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React, TypeScript, Vite |
| Styling | Tailwind CSS |
| Backend | Python, FastAPI |
| AI and NLP | Sentence Transformers, RAG |
| Semantic Model | all-MiniLM-L6-v2 |
| Repository Integration | GitHub API |
| Dependency Intelligence | OSV API |
| Code Analysis | Python AST, JavaScript pattern analysis |
| API Client | Axios |
| Testing | Pytest |
| Version Control | Git, GitHub |
| Deployment | Render |

## System Architecture

    React + TypeScript Frontend
                |
             REST API
                |
          FastAPI Backend
                |
        Developer Intelligence Engine
          |       |        |
       Security   AI    Dependencies
       Analysis   RAG   Intelligence
          |       |        |
       Python   Semantic   OSV API
       JavaScript Search   GitHub API

## Security Detection

### Python

- Potential SQL injection
- Command injection
- Hardcoded credentials
- Unsafe deserialization
- Weak cryptographic algorithms
- Insecure TLS configurations
- Unsafe temporary file creation
- Import alias resolution

### JavaScript

- Cross-site scripting patterns
- Unsafe dynamic code execution
- Potential command injection
- Hardcoded credentials
- Weak cryptographic algorithms
- Insecure TLS configurations
- Code quality issues

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/v1/health | System health |
| POST | /api/v1/analyze | Code analysis |
| POST | /api/v1/repository/analyze | Repository analysis |
| POST | /api/v1/assistant/chat | AI coding assistant |
| POST | /api/v1/dependencies/scan | Dependency scanning |
| POST | /api/v1/dependencies/repository | Repository dependency scanning |
| GET | /docs | Interactive API documentation |

## Testing

The project includes 221 passing automated tests covering
code analysis, security detection, repository scanning,
dependency intelligence, AI retrieval and API functionality.

Run the test suite:

    python -m pytest -q

## Deployment

The frontend and backend are hosted on Render.

Live application:
https://codeguard-ai-frontend-zdnt.onrender.com

## Current Limitations

- Static analysis uses heuristic detection rules.
- Repository scanning is subject to file and API limits.
- Security findings require developer review.
- External generative AI requires provider configuration.
- Security scores are indicative, not security certifications.

## Future Enhancements

- Advanced data-flow analysis
- Expanded programming language support
- Pull request automation
- Automated test generation
- Advanced repository-wide security analysis

## Project Status

Functional portfolio release with automated testing
and cloud deployment.

## License

See the LICENSE file for details.
