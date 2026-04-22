INDEXER_CODING_RULES = {
    "name": "XRPL Indexer Coding Rules",
    "description": "Guidelines for The Graph subgraph on XRPL EVM",
    "framework": "The Graph",
    "subgraph_yaml": '''specVersion: 0.0.5
schema:
  file: ./schema.graphql
dataSources:
  - kind: ethereum
    name: MyContract
    network: xrpl-evm
    source:
      address: "0x..."
      abi: MyContract
      startBlock: 1
    mapping:
      kind: ethereum/events
      apiVersion: 0.0.7
      language: wasm/assemblyscript
      entities: [Transfer]
      abis:
        - name: MyContract
          file: ./abis/MyContract.json
      eventHandlers:
        - event: Transfer(indexed address,indexed address,uint256)
          handler: handleTransfer
      file: ./src/mapping.ts''',
    "deploy_commands": [
        "graph codegen",
        "graph build",
        "graph deploy --node <graph-node-url> <subgraph-name>",
    ],
}
