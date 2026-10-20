// Run the recovered check without editing historical sources or writing to /tmp.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const legacy = path.join(root, 'apps', 'legacy-site');
const cache = path.join(root, '.cache');
fs.mkdirSync(cache, {recursive:true});
let check = fs.readFileSync(path.join(legacy, 'check.mjs'), 'utf8');
check = check.replace("'./dist/three.module.js'", JSON.stringify(pathToFileURL(path.join(legacy,'dist','three.module.js')).href));
check = check.replace("'/tmp/casa-plan-data.json'", JSON.stringify(path.join(cache,'legacy-scene-check.json')));
check = check.replace('/^import .*?;\\n/', '/^import .*?;\\r?\\n/');
const runner = path.join(cache, 'legacy-check.mjs');
fs.writeFileSync(runner, check);
process.chdir(legacy);
await import(pathToFileURL(runner).href);
