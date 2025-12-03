# Contributing to VibeScribe 🎙️

First off, thank you for considering contributing to VibeScribe! It's people like you that make VibeScribe such a great tool.

## 📋 Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [How Can I Contribute?](#how-can-i-contribute)
- [Development Setup](#development-setup)
- [Style Guidelines](#style-guidelines)
- [Commit Messages](#commit-messages)
- [Pull Requests](#pull-requests)

## 📜 Code of Conduct

This project and everyone participating in it is governed by our Code of Conduct. By participating, you are expected to uphold this code. Please report unacceptable behavior to the project maintainers.

## 🚀 Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/your-username/VibeScribe.git`
3. Create a new branch: `git checkout -b feature/your-feature-name`
4. Make your changes
5. Push to your fork: `git push origin feature/your-feature-name`
6. Create a Pull Request

## 🤝 How Can I Contribute?

### 🐛 Reporting Bugs

Before creating bug reports, please check existing issues to avoid duplicates. When you create a bug report, include:

- **Clear title and description**
- **Steps to reproduce**
- **Expected behavior**
- **Actual behavior**
- **Screenshots** (if applicable)
- **System information** (OS, Python version, etc.)

### 💡 Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues. When creating an enhancement suggestion, include:

- **Clear title and description**
- **Use case** - Explain why this enhancement would be useful
- **Possible implementation** - If you have ideas on how to implement it
- **Alternatives** - Any alternative solutions or features you've considered

### 🔧 Your First Code Contribution

Unsure where to begin? Look for these labels:

- `good first issue` - Good for newcomers
- `help wanted` - Extra attention needed
- `documentation` - Improvements or additions to documentation

## 💻 Development Setup

### Prerequisites

- Python 3.8 or higher
- pip package manager
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-username/VibeScribe.git
   cd VibeScribe
   ```

2. **Create a virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # Development dependencies
   ```

4. **Run tests**
   ```bash
   python -m pytest tests/
   ```

### Project Structure

```
VibeScribe/
├── core/                 # Core modules
│   ├── audio_recorder.py
│   ├── speech_recognizer.py
│   ├── text_enhancer.py
│   └── keyboard_controller.py
├── utils/                # Utility modules
├── tests/                # Test files
├── docs/                 # Documentation
└── main.py              # Main entry point
```

## 📝 Style Guidelines

### Python Style Guide

We follow [PEP 8](https://www.python.org/dev/peps/pep-0008/) with these additions:

- **Line length**: 100 characters maximum
- **Imports**: Group in the order - standard library, third-party, local
- **Docstrings**: Use Google style docstrings

### Code Example

```python
def process_audio(audio_data: np.ndarray, sample_rate: int = 16000) -> str:
    """Process audio data and return transcribed text.
    
    Args:
        audio_data: The audio data as numpy array
        sample_rate: Sample rate of the audio
        
    Returns:
        The transcribed text
        
    Raises:
        AudioProcessingError: If audio processing fails
    """
    # Your code here
    pass
```

### Linting

We use the following tools:

```bash
# Format code
black .

# Check code style
flake8 .

# Sort imports
isort .
```

## 📤 Commit Messages

Follow the [Conventional Commits](https://www.conventionalcommits.org/) specification:

- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation changes
- `style:` Code style changes (formatting, etc.)
- `refactor:` Code refactoring
- `test:` Adding or updating tests
- `chore:` Maintenance tasks

### Examples

```
feat: add support for Japanese language recognition
fix: resolve memory leak in audio recorder
docs: update installation instructions for Windows
refactor: simplify text enhancement logic
```

## 🔄 Pull Requests

### Before Submitting

1. **Update documentation** if needed
2. **Add tests** for new features
3. **Ensure all tests pass**
4. **Update CHANGELOG.md**
5. **Keep commits clean and atomic**

### PR Description Template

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
- [ ] Added new tests

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] No new warnings
```

## 🧪 Testing

### Running Tests

```bash
# Run all tests
python -m pytest

# Run with coverage
python -m pytest --cov=core

# Run specific test file
python -m pytest tests/test_audio_recorder.py
```

### Writing Tests

Place tests in the `tests/` directory with the naming convention `test_*.py`:

```python
import pytest
from core.audio_recorder import AudioRecorder

def test_audio_recorder_initialization():
    """Test AudioRecorder initialization."""
    recorder = AudioRecorder()
    assert recorder.sample_rate == 16000
```

## 📚 Documentation

- Update docstrings for any modified functions
- Update README.md for user-facing changes
- Update technical documentation in `docs/`
- Include examples when adding new features

## 🎯 Development Workflow

1. **Pick an issue** or create one
2. **Discuss** major changes before implementation
3. **Write tests** for new functionality
4. **Implement** your changes
5. **Test thoroughly**
6. **Document** your changes
7. **Submit PR** with clear description

## 🏗️ Project Maintainers

The project is maintained by the core team. For major decisions or architectural changes, please discuss with maintainers first.

## 🙋 Getting Help

- **Discord**: Join our community server
- **Issues**: Open a GitHub issue
- **Discussions**: Use GitHub Discussions for questions

## 🎉 Recognition

Contributors will be recognized in:
- The project README
- Release notes
- Contributors page

Thank you for contributing to VibeScribe! 🚀