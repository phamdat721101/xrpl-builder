"""Native XRPL templates with xrpl.js (TypeScript) and xrpl-py (Python) code."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class NativeTemplate:
    name: str
    description: str
    feature_type: str
    ts_files: Dict[str, str]
    py_files: Dict[str, str]
    keywords: List[str]


AMM_TEMPLATE = NativeTemplate(
    name="AMM (Automated Market Maker)",
    description="Create and manage AMM liquidity pools on XRPL",
    feature_type="amm",
    keywords=["amm", "liquidity", "pool", "automated market maker"],
    ts_files={
        "amm.ts": '''import { Client, Wallet, AMMCreate, AMMDeposit, AMMWithdraw, xrpToDrops } from "xrpl";

const client = new Client("wss://s.altnet.rippletest.net:51233");

export async function createAMM(wallet: Wallet, asset1: string, asset2: { currency: string; issuer: string; value: string }) {
  await client.connect();
  const tx: AMMCreate = {
    TransactionType: "AMMCreate",
    Account: wallet.address,
    Amount: xrpToDrops(asset1),
    Amount2: asset2,
    TradingFee: 500,
  };
  const result = await client.submitAndWait(tx, { wallet });
  await client.disconnect();
  return result;
}

export async function depositToAMM(wallet: Wallet, asset: { currency: string; issuer: string }, amount: string) {
  await client.connect();
  const tx: AMMDeposit = {
    TransactionType: "AMMDeposit",
    Account: wallet.address,
    Asset: { currency: "XRP" },
    Asset2: asset,
    Amount: xrpToDrops(amount),
    Flags: 0x00080000, // tfSingleAsset
  };
  const result = await client.submitAndWait(tx, { wallet });
  await client.disconnect();
  return result;
}

export async function withdrawFromAMM(wallet: Wallet, asset: { currency: string; issuer: string }, amount: string) {
  await client.connect();
  const tx: AMMWithdraw = {
    TransactionType: "AMMWithdraw",
    Account: wallet.address,
    Asset: { currency: "XRP" },
    Asset2: asset,
    Amount: xrpToDrops(amount),
    Flags: 0x00080000, // tfSingleAsset
  };
  const result = await client.submitAndWait(tx, { wallet });
  await client.disconnect();
  return result;
}
''',
    },
    py_files={
        "amm.py": '''from xrpl.clients import JsonRpcClient
from xrpl.models import AMMCreate, AMMDeposit, AMMWithdraw, IssuedCurrencyAmount, XRP
from xrpl.transaction import submit_and_wait
from xrpl.wallet import Wallet
from xrpl.utils import xrp_to_drops

client = JsonRpcClient("https://s.altnet.rippletest.net:51234")

def create_amm(wallet: Wallet, xrp_amount: str, token: IssuedCurrencyAmount):
    tx = AMMCreate(
        account=wallet.address,
        amount=xrp_to_drops(float(xrp_amount)),
        amount2=token,
        trading_fee=500,
    )
    return submit_and_wait(tx, client, wallet)

def deposit_to_amm(wallet: Wallet, asset2: dict, amount: str):
    tx = AMMDeposit(
        account=wallet.address,
        asset=XRP(),
        asset2=asset2,
        amount=xrp_to_drops(float(amount)),
        flags=0x00080000,
    )
    return submit_and_wait(tx, client, wallet)

def withdraw_from_amm(wallet: Wallet, asset2: dict, amount: str):
    tx = AMMWithdraw(
        account=wallet.address,
        asset=XRP(),
        asset2=asset2,
        amount=xrp_to_drops(float(amount)),
        flags=0x00080000,
    )
    return submit_and_wait(tx, client, wallet)
''',
    },
)

DEX_TEMPLATE = NativeTemplate(
    name="DEX (Decentralized Exchange)",
    description="Create and manage offers on the XRPL DEX order book",
    feature_type="dex",
    keywords=["dex", "offer", "trade", "orderbook"],
    ts_files={
        "dex.ts": '''import { Client, Wallet, OfferCreate, OfferCancel, xrpToDrops } from "xrpl";

const client = new Client("wss://s.altnet.rippletest.net:51233");

export async function createOffer(wallet: Wallet, takerPays: string, takerGets: { currency: string; issuer: string; value: string }) {
  await client.connect();
  const tx: OfferCreate = {
    TransactionType: "OfferCreate",
    Account: wallet.address,
    TakerPays: xrpToDrops(takerPays),
    TakerGets: takerGets,
  };
  const result = await client.submitAndWait(tx, { wallet });
  await client.disconnect();
  return result;
}

export async function cancelOffer(wallet: Wallet, offerSequence: number) {
  await client.connect();
  const tx: OfferCancel = {
    TransactionType: "OfferCancel",
    Account: wallet.address,
    OfferSequence: offerSequence,
  };
  const result = await client.submitAndWait(tx, { wallet });
  await client.disconnect();
  return result;
}

export async function getOrderBook(takerPays: object, takerGets: object) {
  await client.connect();
  const orderbook = await client.request({
    command: "book_offers",
    taker_pays: takerPays,
    taker_gets: takerGets,
    limit: 10,
  });
  await client.disconnect();
  return orderbook.result;
}
''',
    },
    py_files={
        "dex.py": '''from xrpl.clients import JsonRpcClient
from xrpl.models import OfferCreate, OfferCancel, BookOffers, XRP, IssuedCurrency
from xrpl.transaction import submit_and_wait
from xrpl.wallet import Wallet
from xrpl.utils import xrp_to_drops

client = JsonRpcClient("https://s.altnet.rippletest.net:51234")

def create_offer(wallet: Wallet, taker_pays_xrp: str, taker_gets: dict):
    tx = OfferCreate(
        account=wallet.address,
        taker_pays=xrp_to_drops(float(taker_pays_xrp)),
        taker_gets=taker_gets,
    )
    return submit_and_wait(tx, client, wallet)

def cancel_offer(wallet: Wallet, offer_sequence: int):
    tx = OfferCancel(
        account=wallet.address,
        offer_sequence=offer_sequence,
    )
    return submit_and_wait(tx, client, wallet)

def get_order_book(taker_pays: dict, taker_gets: dict):
    req = BookOffers(taker_pays=taker_pays, taker_gets=taker_gets, limit=10)
    return client.request(req).result
''',
    },
)

NFTOKEN_TEMPLATE = NativeTemplate(
    name="NFToken",
    description="Mint and trade NFTs using XRPL native NFToken",
    feature_type="nftoken",
    keywords=["nft", "nftoken", "mint", "collection"],
    ts_files={
        "nftoken.ts": '''import { Client, Wallet, NFTokenMint, NFTokenCreateOffer, NFTokenAcceptOffer, convertStringToHex } from "xrpl";

const client = new Client("wss://s.altnet.rippletest.net:51233");

export async function mintNFToken(wallet: Wallet, uri: string, taxon: number = 0) {
  await client.connect();
  const tx: NFTokenMint = {
    TransactionType: "NFTokenMint",
    Account: wallet.address,
    URI: convertStringToHex(uri),
    NFTokenTaxon: taxon,
    Flags: 8, // tfTransferable
  };
  const result = await client.submitAndWait(tx, { wallet });
  await client.disconnect();
  return result;
}

export async function createSellOffer(wallet: Wallet, nftokenId: string, amount: string) {
  await client.connect();
  const tx: NFTokenCreateOffer = {
    TransactionType: "NFTokenCreateOffer",
    Account: wallet.address,
    NFTokenID: nftokenId,
    Amount: amount,
    Flags: 1, // tfSellNFToken
  };
  const result = await client.submitAndWait(tx, { wallet });
  await client.disconnect();
  return result;
}

export async function acceptOffer(wallet: Wallet, sellOfferId: string) {
  await client.connect();
  const tx: NFTokenAcceptOffer = {
    TransactionType: "NFTokenAcceptOffer",
    Account: wallet.address,
    NFTokenSellOffer: sellOfferId,
  };
  const result = await client.submitAndWait(tx, { wallet });
  await client.disconnect();
  return result;
}
''',
    },
    py_files={
        "nftoken.py": '''from xrpl.clients import JsonRpcClient
from xrpl.models import NFTokenMint, NFTokenCreateOffer, NFTokenAcceptOffer
from xrpl.transaction import submit_and_wait
from xrpl.wallet import Wallet
from xrpl.utils import str_to_hex

client = JsonRpcClient("https://s.altnet.rippletest.net:51234")

def mint_nftoken(wallet: Wallet, uri: str, taxon: int = 0):
    tx = NFTokenMint(
        account=wallet.address,
        uri=str_to_hex(uri),
        nftoken_taxon=taxon,
        flags=8,
    )
    return submit_and_wait(tx, client, wallet)

def create_sell_offer(wallet: Wallet, nftoken_id: str, amount: str):
    tx = NFTokenCreateOffer(
        account=wallet.address,
        nftoken_id=nftoken_id,
        amount=amount,
        flags=1,
    )
    return submit_and_wait(tx, client, wallet)

def accept_offer(wallet: Wallet, sell_offer_id: str):
    tx = NFTokenAcceptOffer(
        account=wallet.address,
        nftoken_sell_offer=sell_offer_id,
    )
    return submit_and_wait(tx, client, wallet)
''',
    },
)

ESCROW_TEMPLATE = NativeTemplate(
    name="Escrow",
    description="Time-locked and conditional escrow payments on XRPL",
    feature_type="escrow",
    keywords=["escrow", "timelock", "conditional"],
    ts_files={
        "escrow.ts": '''import { Client, Wallet, EscrowCreate, EscrowFinish, EscrowCancel, xrpToDrops, isoTimeToRippleTime } from "xrpl";

const client = new Client("wss://s.altnet.rippletest.net:51233");

export async function createEscrow(wallet: Wallet, destination: string, amount: string, finishAfterISO: string) {
  await client.connect();
  const tx: EscrowCreate = {
    TransactionType: "EscrowCreate",
    Account: wallet.address,
    Destination: destination,
    Amount: xrpToDrops(amount),
    FinishAfter: isoTimeToRippleTime(finishAfterISO),
  };
  const result = await client.submitAndWait(tx, { wallet });
  await client.disconnect();
  return result;
}

export async function finishEscrow(wallet: Wallet, owner: string, offerSequence: number) {
  await client.connect();
  const tx: EscrowFinish = {
    TransactionType: "EscrowFinish",
    Account: wallet.address,
    Owner: owner,
    OfferSequence: offerSequence,
  };
  const result = await client.submitAndWait(tx, { wallet });
  await client.disconnect();
  return result;
}

export async function cancelEscrow(wallet: Wallet, owner: string, offerSequence: number) {
  await client.connect();
  const tx: EscrowCancel = {
    TransactionType: "EscrowCancel",
    Account: wallet.address,
    Owner: owner,
    OfferSequence: offerSequence,
  };
  const result = await client.submitAndWait(tx, { wallet });
  await client.disconnect();
  return result;
}
''',
    },
    py_files={
        "escrow.py": '''from xrpl.clients import JsonRpcClient
from xrpl.models import EscrowCreate, EscrowFinish, EscrowCancel
from xrpl.transaction import submit_and_wait
from xrpl.wallet import Wallet
from xrpl.utils import xrp_to_drops, datetime_to_ripple_time
from datetime import datetime

client = JsonRpcClient("https://s.altnet.rippletest.net:51234")

def create_escrow(wallet: Wallet, destination: str, amount: str, finish_after: datetime):
    tx = EscrowCreate(
        account=wallet.address,
        destination=destination,
        amount=xrp_to_drops(float(amount)),
        finish_after=datetime_to_ripple_time(finish_after),
    )
    return submit_and_wait(tx, client, wallet)

def finish_escrow(wallet: Wallet, owner: str, offer_sequence: int):
    tx = EscrowFinish(
        account=wallet.address,
        owner=owner,
        offer_sequence=offer_sequence,
    )
    return submit_and_wait(tx, client, wallet)

def cancel_escrow(wallet: Wallet, owner: str, offer_sequence: int):
    tx = EscrowCancel(
        account=wallet.address,
        owner=owner,
        offer_sequence=offer_sequence,
    )
    return submit_and_wait(tx, client, wallet)
''',
    },
)

PAYMENT_CHANNEL_TEMPLATE = NativeTemplate(
    name="Payment Channel",
    description="Micropayment streaming via XRPL payment channels",
    feature_type="payment_channel",
    keywords=["payment channel", "micropayment", "streaming"],
    ts_files={
        "payment_channel.ts": '''import { Client, Wallet, PaymentChannelCreate, PaymentChannelClaim, xrpToDrops, isoTimeToRippleTime } from "xrpl";

const client = new Client("wss://s.altnet.rippletest.net:51233");

export async function createPaymentChannel(wallet: Wallet, destination: string, amount: string, settleDelay: number) {
  await client.connect();
  const tx: PaymentChannelCreate = {
    TransactionType: "PaymentChannelCreate",
    Account: wallet.address,
    Destination: destination,
    Amount: xrpToDrops(amount),
    SettleDelay: settleDelay,
    PublicKey: wallet.publicKey,
  };
  const result = await client.submitAndWait(tx, { wallet });
  await client.disconnect();
  return result;
}

export async function claimPaymentChannel(wallet: Wallet, channel: string, balance: string, amount: string) {
  await client.connect();
  const tx: PaymentChannelClaim = {
    TransactionType: "PaymentChannelClaim",
    Account: wallet.address,
    Channel: channel,
    Balance: xrpToDrops(balance),
    Amount: xrpToDrops(amount),
  };
  const result = await client.submitAndWait(tx, { wallet });
  await client.disconnect();
  return result;
}
''',
    },
    py_files={
        "payment_channel.py": '''from xrpl.clients import JsonRpcClient
from xrpl.models import PaymentChannelCreate, PaymentChannelClaim
from xrpl.transaction import submit_and_wait
from xrpl.wallet import Wallet
from xrpl.utils import xrp_to_drops

client = JsonRpcClient("https://s.altnet.rippletest.net:51234")

def create_payment_channel(wallet: Wallet, destination: str, amount: str, settle_delay: int):
    tx = PaymentChannelCreate(
        account=wallet.address,
        destination=destination,
        amount=xrp_to_drops(float(amount)),
        settle_delay=settle_delay,
        public_key=wallet.public_key,
    )
    return submit_and_wait(tx, client, wallet)

def claim_payment_channel(wallet: Wallet, channel: str, balance: str, amount: str):
    tx = PaymentChannelClaim(
        account=wallet.address,
        channel=channel,
        balance=xrp_to_drops(float(balance)),
        amount=xrp_to_drops(float(amount)),
    )
    return submit_and_wait(tx, client, wallet)
''',
    },
)

NATIVE_TEMPLATES = {
    "amm": AMM_TEMPLATE,
    "dex": DEX_TEMPLATE,
    "nftoken": NFTOKEN_TEMPLATE,
    "escrow": ESCROW_TEMPLATE,
    "payment_channel": PAYMENT_CHANNEL_TEMPLATE,
}


def select_native_template(prompt: str) -> NativeTemplate:
    lower = prompt.lower()
    for t in NATIVE_TEMPLATES.values():
        if any(kw in lower for kw in t.keywords):
            return t
    return AMM_TEMPLATE


def get_native_template(feature_type: str) -> Optional[NativeTemplate]:
    return NATIVE_TEMPLATES.get(feature_type)


def list_native_templates() -> List[NativeTemplate]:
    return list(NATIVE_TEMPLATES.values())
