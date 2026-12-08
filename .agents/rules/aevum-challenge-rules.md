# QDay Aevum Hackathon Development Rules

These rules apply to all code, contracts, and interfaces in this workspace.

## 1. Network & Blockchain Rules
- All smart contracts must be deployed and tested on **QDay Aevum Testnet** (Chain ID: `44005` / `0xABE5`, RPC: `https://rpc-test.qday.info`).
- EVM compiler target MUST be set to `shanghai`. NEVER use `cancun`.
- The stablecoin payment token is `tUSD8` at address `0x456569838f1d43009A91ebA4263147Afd7233483` with **6 decimals**.

## 2. Security & Credentials
- NEVER commit private keys, mnemonics, seed phrases, or sensitive API credentials to git.
- Always include `.env`, `cache/`, `artifacts/`, `broadcast/` in `.gitignore`.
- Contracts must implement `ReentrancyGuard` and `SafeERC20`.
- Double-payment prevention is mandatory: once a bill is marked paid, any subsequent payment attempt for that bill ID must revert.

## 3. Frontend & UX Guardrails
- Automatic network check: if connected to any chain other than `44005`, prompt the user to switch networks.
- Before prompting payment, display the merchant name, merchant address, item details, and total amount.
- Do NOT show a payment as complete until the transaction receipt is confirmed on-chain.
- Display clickable links to the Aevum block explorer (`https://explorer-test.qday.info/tx/<txHash>`).
- Handle common failure modes gracefully: user rejection, insufficient `tQDAY` gas, insufficient `tUSD8` balance, and bill expiration.

## 4. RPC Log Queries
- All `eth_getLogs` queries must be chunked to <= 1,000 blocks to prevent node timeout errors.
