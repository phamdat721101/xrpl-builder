"""EVM templates for XRPL EVM Sidechain."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class EvmTemplate:
    name: str
    description: str
    contract_type: str
    files: Dict[str, str]
    solidity_version: str
    keywords: List[str]


ERC20_TEMPLATE = EvmTemplate(
    name="ERC20 Token",
    description="ERC20 fungible token on XRPL EVM Sidechain",
    contract_type="erc20",
    solidity_version="^0.8.24",
    keywords=["erc20", "token", "fungible"],
    files={
        "contracts/MyToken.sol": '''// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

contract MyToken is ERC20, Ownable {
    constructor(string memory name, string memory symbol, uint256 initialSupply)
        ERC20(name, symbol)
        Ownable(msg.sender)
    {
        _mint(msg.sender, initialSupply * 10 ** decimals());
    }

    function mint(address to, uint256 amount) public onlyOwner {
        _mint(to, amount);
    }
}
''',
        "hardhat.config.ts": '''import { HardhatUserConfig } from "hardhat/config";
import "@nomicfoundation/hardhat-toolbox";
import * as dotenv from "dotenv";
dotenv.config();

const config: HardhatUserConfig = {
  solidity: "0.8.24",
  networks: {
    xrplEvmMainnet: {
      url: "https://rpc.xrplevm.org",
      chainId: 1440002,
      accounts: process.env.PRIVATE_KEY ? [process.env.PRIVATE_KEY] : [],
    },
    xrplEvmTestnet: {
      url: "https://rpc.testnet.xrplevm.org",
      chainId: 1440001,
      accounts: process.env.PRIVATE_KEY ? [process.env.PRIVATE_KEY] : [],
    },
  },
};

export default config;
''',
        "scripts/deploy.ts": '''import { ethers } from "hardhat";

async function main() {
  const token = await ethers.deployContract("MyToken", ["MyToken", "MTK", 1000000]);
  await token.waitForDeployment();
  console.log("MyToken deployed to:", await token.getAddress());
}

main().catch((error) => { console.error(error); process.exitCode = 1; });
''',
        ".env.example": "PRIVATE_KEY=your_private_key_here\n",
    },
)

DEFI_TEMPLATE = EvmTemplate(
    name="Simple AMM Swap",
    description="Simple AMM/swap contract on XRPL EVM Sidechain",
    contract_type="defi",
    solidity_version="^0.8.24",
    keywords=["defi", "amm", "swap", "liquidity", "pool"],
    files={
        "contracts/SimpleSwap.sol": '''// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "@openzeppelin/contracts/token/ERC20/IERC20.sol";

contract SimpleSwap {
    IERC20 public tokenA;
    IERC20 public tokenB;
    uint256 public reserveA;
    uint256 public reserveB;

    constructor(address _tokenA, address _tokenB) {
        tokenA = IERC20(_tokenA);
        tokenB = IERC20(_tokenB);
    }

    function addLiquidity(uint256 amountA, uint256 amountB) external {
        tokenA.transferFrom(msg.sender, address(this), amountA);
        tokenB.transferFrom(msg.sender, address(this), amountB);
        reserveA += amountA;
        reserveB += amountB;
    }

    function swapAForB(uint256 amountIn) external {
        uint256 amountOut = (amountIn * reserveB) / (reserveA + amountIn);
        tokenA.transferFrom(msg.sender, address(this), amountIn);
        tokenB.transfer(msg.sender, amountOut);
        reserveA += amountIn;
        reserveB -= amountOut;
    }

    function swapBForA(uint256 amountIn) external {
        uint256 amountOut = (amountIn * reserveA) / (reserveB + amountIn);
        tokenB.transferFrom(msg.sender, address(this), amountIn);
        tokenA.transfer(msg.sender, amountOut);
        reserveB += amountIn;
        reserveA -= amountOut;
    }
}
''',
        "hardhat.config.ts": '''import { HardhatUserConfig } from "hardhat/config";
import "@nomicfoundation/hardhat-toolbox";
import * as dotenv from "dotenv";
dotenv.config();

const config: HardhatUserConfig = {
  solidity: "0.8.24",
  networks: {
    xrplEvmMainnet: {
      url: "https://rpc.xrplevm.org",
      chainId: 1440002,
      accounts: process.env.PRIVATE_KEY ? [process.env.PRIVATE_KEY] : [],
    },
    xrplEvmTestnet: {
      url: "https://rpc.testnet.xrplevm.org",
      chainId: 1440001,
      accounts: process.env.PRIVATE_KEY ? [process.env.PRIVATE_KEY] : [],
    },
  },
};

export default config;
''',
        "scripts/deploy.ts": '''import { ethers } from "hardhat";

async function main() {
  const [deployer] = await ethers.getSigners();
  // Deploy with your token addresses
  const swap = await ethers.deployContract("SimpleSwap", [
    "0x0000000000000000000000000000000000000001", // tokenA address
    "0x0000000000000000000000000000000000000002", // tokenB address
  ]);
  await swap.waitForDeployment();
  console.log("SimpleSwap deployed to:", await swap.getAddress());
}

main().catch((error) => { console.error(error); process.exitCode = 1; });
''',
        ".env.example": "PRIVATE_KEY=your_private_key_here\n",
    },
)

NFT_TEMPLATE = EvmTemplate(
    name="ERC721 NFT Collection",
    description="ERC721 NFT collection on XRPL EVM Sidechain",
    contract_type="nft",
    solidity_version="^0.8.24",
    keywords=["nft", "erc721", "collection", "mint"],
    files={
        "contracts/MyNFT.sol": '''// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "@openzeppelin/contracts/token/ERC721/ERC721.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

contract MyNFT is ERC721, Ownable {
    uint256 private _nextTokenId;
    string private _baseTokenURI;

    constructor(string memory name, string memory symbol, string memory baseURI)
        ERC721(name, symbol)
        Ownable(msg.sender)
    {
        _baseTokenURI = baseURI;
    }

    function mint(address to) public onlyOwner returns (uint256) {
        uint256 tokenId = _nextTokenId++;
        _safeMint(to, tokenId);
        return tokenId;
    }

    function _baseURI() internal view override returns (string memory) {
        return _baseTokenURI;
    }
}
''',
        "hardhat.config.ts": '''import { HardhatUserConfig } from "hardhat/config";
import "@nomicfoundation/hardhat-toolbox";
import * as dotenv from "dotenv";
dotenv.config();

const config: HardhatUserConfig = {
  solidity: "0.8.24",
  networks: {
    xrplEvmMainnet: {
      url: "https://rpc.xrplevm.org",
      chainId: 1440002,
      accounts: process.env.PRIVATE_KEY ? [process.env.PRIVATE_KEY] : [],
    },
    xrplEvmTestnet: {
      url: "https://rpc.testnet.xrplevm.org",
      chainId: 1440001,
      accounts: process.env.PRIVATE_KEY ? [process.env.PRIVATE_KEY] : [],
    },
  },
};

export default config;
''',
        "scripts/deploy.ts": '''import { ethers } from "hardhat";

async function main() {
  const nft = await ethers.deployContract("MyNFT", ["MyNFT", "MNFT", "https://api.example.com/metadata/"]);
  await nft.waitForDeployment();
  console.log("MyNFT deployed to:", await nft.getAddress());
}

main().catch((error) => { console.error(error); process.exitCode = 1; });
''',
        ".env.example": "PRIVATE_KEY=your_private_key_here\n",
    },
)

EVM_TEMPLATES = {
    "erc20": ERC20_TEMPLATE,
    "defi": DEFI_TEMPLATE,
    "nft": NFT_TEMPLATE,
}


def select_evm_template(prompt: str) -> EvmTemplate:
    lower = prompt.lower()
    for t in EVM_TEMPLATES.values():
        if any(kw in lower for kw in t.keywords):
            return t
    return ERC20_TEMPLATE


def get_evm_template(contract_type: str) -> Optional[EvmTemplate]:
    return EVM_TEMPLATES.get(contract_type)


def list_evm_templates() -> List[EvmTemplate]:
    return list(EVM_TEMPLATES.values())
