# 🤝 Contributing to Arbitek Bot

Thank you for your interest in contributing! This document provides guidelines and instructions.

## 🌟 Ways to Contribute

- 🐛 Report bugs
- 💡 Suggest features
- 📝 Improve documentation
- 🔧 Submit code changes
- 🧪 Add tests
- 🎨 Improve UI/UX

## 🚀 Getting Started

### 1. Fork & Clone

```bash
# Fork on GitHub, then clone
git clone https://github.com/YOUR_USERNAME/arbitek-bot.git
cd arbitek-bot
```

### 2. Setup Development Environment

```bash
# Run setup script
./scripts/setup.sh

# Activate virtual environment
source venv/bin/activate

# Install dev dependencies
pip install -r requirements.txt
```

### 3. Create a Branch

```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/bug-description
```

## 📝 Development Guidelines

### Code Style

We use **Black** for formatting and **Ruff** for linting:

```bash
# Format code
black arbitek/

# Check linting
ruff check arbitek/

# Fix auto-fixable issues
ruff check --fix arbitek/
```

### Type Hints

Use type hints for all functions:

```python
from typing import Dict, Any, Optional

async def process_data(
    data: Dict[str, Any],
    user_id: Optional[str] = None
) -> Dict[str, Any]:
    """Process data with proper type hints"""
    pass
```

### Docstrings

Use Google-style docstrings:

```python
def calculate_risk(amount: float, factors: list) -> float:
    """
    Calculate risk score based on amount and factors.
    
    Args:
        amount: Transaction amount
        factors: List of risk factors
    
    Returns:
        Risk score between 0 and 1
    
    Raises:
        ValueError: If amount is negative
    """
    pass
```

### Logging

Use structured logging:

```python
import structlog

logger = structlog.get_logger()

logger.info("operation.start", user_id=user_id, task_id=task_id)
logger.error("operation.failed", error=str(e), task_id=task_id)
```

## 🧪 Testing

### Writing Tests

```python
# tests/test_workflow.py
import pytest
from arbitek.workflow.nodes import risk_validator_node

@pytest.mark.asyncio
async def test_risk_validator():
    """Test risk validator node"""
    state = {
        "task_id": "test_123",
        "input_data": {"amount": 10000}
    }
    
    result = await risk_validator_node(state)
    
    assert result["risk_validated"] is True
    assert result["risk_score"] is not None
```

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=arbitek tests/

# Run specific test file
pytest tests/test_workflow.py

# Run specific test
pytest tests/test_workflow.py::test_risk_validator
```

## 📦 Adding Dependencies

1. Add to `requirements.txt`
2. Document why it's needed
3. Pin versions for stability

```txt
# New dependency
new-package==1.2.3  # Used for XYZ functionality
```

## 🔄 Pull Request Process

### 1. Ensure Quality

- [ ] Code follows style guidelines
- [ ] All tests pass
- [ ] New tests added for new features
- [ ] Documentation updated
- [ ] No merge conflicts

### 2. Commit Messages

Use conventional commits:

```bash
feat: add new risk assessment algorithm
fix: resolve Redis connection timeout
docs: update API documentation
test: add tests for compliance checker
refactor: simplify workflow state management
```

### 3. Create Pull Request

- Clear title and description
- Reference related issues
- Include screenshots if UI changes
- Request review from maintainers

### PR Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Tests pass locally
- [ ] New tests added
- [ ] Manual testing completed

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] No breaking changes (or documented)
```

## 🐛 Reporting Bugs

### Before Reporting

- Check existing issues
- Verify it's reproducible
- Test on latest version

### Bug Report Template

```markdown
**Describe the bug**
Clear description of the bug

**To Reproduce**
Steps to reproduce:
1. Go to '...'
2. Click on '...'
3. See error

**Expected behavior**
What should happen

**Actual behavior**
What actually happens

**Environment**
- OS: [e.g., Ubuntu 22.04]
- Python version: [e.g., 3.11.5]
- Docker version: [e.g., 24.0.5]

**Logs**
```
Paste relevant logs
```

**Additional context**
Any other relevant information
```

## 💡 Feature Requests

### Feature Request Template

```markdown
**Problem Statement**
What problem does this solve?

**Proposed Solution**
How should it work?

**Alternatives Considered**
Other approaches you've thought about

**Additional Context**
Mockups, examples, references
```

## 🏗️ Architecture Decisions

For significant changes:

1. Open an issue for discussion
2. Propose architecture in detail
3. Get feedback from maintainers
4. Document decision in `/docs/adr/`

## 📚 Documentation

### Types of Documentation

- **Code comments**: For complex logic
- **Docstrings**: For all public functions
- **README**: For getting started
- **API docs**: Auto-generated from code
- **Guides**: In `/docs/` directory

### Documentation Standards

- Clear and concise
- Include examples
- Keep up-to-date with code
- Use proper markdown formatting

## 🔐 Security

### Reporting Security Issues

**Do not open public issues for security vulnerabilities!**

Email: security@arbitek.ai

Include:
- Description of vulnerability
- Steps to reproduce
- Potential impact
- Suggested fix (if any)

## 🎯 Priority Areas

Current focus areas for contributions:

1. **Testing**: Increase test coverage
2. **Documentation**: More examples and guides
3. **Performance**: Optimize workflow execution
4. **Monitoring**: Enhanced metrics and dashboards
5. **VLM Integration**: Improve FastVLM implementation

## 📞 Getting Help

- **Questions**: GitHub Discussions
- **Bugs**: GitHub Issues
- **Chat**: Discord (coming soon)
- **Email**: dev@arbitek.ai

## 🙏 Recognition

Contributors will be:
- Listed in CONTRIBUTORS.md
- Mentioned in release notes
- Credited in documentation

## 📜 Code of Conduct

### Our Pledge

We pledge to make participation in our project a harassment-free experience for everyone.

### Our Standards

**Positive behavior:**
- Using welcoming language
- Being respectful of differing viewpoints
- Gracefully accepting constructive criticism
- Focusing on what is best for the community

**Unacceptable behavior:**
- Trolling, insulting/derogatory comments
- Public or private harassment
- Publishing others' private information
- Other conduct which could reasonably be considered inappropriate

### Enforcement

Violations may result in:
1. Warning
2. Temporary ban
3. Permanent ban

Report violations to: conduct@arbitek.ai

## 📄 License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

**Thank you for contributing to Arbitek Bot! 🎉**
