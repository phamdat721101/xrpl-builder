"""Bridge templates for XRPL cross-chain operations via Axelar and IBC."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class BridgeTemplate:
    name: str
    description: str
    bridge_type: str
    files: Dict[str, str]
    keywords: List[str] = field(default_factory=list)


AXELAR_BRIDGE_TEMPLATE = BridgeTemplate(
    name="Axelar XRP Bridge",
    description="Bridge XRP to EVM chains via Axelar SDK",
    bridge_type="axelar",
    keywords=["axelar", "bridge", "xrp", "cross-chain"],
    files={
        "src/bridge.ts": '''import { AxelarAssetTransfer, Environment, CHAINS } from "@axelar-network/axelarjs-sdk";

const sdk = new AxelarAssetTransfer({ environment: Environment.TESTNET });

async function bridgeXRP(destChain: string, destAddress: string, amount: string) {
  const depositAddress = await sdk.getDepositAddress({
    fromChain: "xrpl",
    toChain: destChain,
    destinationAddress: destAddress,
    asset: "xrp",
  });
  console.log(`Deposit ${amount} XRP to: ${depositAddress}`);
  return depositAddress;
}

bridgeXRP("ethereum", "0xYOUR_ADDRESS", "10").catch(console.error);
''',
        "package.json": '''{
  "name": "xrpl-axelar-bridge",
  "scripts": { "bridge": "ts-node src/bridge.ts" },
  "dependencies": {
    "@axelar-network/axelarjs-sdk": "^0.16.0",
    "typescript": "^5.0.0",
    "ts-node": "^10.9.0"
  }
}
''',
        "tsconfig.json": '{ "compilerOptions": { "target": "ES2021", "module": "commonjs", "esModuleInterop": true, "strict": true } }\n',
    },
)

AXELAR_GMP_TEMPLATE = BridgeTemplate(
    name="Axelar GMP",
    description="General Message Passing between XRPL EVM and other chains via Axelar",
    bridge_type="axelar-gmp",
    keywords=["gmp", "message", "cross-chain", "axelar"],
    files={
        "contracts/CrossChainMessenger.sol": '''// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import { AxelarExecutable } from "@axelar-network/axelar-gmp-sdk-solidity/contracts/executable/AxelarExecutable.sol";
import { IAxelarGasService } from "@axelar-network/axelar-gmp-sdk-solidity/contracts/interfaces/IAxelarGasService.sol";

contract CrossChainMessenger is AxelarExecutable {
    IAxelarGasService public immutable gasService;
    string public lastMessage;
    string public lastSourceChain;

    constructor(address gateway_, address gasService_) AxelarExecutable(gateway_) {
        gasService = IAxelarGasService(gasService_);
    }

    function sendMessage(string calldata destChain, string calldata destAddress, string calldata message) external payable {
        bytes memory payload = abi.encode(message);
        gasService.payNativeGasForContractCall{value: msg.value}(address(this), destChain, destAddress, payload, msg.sender);
        gateway.callContract(destChain, destAddress, payload);
    }

    function _execute(string calldata sourceChain, string calldata, bytes calldata payload) internal override {
        lastMessage = abi.decode(payload, (string));
        lastSourceChain = sourceChain;
    }
}
''',
        "src/send-gmp.ts": '''import { ethers } from "ethers";

const MESSENGER_ABI = [
  "function sendMessage(string destChain, string destAddress, string message) payable",
];

async function sendGMP(rpcUrl: string, contractAddr: string, privateKey: string) {
  const provider = new ethers.JsonRpcProvider(rpcUrl);
  const wallet = new ethers.Wallet(privateKey, provider);
  const messenger = new ethers.Contract(contractAddr, MESSENGER_ABI, wallet);

  const tx = await messenger.sendMessage("ethereum", "0xDEST_CONTRACT", "Hello from XRPL EVM!", {
    value: ethers.parseEther("0.01"),
  });
  console.log("GMP tx:", tx.hash);
}

sendGMP(process.env.RPC_URL!, process.env.CONTRACT!, process.env.PRIVATE_KEY!).catch(console.error);
''',
        "package.json": '''{
  "name": "xrpl-axelar-gmp",
  "scripts": { "send": "ts-node src/send-gmp.ts" },
  "dependencies": {
    "@axelar-network/axelar-gmp-sdk-solidity": "^5.0.0",
    "ethers": "^6.0.0",
    "typescript": "^5.0.0",
    "ts-node": "^10.9.0"
  }
}
''',
    },
)

IBC_TRANSFER_TEMPLATE = BridgeTemplate(
    name="IBC Transfer",
    description="IBC transfer from XRPL to Cosmos chains like Osmosis",
    bridge_type="ibc",
    keywords=["ibc", "cosmos", "transfer", "osmosis"],
    files={
        "src/ibc-transfer.ts": '''import { SigningStargateClient } from "@cosmjs/stargate";
import { DirectSecp256k1HdWallet } from "@cosmjs/proto-signing";

async function ibcTransfer(mnemonic: string, recipient: string, amount: string) {
  const wallet = await DirectSecp256k1HdWallet.fromMnemonic(mnemonic, { prefix: "xrpl" });
  const [account] = await wallet.getAccounts();

  const client = await SigningStargateClient.connectWithSigner(
    process.env.RPC_URL || "https://rpc.xrpl-cosmos.example",
    wallet
  );

  const result = await client.sendIbcTokens(
    account.address,
    recipient,
    { denom: "uxrp", amount },
    "transfer",
    "channel-0", // XRPL -> Osmosis channel
    undefined,
    Math.floor(Date.now() / 1000) + 600,
    "auto"
  );
  console.log("IBC tx:", result.transactionHash);
}

ibcTransfer(process.env.MNEMONIC!, "osmo1RECIPIENT", "1000000").catch(console.error);
''',
        "package.json": '''{
  "name": "xrpl-ibc-transfer",
  "scripts": { "transfer": "ts-node src/ibc-transfer.ts" },
  "dependencies": {
    "@cosmjs/stargate": "^0.32.0",
    "@cosmjs/proto-signing": "^0.32.0",
    "typescript": "^5.0.0",
    "ts-node": "^10.9.0"
  }
}
''',
        "tsconfig.json": '{ "compilerOptions": { "target": "ES2021", "module": "commonjs", "esModuleInterop": true, "strict": true } }\n',
    },
)

BRIDGE_TEMPLATES: Dict[str, BridgeTemplate] = {
    "axelar_bridge": AXELAR_BRIDGE_TEMPLATE,
    "axelar_gmp": AXELAR_GMP_TEMPLATE,
    "ibc_transfer": IBC_TRANSFER_TEMPLATE,
}


def select_bridge_template(prompt: str) -> BridgeTemplate:
    """Select best bridge template based on prompt keywords."""
    p = prompt.lower()
    if "gmp" in p or "message" in p:
        return AXELAR_GMP_TEMPLATE
    if "ibc" in p or "cosmos" in p or "osmosis" in p:
        return IBC_TRANSFER_TEMPLATE
    return AXELAR_BRIDGE_TEMPLATE


def get_bridge_template(name: str) -> Optional[BridgeTemplate]:
    return BRIDGE_TEMPLATES.get(name)


def list_bridge_templates() -> List[BridgeTemplate]:
    return list(BRIDGE_TEMPLATES.values())
