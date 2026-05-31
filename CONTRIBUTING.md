# Contributing to CrawlPilot-CLI

Thank you for your interest in contributing to CrawlPilot-CLI! 🎉

## How to Contribute

### Reporting Bugs
1. Check if the issue has already been reported in [Issues](https://github.com/gitstq/CrawlPilot-CLI/issues)
2. If not, create a new issue with:
   - Clear description of the bug
   - Steps to reproduce
   - Expected vs actual behavior
   - Python version and OS
   - Error logs (enable with `--log-level DEBUG`)

### Submitting Changes
1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass: `python -m pytest tests/`
6. Commit with conventional format:
   - `feat: add new feature`
   - `fix: resolve bug`
   - `docs: update documentation`
   - `refactor: code restructuring`
   - `test: add/update tests`
7. Push and create a Pull Request

### Code Style
- Follow PEP 8
- Add docstrings to all public functions/classes
- Keep functions focused and under 50 lines when possible
- Zero external dependencies for core functionality

### Feature Requests
Open an issue with the `[Feature Request]` label describing:
- The problem you're trying to solve
- Your proposed solution
- Any alternatives you've considered

Thank you for your contributions! 🙏
