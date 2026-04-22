"""Frontend templates for XRPL dApp scaffolding with Next.js."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class FrontendTemplate:
    name: str
    description: str
    wallet_type: str
    files: Dict[str, str]
    keywords: List[str] = field(default_factory=list)


NEXTJS_XRPL_TEMPLATE = FrontendTemplate(
    name="Next.js + XRPL Native",
    description="Next.js 14 dApp with xrpl.js and Xumm wallet",
    wallet_type="xumm",
    keywords=["frontend", "nextjs", "xrpl", "xumm", "native"],
    files={
        "src/app/layout.tsx": '''import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = { title: "XRPL dApp", description: "Built with XRPLBuilder" };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return <html lang="en"><body>{children}</body></html>;
}
''',
        "src/app/page.tsx": '''"use client";
import { WalletConnect } from "@/components/WalletConnect";
import { Balance } from "@/components/Balance";

export default function Home() {
  return (
    <main className="min-h-screen bg-gray-900 text-white p-8">
      <h1 className="text-3xl font-bold mb-8">XRPL dApp</h1>
      <WalletConnect />
      <Balance />
    </main>
  );
}
''',
        "src/app/globals.css": "@tailwind base;\n@tailwind components;\n@tailwind utilities;\n",
        "src/components/WalletConnect.tsx": '''"use client";
import { useState } from "react";
import { Xumm } from "xumm";

const xumm = new Xumm(process.env.NEXT_PUBLIC_XUMM_API_KEY!);

export function WalletConnect() {
  const [account, setAccount] = useState<string | null>(null);

  const connect = async () => {
    await xumm.authorize();
    const acc = await xumm.user.account;
    setAccount(acc || null);
  };

  return (
    <div className="mb-6">
      {account ? (
        <p className="font-mono text-sm">Connected: {account}</p>
      ) : (
        <button onClick={connect} className="bg-blue-600 px-6 py-2 rounded-lg">
          Connect Xumm Wallet
        </button>
      )}
    </div>
  );
}
''',
        "src/components/Balance.tsx": '''"use client";
import { useEffect, useState } from "react";
import { Client } from "xrpl";

export function Balance() {
  const [balance, setBalance] = useState<string | null>(null);

  useEffect(() => {
    async function fetch() {
      const client = new Client(process.env.NEXT_PUBLIC_XRPL_WSS || "wss://s.altnet.rippletest.net:51233");
      await client.connect();
      // Balance fetched after wallet connection
      await client.disconnect();
    }
    fetch();
  }, []);

  return balance ? <p className="text-2xl font-bold">{balance} XRP</p> : null;
}
''',
        "package.json": '''{
  "name": "xrpl-nextjs-dapp",
  "scripts": { "dev": "next dev", "build": "next build", "start": "next start" },
  "dependencies": {
    "next": "^14.0.0", "react": "^18.2.0", "react-dom": "^18.2.0",
    "xrpl": "^3.0.0", "xumm": "^1.8.0"
  },
  "devDependencies": {
    "typescript": "^5.0.0", "@types/react": "^18.0.0", "tailwindcss": "^3.4.0",
    "postcss": "^8.0.0", "autoprefixer": "^10.0.0"
  }
}
''',
        ".env.example": "NEXT_PUBLIC_XUMM_API_KEY=your-xumm-api-key\nNEXT_PUBLIC_XRPL_WSS=wss://s.altnet.rippletest.net:51233\n",
        "tsconfig.json": '{ "compilerOptions": { "target": "ES2017", "lib": ["dom","dom.iterable","esnext"], "jsx": "preserve", "module": "esnext", "moduleResolution": "bundler", "paths": { "@/*": ["./src/*"] }, "strict": true, "skipLibCheck": true, "noEmit": true, "esModuleInterop": true, "incremental": true }, "include": ["**/*.ts","**/*.tsx"], "exclude": ["node_modules"] }\n',
    },
)

NEXTJS_EVM_TEMPLATE = FrontendTemplate(
    name="Next.js + XRPL EVM",
    description="Next.js 14 dApp with wagmi v2 + RainbowKit for XRPL EVM sidechain",
    wallet_type="metamask",
    keywords=["frontend", "nextjs", "evm", "wagmi", "metamask"],
    files={
        "src/app/layout.tsx": '''import type { Metadata } from "next";
import { Providers } from "./providers";
import "./globals.css";

export const metadata: Metadata = { title: "XRPL EVM dApp", description: "Built with XRPLBuilder" };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return <html lang="en"><body><Providers>{children}</Providers></body></html>;
}
''',
        "src/app/providers.tsx": '''"use client";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { WagmiProvider } from "wagmi";
import { RainbowKitProvider, darkTheme } from "@rainbow-me/rainbowkit";
import { config } from "@/config/wagmi";
import "@rainbow-me/rainbowkit/styles.css";

const queryClient = new QueryClient();

export function Providers({ children }: { children: React.ReactNode }) {
  return (
    <WagmiProvider config={config}>
      <QueryClientProvider client={queryClient}>
        <RainbowKitProvider theme={darkTheme()}>{children}</RainbowKitProvider>
      </QueryClientProvider>
    </WagmiProvider>
  );
}
''',
        "src/app/page.tsx": '''"use client";
import { ConnectButton } from "@rainbow-me/rainbowkit";
import { useAccount, useBalance } from "wagmi";

export default function Home() {
  const { address, isConnected } = useAccount();
  const { data: balance } = useBalance({ address });

  return (
    <main className="min-h-screen bg-gray-900 text-white p-8">
      <div className="flex justify-between items-center mb-8">
        <h1 className="text-3xl font-bold">XRPL EVM dApp</h1>
        <ConnectButton />
      </div>
      {isConnected && balance && (
        <p className="text-2xl">{parseFloat(balance.formatted).toFixed(4)} {balance.symbol}</p>
      )}
    </main>
  );
}
''',
        "src/app/globals.css": "@tailwind base;\n@tailwind components;\n@tailwind utilities;\n",
        "src/config/wagmi.ts": '''import { getDefaultConfig } from "@rainbow-me/rainbowkit";
import { defineChain } from "viem";

export const xrplEvmDevnet = defineChain({
  id: 1440002,
  name: "XRPL EVM Devnet",
  nativeCurrency: { name: "XRP", symbol: "XRP", decimals: 18 },
  rpcUrls: { default: { http: ["https://rpc-evm-sidechain.xrpl.org"] } },
  blockExplorers: { default: { name: "Explorer", url: "https://explorer.xrplevm.org" } },
});

export const xrplEvmTestnet = defineChain({
  id: 1440001,
  name: "XRPL EVM Testnet",
  nativeCurrency: { name: "XRP", symbol: "XRP", decimals: 18 },
  rpcUrls: { default: { http: ["https://rpc-evm-sidechain.xrpl.org"] } },
  blockExplorers: { default: { name: "Explorer", url: "https://explorer.xrplevm.org" } },
});

export const config = getDefaultConfig({
  appName: "XRPL EVM dApp",
  projectId: process.env.NEXT_PUBLIC_WALLET_CONNECT_ID || "YOUR_PROJECT_ID",
  chains: [xrplEvmDevnet, xrplEvmTestnet],
  ssr: true,
});
''',
        "package.json": '''{
  "name": "xrpl-evm-nextjs-dapp",
  "scripts": { "dev": "next dev", "build": "next build", "start": "next start" },
  "dependencies": {
    "next": "^14.0.0", "react": "^18.2.0", "react-dom": "^18.2.0",
    "wagmi": "^2.5.0", "viem": "^2.21.0",
    "@rainbow-me/rainbowkit": "^2.0.0", "@tanstack/react-query": "^5.0.0"
  },
  "devDependencies": {
    "typescript": "^5.0.0", "@types/react": "^18.0.0", "tailwindcss": "^3.4.0",
    "postcss": "^8.0.0", "autoprefixer": "^10.0.0"
  }
}
''',
        ".env.example": "NEXT_PUBLIC_WALLET_CONNECT_ID=your-walletconnect-project-id\n",
        "tsconfig.json": '{ "compilerOptions": { "target": "ES2017", "lib": ["dom","dom.iterable","esnext"], "jsx": "preserve", "module": "esnext", "moduleResolution": "bundler", "paths": { "@/*": ["./src/*"] }, "strict": true, "skipLibCheck": true, "noEmit": true, "esModuleInterop": true, "incremental": true }, "include": ["**/*.ts","**/*.tsx"], "exclude": ["node_modules"] }\n',
    },
)

FRONTEND_TEMPLATES: Dict[str, FrontendTemplate] = {
    "nextjs_xrpl": NEXTJS_XRPL_TEMPLATE,
    "nextjs_evm": NEXTJS_EVM_TEMPLATE,
}


def select_frontend_template(prompt: str) -> FrontendTemplate:
    """Select best frontend template based on prompt keywords."""
    p = prompt.lower()
    if any(kw in p for kw in ["evm", "wagmi", "metamask", "rainbowkit", "solidity"]):
        return NEXTJS_EVM_TEMPLATE
    return NEXTJS_XRPL_TEMPLATE


def get_frontend_template(name: str) -> Optional[FrontendTemplate]:
    return FRONTEND_TEMPLATES.get(name)


def list_frontend_templates() -> List[FrontendTemplate]:
    return list(FRONTEND_TEMPLATES.values())
