# Contributing to Agent Security Toolkit

Thank you for considering contributing to Agent Security! We welcome contributions from the security and AI community.

## How to Contribute

### Reporting Security Vulnerabilities

⚠️ **IMPORTANT**: If you discover a security vulnerability, please email dev@cogniolab.com directly. Do NOT open a public issue.

### Reporting Bugs

If you find a bug:
1. Check if it's already reported in [Issues](https://github.com/cogniolab/agent-security/issues)
2. If not, open a new issue with:
   - Clear description of the bug
   - Steps to reproduce
   - Expected vs actual behavior
   - Your environment (Python version, OS, etc.)

### Suggesting Features

We love feature suggestions! Please open an issue with:
- Clear description of the feature
- Use case explaining why it's needed
- Example of how it would work
- Any security implications

### Pull Requests

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-security-feature`)
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass (`pytest`)
6. Format code with Black (`black .`)
7. Commit your changes (`git commit -m 'Add amazing security feature'`)
8. Push to your fork (`git push origin feature/amazing-security-feature`)
9. Open a Pull Request

### Development Setup

```bash
# Clone the repository
git clone https://github.com/cogniolab/agent-security.git
cd agent-security

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install development dependencies
pip install -e ".[dev,all]"

# Run tests
pytest

# Format code
black .

# Type checking
mypy agent_security
```

### Code Style

- Follow PEP 8
- Use type hints
- Write docstrings for public APIs
- Keep functions focused and small
- Add tests for new features
- Security-first mindset

### Areas We'd Love Help With

1. **Attack Patterns**: Contribute new prompt injection, jailbreak, or other attack patterns to the red team library
2. **Compliance Templates**: Add support for additional compliance frameworks
3. **Integration Examples**: Show how to integrate with more agent frameworks
4. **Documentation**: Improve docs, add tutorials, create guides
5. **ML Models**: Improve detection accuracy with better models
6. **Performance**: Optimize detection and sanitization performance
7. **Testing**: Increase test coverage

### Security Guidelines

When contributing:
- Never commit API keys or secrets
- Be mindful of PII in examples
- Test security features thoroughly
- Document security implications
- Follow principle of least privilege

### Code of Conduct

- Be respectful and inclusive
- Welcome newcomers
- Focus on constructive feedback
- Prioritize security and privacy
- Give credit where due

## Questions?

Contact us at dev@cogniolab.com

Thank you for helping secure AI agents in production! 🔒
