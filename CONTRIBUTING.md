# Contributing to Security Audit Toolkit

Thank you for your interest in contributing! 🎉

## How to Contribute

### Reporting Bugs
1. Check [existing issues](https://github.com/Nasimashaoz/security-audit-toolkit/issues) first
2. Open a new issue with the **Bug Report** template
3. Include steps to reproduce, expected vs actual behaviour, and your Python version

### Suggesting Enhancements
1. Open an issue with the **Feature Request** template
2. Describe the problem you're solving and your proposed solution
3. Be specific — include example CLI commands or output if relevant

### Submitting Pull Requests

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Make your changes with clear, descriptive commits
4. Test your changes: ensure `python sat.py --help` works cleanly
5. Open a PR with a clear description of what you changed and why

### Adding a New Framework Checklist

Framework checklists live in `frameworks/` as JSON files. Structure:

```json
{
  "framework": "Framework Name",
  "version": "2024",
  "items": [
    {
      "id": "A01",
      "title": "Control Title",
      "description": "What this control checks",
      "risk": "CRITICAL"
    }
  ]
}
```

## Code Style
- Follow PEP 8 for Python code
- Use descriptive variable names
- Add a comment for any non-obvious logic

## Questions?
Open an issue or start a discussion — all questions are welcome!
