// build-system demo-studio recorder: assemble one recording project from the vendored real-demo-video
// snapshot (references/vendor/real-demo-video/) plus the kit's overrides in this folder.
// Usage: node <kit>/demo-studio/recorder/init.mjs --out <project-repo>/demo
// Node standard library only. Refuses a non-empty --out, as upstream's init.mjs does.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const here=path.dirname(fileURLToPath(import.meta.url));
const kit=path.resolve(here,'..','..');
const vendor=path.join(kit,'references','vendor','real-demo-video');
const args=process.argv.slice(2);
if(args.length!==2||args[0]!=='--out'){console.error('Use: node <kit>/demo-studio/recorder/init.mjs --out <project-repo>/demo');process.exit(1);}
const out=path.resolve(args[1]);
if(fs.existsSync(out)&&fs.readdirSync(out).length){console.error('Output directory must be empty. Existing recordings were not changed.');process.exit(1);}
for(const need of [path.join(vendor,'scripts','speech.mjs'),path.join(vendor,'assets','recording-template')]){
 if(!fs.existsSync(need)){console.error(`Kit checkout is incomplete: missing ${need}`);process.exit(1);}
}
fs.mkdirSync(out,{recursive:true});
// 1. Vendored, unchanged: the speech helper, the preview helper and the whole template (dotfiles included).
for(const file of ['speech.mjs','preview.py'])fs.copyFileSync(path.join(vendor,'scripts',file),path.join(out,file));
fs.cpSync(path.join(vendor,'assets','recording-template'),out,{recursive:true});
// 2. Kit overrides: patched capture/compose, the re-pinned package.json, and the kit-only helpers (finish, cards,
//    browser resolution, the detached job runner, the default kokoro-onnx voice and its on-demand model
//    fetcher + pins). Nothing here downloads a model: that happens only when the voice step runs.
for(const file of ['capture.mjs','compose.py','package.json','finish.py','cards.mjs','browser.mjs','run.mjs','voice_kokoro_onnx.py','voice_fetch.py','voice_models.json'])fs.copyFileSync(path.join(here,file),path.join(out,file));
const posix=p=>p.replaceAll('\\','/');
const plan=posix(path.join(here,'plan_from_script.py'));
console.log(JSON.stringify({
 project:posix(out),
 next:[
  `cd "${posix(out)}"`,
  'npm install',
  `python "${plan}" --script ../docs/demo/<YYYY-MM-DD>-demo-script.md --out plan.json`,
  'node run.mjs voice            (background: Kokoro via kokoro-onnx; starts now, overlaps setup and recording)',
  'node browser.mjs              (Chromium + Playwright ffmpeg, from the tools cache or downloaded into it)',
  'write record.mjs from the approved script, then: node run.mjs record',
  'approve from build/<id>.png + build/recording.json (optional moving proof: node run.mjs proof)',
  'node run.mjs wait voice, then: node speech.mjs --audio-dir build/voice',
  'node run.mjs compose, then: node run.mjs finish [--music <file>]   (node run.mjs status after a dropped session)'
 ],
 note:'Windows PowerShell 5.1: use py instead of python if python is not on PATH, and npm.cmd/npx.cmd if npm.ps1 is blocked by the execution policy. The voice job uses DEMO_VOICE_PYTHON or the tools-cache venv-voice (references/demo-stack.md). plan.json is generated from the approved script; never edit it by hand.'
},null,2));
