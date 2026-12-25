# Contributing
This is a personal engineering portfolio; issues and suggestions are welcome, pull requests at the owner's discretion.
- Run `python -m unittest discover -s tests` and `python src/browser-router/tests/test_router.py` and `python src/desktop-gateway/tests/test_gateway.py` before proposing changes.
- Any new routing rule needs a case in `test_router.py`; any new gateway rule needs a test that fails without it.
- Never include credentials, personal data, browser profiles or logs. Run `python scripts/scan_release.py`.
- Keep claims evidence-based: if you did not measure it, write "not benchmarked".
