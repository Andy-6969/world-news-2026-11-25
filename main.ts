import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const pngSignature = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]);
const pngTrailer = Buffer.from('0000000049454e44ae426082', 'hex');
const image = readFileSync(new URL('./entry.png', import.meta.url));
const maxBytes = 1024 * 1024;
const maxSide = 1024;

/** Verify the shipped image before writing anything to the output folder. */
function validateCover(bytes) {
  if (bytes.length > maxBytes || bytes.length < 45) {
    throw new Error('The cover must fit within 1 MiB.');
  }
  const hasHeader = bytes.subarray(0, 8).equals(pngSignature)
    && bytes.readUInt32BE(8) === 13
    && bytes.toString('ascii', 12, 16) === 'IHDR';
  if (!hasHeader) {
    throw new Error('The cover must start with a PNG header.');
  }
  const width = bytes.readUInt32BE(16);
  const height = bytes.readUInt32BE(20);
  if (width < 1 || height < 1 || width > maxSide || height > maxSide) {
    throw new Error('The cover must fit within 1024 by 1024 pixels.');
  }
  if (!bytes.subarray(-pngTrailer.length).equals(pngTrailer)) {
    throw new Error('The cover must end with a PNG trailer.');
  }
}

validateCover(image);
const outputDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
mkdirSync(outputDir, { recursive: true });
writeFileSync(join(outputDir, 'entry.png'), image);
