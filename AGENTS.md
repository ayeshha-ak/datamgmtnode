# AGENTS.md

Notes for coding agents (and humans) working on DataMgmt Node, a Python node for enterprise data sharing: Fernet-encrypted payloads over a Kademlia DHT, with audit hashes written to an EVM chain.

## Commands

These match `.github/workflows/ci.yml`.

```sh
sudo apt-get install libleveldb-dev           # needed by plyvel (macOS: brew install leveldb)
poetry install --with dev --without docs      # install
poetry run pytest tests/ -v                   # all tests (CI runs Python 3.11 and 3.12)
poetry run pytest tests/test_key_manager.py   # one module

cd web && npm install && npm run build        # Vue dashboard (CI job "dashboard", Node 22)
```

Run the node locally with `cp .env.example .env`, set `KEY_MASTER_PASSWORD`, `API_KEY` and a local RPC (for example `anvil`), then `poetry run python datamgmtnode/main.py`. Add `--tui` for the terminal UI. There is no linter configured yet; match the surrounding style.

## Layout

- `datamgmtnode/main.py`: entry point, `.env` loading, CLI flags (`--tui`, `--no-dashboard`).
- `datamgmtnode/services/`: core logic.
  - `node.py`: `NodeConfig` (validation) and `Node` (wires everything; `share_data`, `get_shared_data`).
  - `key_manager.py`: Fernet keys, PBKDF2-encrypted at rest, versioned rotation.
  - `compliance_manager.py`: writes `event_type:hash` memos on-chain and scans recent blocks for them.
  - `authorisation.py`, `token_manager.py`, `payment_processor.py`, `data_manager.py` (LevelDB via `plyvel`), `plugin_manager.py`.
- `datamgmtnode/blockchain/`: `BlockchainInterface` ABC and the web3.py `EVMBlockchainInterface`.
- `datamgmtnode/network/p2p_network.py`: Kademlia DHT server, peer health, peer exchange.
- `datamgmtnode/api/`: aiohttp servers. `internal_api.py` (localhost:8080), `external_api.py` (0.0.0.0:8081, requires `X-API-Key`), `dashboard_api.py` (8082, REST and WebSocket), plus `validation.py` and `rate_limiter.py`.
- `datamgmtnode/tui/`: Textual terminal UI talking to the dashboard API.
- `web/`: Vue 3 dashboard (`scripts/build_dashboard.py` copies the build into `datamgmtnode/dashboard/static`).
- `website/`: Astro marketing site; `documentation/`: MkDocs source for docs.cryptuon.com/datamgmtnode.
- `contracts/`: contract artifacts (ABI and bytecode JSON). `tests/`: pytest, one module per service.

## Conventions

- Modules import each other as top-level packages (`from services.node import ...`) because `main.py` is run as a script; tests add `datamgmtnode/` to `sys.path`. Follow that until #15 lands.
- Tests must not need network access, a real chain or real keys. Use the mocks in `tests/conftest.py`; generate throwaway keys with `eth_account.Account.create()` when a real signature is needed.
- Async tests use `@pytest.mark.asyncio` (pytest-asyncio 0.23, strict mode).
- Validate API input with `api/validation.py` and raise `ValidationError`; handlers return JSON errors, not tracebacks.
- Never log or return private keys, the master password or decrypted payloads.
- Keep GitHub Actions pinned by commit SHA.
- Add a test with every behaviour change.

## Do not touch

- Claims in `README.md` / `ROADMAP.md` about security, encryption or costs. Do not strengthen them without code and tests that back them.
- `poetry.lock` and `website/package-lock.json` beyond what your change needs.
- `Dockerfile`, `captain-definition` and `deploy/` unless the issue is about deployment; they drive the hosted site.
- `.env` files, `data/` contents and anything containing key material. Never commit them.
- Never point code or tests at a public mainnet or use a funded wallet.

## Picking work

- Look for issues labelled [`agent-ready`](https://github.com/cryptuon/datamgmtnode/issues?q=is%3Aissue+is%3Aopen+label%3Aagent-ready): they name the files involved and list "Done when" criteria.
- All open work is on the roadmap board: https://github.com/orgs/cryptuon/projects/1
- Comment on the issue to claim it, keep the PR to one issue, and link it with `Fixes #N`.
- See `CONTRIBUTING.md` for the PR flow.
