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
