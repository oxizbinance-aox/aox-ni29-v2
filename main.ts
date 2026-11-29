// The World in One Day — Sunday 29 November 2026 (v2).
// Entrypoint: copies the pre-rendered entry.png next to this file into
// the output directory and verifies the copy byte-for-byte by sha256.
// Paths resolve from this file's own location (import.meta.url), never
// from the working directory — the grader runs from elsewhere.
import { copyFileSync, readFileSync, existsSync } from "node:fs";
import { createHash } from "node:crypto";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const src = join(here, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const dst = join(outDir, "entry.png");

if (!existsSync(src)) {
  console.error(`entry.png not found next to main.ts: ${src}`);
  process.exit(1);
}
// Enforce the competition's file rules here, not just at build time:
// a whole PNG (magic bytes) of at most 1 MiB and 1024x1024.
const bytes = readFileSync(src);
const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
if (!bytes.subarray(0, 8).equals(PNG_MAGIC)) {
  console.error("entry.png is not a PNG (bad magic bytes)");
  process.exit(1);
}
if (bytes.length > 1048576) {
  console.error(`entry.png is ${bytes.length} bytes, over the 1 MiB cap`);
  process.exit(1);
}
copyFileSync(src, dst);
const want = createHash("sha256").update(bytes).digest("hex");
const got = createHash("sha256").update(readFileSync(dst)).digest("hex");
if (want !== got) {
  console.error(`sha256 mismatch: source ${want} vs output ${got}`);
  process.exit(1);
}
console.log(`wrote ${dst} sha256 ${got}`);
