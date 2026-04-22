"""Backend templates for XRPL dApp backends with NestJS and Express."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class BackendTemplate:
    name: str
    description: str
    framework: str
    files: Dict[str, str]
    keywords: List[str] = field(default_factory=list)


NESTJS_XRPL_TEMPLATE = BackendTemplate(
    name="NestJS + XRPL",
    description="Full NestJS backend with xrpl.js integration",
    framework="nestjs",
    keywords=["backend", "nestjs", "api", "xrpl"],
    files={
        "src/main.ts": '''import { NestFactory } from "@nestjs/core";
import { ValidationPipe } from "@nestjs/common";
import { AppModule } from "./app.module";

async function bootstrap() {
  const app = await NestFactory.create(AppModule);
  app.useGlobalPipes(new ValidationPipe({ whitelist: true, transform: true }));
  app.enableCors();
  await app.listen(process.env.PORT || 3001);
}
bootstrap();
''',
        "src/app.module.ts": '''import { Module } from "@nestjs/common";
import { ConfigModule } from "@nestjs/config";
import { XrplModule } from "./xrpl/xrpl.module";

@Module({
  imports: [ConfigModule.forRoot({ isGlobal: true }), XrplModule],
})
export class AppModule {}
''',
        "src/xrpl/xrpl.module.ts": '''import { Module } from "@nestjs/common";
import { XrplService } from "./xrpl.service";
import { XrplController } from "./xrpl.controller";

@Module({
  providers: [XrplService],
  controllers: [XrplController],
  exports: [XrplService],
})
export class XrplModule {}
''',
        "src/xrpl/xrpl.service.ts": '''import { Injectable, OnModuleInit, OnModuleDestroy } from "@nestjs/common";
import { ConfigService } from "@nestjs/config";
import { Client, Wallet } from "xrpl";

@Injectable()
export class XrplService implements OnModuleInit, OnModuleDestroy {
  private client: Client;
  private wallet: Wallet;

  constructor(private config: ConfigService) {}

  async onModuleInit() {
    this.client = new Client(this.config.get("XRPL_WSS", "wss://s.altnet.rippletest.net:51233"));
    await this.client.connect();
    const seed = this.config.get<string>("XRPL_SEED");
    if (seed) this.wallet = Wallet.fromSeed(seed);
  }

  async onModuleDestroy() { await this.client.disconnect(); }

  async getBalance(address: string) {
    const resp = await this.client.request({ command: "account_info", account: address });
    return resp.result.account_data.Balance;
  }

  async sendPayment(destination: string, amount: string) {
    const tx = await this.client.autofill({
      TransactionType: "Payment",
      Account: this.wallet.address,
      Destination: destination,
      Amount: amount,
    });
    const signed = this.wallet.sign(tx);
    return this.client.submitAndWait(signed.tx_blob);
  }
}
''',
        "src/xrpl/xrpl.controller.ts": '''import { Controller, Get, Post, Body, Param } from "@nestjs/common";
import { XrplService } from "./xrpl.service";

@Controller("xrpl")
export class XrplController {
  constructor(private readonly xrplService: XrplService) {}

  @Get("balance/:address")
  async getBalance(@Param("address") address: string) {
    const balance = await this.xrplService.getBalance(address);
    return { address, balance };
  }

  @Post("payment")
  async sendPayment(@Body() body: { destination: string; amount: string }) {
    return this.xrplService.sendPayment(body.destination, body.amount);
  }
}
''',
        ".env.example": "XRPL_WSS=wss://s.altnet.rippletest.net:51233\nXRPL_SEED=sYOUR_SEED\nPORT=3001\n",
        "package.json": '''{
  "name": "xrpl-nestjs-backend",
  "scripts": { "build": "nest build", "start": "nest start", "start:dev": "nest start --watch" },
  "dependencies": {
    "@nestjs/common": "^10.0.0", "@nestjs/core": "^10.0.0", "@nestjs/platform-express": "^10.0.0",
    "@nestjs/config": "^3.1.0", "xrpl": "^3.0.0", "reflect-metadata": "^0.1.13", "rxjs": "^7.8.1",
    "class-validator": "^0.14.0", "class-transformer": "^0.5.1"
  },
  "devDependencies": { "typescript": "^5.0.0", "@nestjs/cli": "^10.0.0", "@types/node": "^20.0.0" }
}
''',
        "tsconfig.json": '{ "compilerOptions": { "module": "commonjs", "target": "ES2021", "outDir": "./dist", "strict": true, "emitDecoratorMetadata": true, "experimentalDecorators": true, "esModuleInterop": true, "skipLibCheck": true } }\n',
    },
)

EXPRESS_XRPL_TEMPLATE = BackendTemplate(
    name="Express + XRPL",
    description="Lightweight Express backend with xrpl.js",
    framework="express",
    keywords=["backend", "express", "api", "xrpl", "lightweight"],
    files={
        "src/index.ts": '''import express from "express";
import cors from "cors";
import { config } from "dotenv";
import { Client, Wallet } from "xrpl";

config();
const app = express();
app.use(cors());
app.use(express.json());

const client = new Client(process.env.XRPL_WSS || "wss://s.altnet.rippletest.net:51233");
let wallet: Wallet;

async function init() {
  await client.connect();
  if (process.env.XRPL_SEED) wallet = Wallet.fromSeed(process.env.XRPL_SEED);
}

app.get("/health", (_, res) => res.json({ status: "ok" }));

app.get("/balance/:address", async (req, res, next) => {
  try {
    const resp = await client.request({ command: "account_info", account: req.params.address });
    res.json({ address: req.params.address, balance: resp.result.account_data.Balance });
  } catch (e) { next(e); }
});

app.post("/payment", async (req, res, next) => {
  try {
    const tx = await client.autofill({
      TransactionType: "Payment", Account: wallet.address,
      Destination: req.body.destination, Amount: req.body.amount,
    });
    const signed = wallet.sign(tx);
    const result = await client.submitAndWait(signed.tx_blob);
    res.json(result);
  } catch (e) { next(e); }
});

init().then(() => app.listen(process.env.PORT || 3001, () => console.log("Server running")));
''',
        ".env.example": "XRPL_WSS=wss://s.altnet.rippletest.net:51233\nXRPL_SEED=sYOUR_SEED\nPORT=3001\n",
        "package.json": '''{
  "name": "xrpl-express-backend",
  "scripts": { "build": "tsc", "start": "node dist/index.js", "dev": "nodemon --exec ts-node src/index.ts" },
  "dependencies": { "express": "^4.18.0", "cors": "^2.8.5", "dotenv": "^16.0.0", "xrpl": "^3.0.0" },
  "devDependencies": {
    "@types/express": "^4.17.0", "@types/cors": "^2.8.0", "@types/node": "^20.0.0",
    "typescript": "^5.0.0", "ts-node": "^10.9.0", "nodemon": "^3.0.0"
  }
}
''',
        "tsconfig.json": '{ "compilerOptions": { "target": "ES2021", "module": "commonjs", "outDir": "./dist", "rootDir": "./src", "strict": true, "esModuleInterop": true, "skipLibCheck": true } }\n',
    },
)

BACKEND_TEMPLATES: Dict[str, BackendTemplate] = {
    "nestjs_xrpl": NESTJS_XRPL_TEMPLATE,
    "express_xrpl": EXPRESS_XRPL_TEMPLATE,
}


def select_backend_template(prompt: str) -> BackendTemplate:
    """Select best backend template based on prompt keywords."""
    p = prompt.lower()
    if any(kw in p for kw in ["express", "lightweight", "simple", "minimal"]):
        return EXPRESS_XRPL_TEMPLATE
    return NESTJS_XRPL_TEMPLATE


def get_backend_template(name: str) -> Optional[BackendTemplate]:
    return BACKEND_TEMPLATES.get(name)


def list_backend_templates() -> List[BackendTemplate]:
    return list(BACKEND_TEMPLATES.values())
