// news-image-20261204: a newspaper front page summing up Friday 4 December 2026.
// The page is drawn by generate.py (PIL, no network, deterministic) and shipped
// here as entry.png; this program copies it byte for byte to /output/entry.png.
// It never deletes anything and writes only that one file.
//
// Local run:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync } from 'node:fs';
import { mkdirSync } from 'node:fs';
import { join } from 'node:path';

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
mkdirSync(outDir, { recursive: true });
copyFileSync(new URL('./entry.png', import.meta.url), join(outDir, 'entry.png'));
