python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python scripts/validate_schemas.py
uvicorn src.orchestrator.router:app --host 127.0.0.1 --port 8080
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
npx skills add google-gemini/gemini-skills --skill gemini-api-dev --global
# List all available skills in the repository
npx skills add google-gemini/gemini-skills --list

# Install a specific skill globally with skills.sh
npx skills add google-gemini/gemini-skills --skill <skill-name> --global

# Or install with Context7
npx ctx7 skills install /google-gemini/gemini-skills <skill-name>
git clone https://github.com/auraecosystem/gemini.google.com.git
cd gemini.google.com

mkdir -p .github/workflows schemas src/client src/orchestrator/tools src/config scripts

# Create .gitignore
cat << 'EOF' > .gitignore
.env
__pycache__/
*.pyc
node_modules/
dist/
.DS_Store
EOF

# Create .env.example
cat << 'EOF' > .env.example
GEMINI_API_KEY=your_api_key_here
LOCAL_LLM_URL=http://localhost:11434/v1
PORT=8080
EOF

git add .
git commit -m "feat: initialize gemini.google.com mirror architecture"
git push -u origin main
openssl req -x509 -newkey rsa:2048 -keyout key.pem -out cert.pem -days 365 -nodes -subj "/CN=localhost"
# 1. Install Gemini API development skill
npx skills add google-gemini/gemini-skills --skill gemini-api-dev

# 2. Add the Gemini skills plugin to Codex
codex plugin marketplace add https://github.com/google-gemini/gemini-skills

codex plugin add gemini-skills@gemini-skills

# 3. Install Gemini API CLI
curl -fsSL https://raw.githubusercontent.com/google-gemini/gemini-api-cli/main/scripts/install.sh -o install-gemini-cli.sh

# Inspect the installer before executing
less install-gemini-cli.sh

bash install-gemini-cli.sh
