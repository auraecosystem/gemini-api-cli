```
auraecosystem/gemini.google.com/
├── .github/
│   └── workflows/
│       └── ci.yml                 # Automated schema validation & linting
├── schemas/
│   ├── manifest.schema.json       # JSON Schema for workspace/agent configs
│   └── tool-registry.schema.json  # JSON Schema for modular tool definitions
├── src/
│   ├── client/                    # Static-first Web UI (HTML/CSS/JS or Vite)
│   │   ├── index.html
│   │   ├── app.js                 # Streaming SSE handler & artifact canvas
│   │   └── styles.css
│   ├── orchestrator/              # Local-first / Edge API proxy & tool router
│   │   ├── router.py              # Intent routing & function-calling dispatcher
│   │   └── tools/                 # Modular tool plugins (Search, Code, Files)
│   └── config/
│       └── aura.manifest.yaml     # Declarative agent & model configuration
├── scripts/
│   └── validate_schemas.py        # Pre-build JSON Schema & YAML gate
├── docker-compose.yml             # Self-hosted container deployment
├── .env.example
└── README.md
