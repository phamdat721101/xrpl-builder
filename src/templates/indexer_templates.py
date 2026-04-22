"""Indexer templates for The Graph subgraphs on XRPL EVM."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class IndexerTemplate:
    name: str
    description: str
    files: Dict[str, str]
    keywords: List[str] = field(default_factory=list)


EVM_SUBGRAPH_TEMPLATE = IndexerTemplate(
    name="XRPL EVM Subgraph",
    description="The Graph subgraph for indexing events on XRPL EVM sidechain",
    keywords=["indexer", "subgraph", "thegraph", "events"],
    files={
        "subgraph.yaml": '''specVersion: 1.0.0
indexerHints:
  prune: auto
schema:
  file: ./schema.graphql
dataSources:
  - kind: ethereum
    name: Contract
    network: xrpl-evm-sidechain
    source:
      address: "0x0000000000000000000000000000000000000000"
      abi: Contract
      startBlock: 0
    mapping:
      kind: ethereum/events
      apiVersion: 0.0.7
      language: wasm/assemblyscript
      entities:
        - Transfer
      abis:
        - name: Contract
          file: ./abis/Contract.json
      eventHandlers:
        - event: Transfer(indexed address,indexed address,uint256)
          handler: handleTransfer
      file: ./src/mapping.ts
''',
        "schema.graphql": '''type Transfer @entity(immutable: true) {
  id: Bytes!
  from: Bytes!
  to: Bytes!
  value: BigInt!
  blockNumber: BigInt!
  blockTimestamp: BigInt!
  transactionHash: Bytes!
}

type Account @entity {
  id: Bytes!
  balance: BigInt!
}
''',
        "src/mapping.ts": '''import { Transfer as TransferEvent } from "../generated/Contract/Contract";
import { Transfer, Account } from "../generated/schema";
import { BigInt } from "@graphprotocol/graph-ts";

function getOrCreateAccount(address: Bytes): Account {
  let account = Account.load(address);
  if (account == null) {
    account = new Account(address);
    account.balance = BigInt.zero();
    account.save();
  }
  return account;
}

export function handleTransfer(event: TransferEvent): void {
  let transfer = new Transfer(event.transaction.hash.concatI32(event.logIndex.toI32()));
  transfer.from = event.params.from;
  transfer.to = event.params.to;
  transfer.value = event.params.value;
  transfer.blockNumber = event.block.number;
  transfer.blockTimestamp = event.block.timestamp;
  transfer.transactionHash = event.transaction.hash;
  transfer.save();

  let from = getOrCreateAccount(event.params.from);
  from.balance = from.balance.minus(event.params.value);
  from.save();

  let to = getOrCreateAccount(event.params.to);
  to.balance = to.balance.plus(event.params.value);
  to.save();
}
''',
        "networks.json": '''{
  "xrpl-evm-sidechain": {
    "Contract": {
      "address": "0x0000000000000000000000000000000000000000",
      "startBlock": 0
    }
  }
}
''',
        "package.json": '''{
  "name": "xrpl-evm-subgraph",
  "scripts": { "codegen": "graph codegen", "build": "graph build", "deploy": "graph deploy --node https://api.studio.thegraph.com/deploy/" },
  "dependencies": { "@graphprotocol/graph-cli": "0.71.0", "@graphprotocol/graph-ts": "0.32.0" }
}
''',
    },
)

INDEXER_TEMPLATES: Dict[str, IndexerTemplate] = {
    "evm_subgraph": EVM_SUBGRAPH_TEMPLATE,
}


def select_indexer_template(prompt: str) -> IndexerTemplate:
    """Select best indexer template based on prompt keywords."""
    return EVM_SUBGRAPH_TEMPLATE


def get_indexer_template(name: str) -> Optional[IndexerTemplate]:
    return INDEXER_TEMPLATES.get(name)


def list_indexer_templates() -> List[IndexerTemplate]:
    return list(INDEXER_TEMPLATES.values())
