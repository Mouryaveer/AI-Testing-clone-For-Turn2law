import { spawn } from "node:child_process";
import path from "node:path";

const pythonExecutable = path.resolve(process.cwd(), ".venv", "Scripts", "python.exe");
const sqliteDatabaseUrl = "sqlite:///./storage/dev.db";

function start(command, args, label) {
  const child = spawn(command, args, {
    stdio: "inherit",
  });

  child.on("exit", (code) => {
    if (code && code !== 0) {
      console.error(`${label} exited with code ${code}`);
      process.exit(code);
    }
  });

  return child;
}

const web = start("cmd.exe", ["/c", "pnpm", "--dir", "apps/web", "dev"], "web");
const api = spawn(
  pythonExecutable,
  [
    "-m",
    "uvicorn",
    "app.main:app",
    "--reload",
    "--reload-dir",
    "apps/api",
    "--reload-include",
    "*.env",
    "--reload-include",
    ".env*",
    "--app-dir",
    "apps/api",
  ],
  {
  stdio: "inherit",
  env: {
    ...process.env,
    DATABASE_URL: process.env.DATABASE_URL ?? sqliteDatabaseUrl,
  },
});

api.on("exit", (code) => {
  if (code && code !== 0) {
    console.error(`api exited with code ${code}`);
    process.exit(code);
  }
});

function shutdown() {
  web.kill();
  api.kill();
  process.exit(0);
}

process.on("SIGINT", shutdown);
process.on("SIGTERM", shutdown);
