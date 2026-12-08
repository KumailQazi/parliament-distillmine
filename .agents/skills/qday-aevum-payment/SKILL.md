---
name: qday-aevum-payment
description: "Comprehensive technical protocol, network parameters, smart contract guidelines, and UX workflow for building stablecoin payments on QDay Aevum Testnet."
---

# QDay Aevum Payment Protocol Skill

This skill defines the canonical parameters and development procedures for building stablecoin payment applications on the **QDay Aevum Testnet** for the Aevum Builder Challenge #1.

---

## 1. Network Parameters

| Parameter | Value |
| :--- | :--- |
| **Network Name** | QDay Aevum Testnet |
| **Chain ID** | `44005` (Hex: `0xABE5`) |
| **HTTPS RPC URL** | `https://rpc-test.qday.info` |
| **WebSocket RPC** | `wss://rpc-test.qday.info` (Note: prefer HTTPS RPC for contract tooling) |
| **Gas Currency** | `tQDAY` (18 decimals) |
| **Block Explorer** | [https://explorer-test.qday.info/](https://explorer-test.qday.info/) |
| **Faucet Portal** | [https://faucet.qday.info/en](https://faucet.qday.info/en) |

---

## 2. Token Specifications

### Payment Token: tUSD8
- **Standard**: ERC-20
- **Contract Address**: `0x456569838f1d43009A91ebA4263147Afd7233483`
- **Decimals**: **6** (Important: $1.00 = `1_000_000` units, NOT `10^18`)
- **Nature**: Test tokens on Aevum Testnet; no real monetary value.

---

## 3. Critical EVM & Tooling Constraints

### ⚠️ Target EVM: Shanghai
- **Mandatory Compiler Target**: Compile all contracts for **Shanghai**.
- **Reason**: The newer **Cancun** EVM upgrade includes opcodes (e.g., `MCOPY`, `TSTORE`, `TLOAD`) that will trigger **invalid opcode** execution errors on Aevum Testnet nodes.
- **Foundry Configuration**:
  ```toml
  [profile.default]
  evm_version = "shanghai"
  ```
- **Hardhat Configuration**:
  ```javascript
  solidity: {
    version: "0.8.24",
    settings: {
      evmVersion: "shanghai"
    }
  }
  ```

### ⚠️ Log Query Limitation (`eth_getLogs`)
- Aevum Testnet RPC limits `eth_getLogs` queries to a maximum block span of **1,000 blocks**.
- When filtering past events (e.g. `BillPaid`, `InvoiceCreated`), paginate or chunk requests into increments of 1,000 blocks.

---

## 4. End-to-End Payment Workflow: "Verified Shop-Bill"

1. **Merchant Generates Bill**:
   - Bill contains: `billId` (unique `bytes32`), `merchant` address, `amount` (in tUSD8 6-decimal units), `title`/`items` description, and `expiration`.
2. **Customer Verifies Details**:
   - Customer UI displays: Merchant business name & verified address, itemized breakdown, exact tUSD8 total.
   - Prevents blind signing and address poisoning.
3. **Approval & Payment Execution**:
   - Customer checks token balance and approves contract allowance (`approve(paymentContract, amount)`).
   - Customer calls `payBill(billId)` on payment receiver contract.
4. **On-Chain Settlement & Invariant Checks**:
   - Contract checks `bills[billId].isPaid == false` (prevents double payments).
   - Contract checks `block.timestamp <= bill.expiration`.
   - Contract transfers `tUSD8` from customer to merchant using `SafeERC20`.
   - Contract marks bill as `PAID` and emits `BillPaid(billId, merchant, payer, amount, timestamp)`.
5. **Verifiable Receipt**:
   - Customer UI updates only upon block receipt confirmation (`isSuccess == true`).
   - UI displays transaction hash, block number, timestamp, and one-click link to the Aevum Block Explorer.

---

## 5. Security & Build Hygiene Checklist

- [ ] **No Secrets in Repo**: Ensure `.env` is in `.gitignore`; never commit test wallet private keys or RPC keys.
- [ ] **Throwaway Wallet**: Only use dedicated testnet development wallets.
- [ ] **Replay Protection**: Contract uses cryptographic nonces or unique bill IDs to prevent replay.
- [ ] **Safe Math & Decimals**: All conversions strictly use 6 decimals.
- [ ] **Explorer Verification**: Keep exact compiler version and source code commit hash in the repository for judging verification.
