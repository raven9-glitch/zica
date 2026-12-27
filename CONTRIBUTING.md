# Contributing to ZICA

**Thank you for helping build sovereign communication tools.**

## Code of Conduct
Be respectful. Assume good intent. Ship working code.

## How to Contribute
1. Fork the repo
2. Create a feature branch: `git checkout -b feat/your-feature`
3. Write tests for new code
4. Make sure CI passes: `python tests/test_smoke.py`
5. Submit a Pull Request with a clear description

## What We Need Help With
- **Translations**: add `app/locales/<lang>.json` (Swahili, French, Hausa, Arabic, etc.)
- **Bug reports**: open an issue with steps to reproduce
- **Documentation**: improve MANUAL.md, COMMUNITY.md, DEPLOYMENT.md
- **Security review**: audit the crypto layer, submit findings privately
- **Hardware testing**: test LoRa, BLE, and long-range links

## Development Setup
```bash
git clone https://github.com/raven9-glitch/zica.git
cd zica
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app/main_node.py
```

## Architecture
- **app/core/**: crypto, mesh engine, SQLite storage
- **app/ui/**: Kivy screens
- **app/transports/**: LAN, BLE, LoRa interfaces
- **spec/**: protocol and design docs

## License
By contributing, you agree your code is licensed under AGPLv3.
