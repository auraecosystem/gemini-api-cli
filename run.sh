python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python scripts/validate_schemas.py
uvicorn src.orchestrator.router:app --host 127.0.0.1 --port 8080
gh extension install github/gh-actions-lock
gh skill install github/gh-actions-lock
gh extension install https://github.com/github/gh-actions-lock
gh skill install https://github.com/github/gh-actions-lock
gh extension upgrade actions-lock
# start
gh actions-lock            # onboard or fix: pin every resolvable action and write actions.lock
git add .github/workflows/ # check into source
