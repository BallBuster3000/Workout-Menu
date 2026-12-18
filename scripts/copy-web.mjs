// Copies the web app (app/) into www/ for the store app (Capacitor). This is a copy, not a build:
// the files are the same ones GitHub Pages serves. The service worker is left out; the store app
// is updated through the store, and js/boot.js does not register it there.
import { cpSync, rmSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const app = join(root, 'app');
const out = join(root, 'www');
rmSync(out, { recursive: true, force: true });
mkdirSync(out);
for (const f of ['index.html', 'manifest.webmanifest', 'css', 'js', 'img', 'icons']) cpSync(join(app, f), join(out, f), { recursive: true });
// The store app also loads Capacitor's own runtime, which lets js/native.js reach the plugins.
// It is added to the copy only; the web app never loads it.
cpSync(join(root, 'node_modules/@capacitor/core/dist/capacitor.js'), join(out, 'js/capacitor.js'));
const html = readFileSync(join(out, 'index.html'), 'utf8');
const tag = '<script src="js/config.js"></script>';
if (!html.includes(tag)) throw new Error('index.html no longer loads js/config.js first; update scripts/copy-web.mjs');
writeFileSync(join(out, 'index.html'), html.replace(tag, '<script src="js/capacitor.js"></script>\n' + tag));
console.log('Copied the web app to www/');
