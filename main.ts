import { copyFileSync, existsSync, mkdirSync, readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

// news-image-20261125 v2: copy the pre-rendered entry.png to the output dir.
// Node 22, stdlib only. No arguments needed: `node main.ts` just works.
// The output directory comes from MAKEFUN_OUTPUT_DIR, default '/output'.
// The source image is resolved from this file's own directory (repoDir),
// never from the working directory, so the grader can run it from anywhere.
const repoDir = dirname(fileURLToPath(import.meta.url));
const src = join(repoDir, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR?.trim() || "/output";
const dst = join(outDir, "entry.png");

const PNG_MAGIC = "89504e470d0a1a0a";
const MAX_BYTES = 1048576;

function fail(message: string): never {
  throw new Error(`news-image-20261125 v2: ${message}`);
}

function parsePng(buf: Buffer): { width: number; height: number } {
  if (buf.length < 8 || buf.subarray(0, 8).toString("hex") !== PNG_MAGIC) {
    fail("entry.png is not a PNG (bad magic bytes)");
  }
  // Walk the chunk chain: each chunk is length(4) + type(4) + data + crc(4).
  // The first chunk must be IHDR (13 bytes: width, height, ...); the file
  // must end with a complete IEND chunk, or the image is truncated.
  let offset = 8;
  let sawIhdr = false;
  let sawIend = false;
  let width = 0;
  let height = 0;
  while (offset + 8 <= buf.length) {
    const length = buf.readUInt32BE(offset);
    const type = buf.toString("latin1", offset + 4, offset + 8);
    const dataEnd = offset + 8 + length;
    if (dataEnd + 4 > buf.length) {
      fail(`PNG chunk ${type} at offset ${offset} is truncated`);
    }
    if (!sawIhdr) {
      if (type !== "IHDR" || length !== 13) {
        fail("PNG must start with a 13-byte IHDR chunk");
      }
      width = buf.readUInt32BE(offset + 8);
      height = buf.readUInt32BE(offset + 12);
      sawIhdr = true;
    }
    if (type === "IEND") {
      if (length !== 0 || dataEnd + 4 !== buf.length) {
        fail("IEND chunk must be the last chunk of the file");
      }
      sawIend = true;
      break;
    }
    offset = dataEnd + 4;
  }
  if (!sawIhdr || !sawIend) {
    fail("PNG is incomplete (missing IHDR or IEND chunk)");
  }
  return { width, height };
}

if (!existsSync(src)) {
  fail(`missing entry image: ${src}`);
}
const buf = readFileSync(src);
const { width, height } = parsePng(buf);
if (width !== 1024 || height !== 1024) {
  fail(`entry.png must be 1024x1024, got ${width}x${height}`);
}
if (buf.length >= MAX_BYTES) {
  fail(`entry.png must be under 1 MiB, got ${buf.length} bytes`);
}

mkdirSync(outDir, { recursive: true });
copyFileSync(src, dst);

const outBuf = readFileSync(dst);
const srcHash = createHash("sha256").update(buf).digest("hex");
const outHash = createHash("sha256").update(outBuf).digest("hex");
if (srcHash !== outHash) {
  fail(`output hash mismatch: ${outHash} != ${srcHash}`);
}
if (outBuf.length >= MAX_BYTES) {
  fail(`output must be under 1 MiB, got ${outBuf.length} bytes`);
}
console.log(`verified entry.png: 1024x1024 PNG, ${buf.length} bytes`);
console.log(`wrote ${dst} (${outBuf.length} bytes, sha256 ${outHash})`);
