# 🔒 Security Audit Toolkit

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://python.org)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)
[![Maintenance](https://img.shields.io/badge/Maintained-yes-green.svg)](https://github.com/Nasimashaoz/security-audit-toolkit)

An open-source CLI toolkit for running structured security audit checklists based on **OWASP**, **NIST SP 800-53**, and **ISO 27001** frameworks. Built for security professionals, compliance teams, and project managers.

---

## 🌟 Features

- ✅ **OWASP Top 10** checklist runner with scoring
- ✅ **NIST SP 800-53** control assessment templates
- ✅ **ISO 27001** Annex A control checklist
- ✅ Export audit results to **JSON / CSV / HTML**
- ✅ Interactive CLI with color-coded risk levels
- ✅ Lightweight — no heavy dependencies, runs anywhere Python 3.8+ is available

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/Nasimashaoz/security-audit-toolkit.git
cd security-audit-toolkit

# Install dependencies
pip install -r requirements.txt

# Run the toolkit
python sat.py --help
```

### Usage

```bash
# Run OWASP Top 10 audit checklist
python sat.py audit --framework owasp

# Run NIST SP 800-53 assessment
python sat.py audit --framework nist

# Run ISO 27001 checklist
python sat.py audit --framework iso27001

# Export results to HTML report
python sat.py audit --framework owasp --export html --output report.html

# List all available frameworks
python sat.py list
```

### Example Output

```
🔒 Security Audit Toolkit v1.0.0
──────────────────────────────
 Framework : OWASP Top 10 (2021)
 Items     : 10

[1] A01 - Broken Access Control
    Risk: CRITICAL
    > Is access control enforced on all endpoints? (y/n): 
```

---

## 📁 Project Structure

```
security-audit-toolkit/
├── sat.py                  # Main CLI entry point
├── requirements.txt        # Dependencies
├── frameworks/
│   ├── owasp.json          # OWASP Top 10 checklist data
├── │   nist.json           # NIST SP 800-53 checklist data
│   └── iso27001.json       # ISO 27001 Annex A checklist data
├── core/
│   ├── runner.py           # Audit runner logic
│   ├── exporter.py         # Export to JSON/CSV/HTML
│   └── display.py          # CLI display helpers
├── CONTRIBUTING.md
├── SECURITY.md
└── LICENSE
```

---

## 🎯 Who Is This For?

- **Security Engineers** running pre-assessment checklists
- **Compliance Teams** doing ISO 27001 / NIST gap analysis
- **Project Managers** in regulated industries tracking security controls
- **Developers** wanting to self-assess their apps against OWASP

---

## 🤝 Contributing

Contributions are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

- 🐛 Found a bug? [Open an issue](https://github.com/Nasimashaoz/security-audit-toolkit/issues)
- 💡 Have an idea? [Start a discussion](https://github.com/Nasimashaoz/security-audit-toolkit/discussions)
- 🔧 Want to contribute? [Read the guide](CONTRIBUTING.md)

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

## ⭐ Star History

If this toolkit helps your security workflow, please consider giving it a ⭐!
