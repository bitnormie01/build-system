// build-system demo-studio recorder (kit-only; not part of the vendored real-demo-video snapshot).
// Finds a Chromium for the recorder from a source that works, and makes sure Playwright's own ffmpeg
// (which recordVideo needs) exists. capture.mjs calls resolveChromium() and ensurePlaywrightFfmpeg().
//
// Chromium resolution order (the first that works wins, and is logged):
//   1. CHROMIUM_EXECUTABLE, if that file exists;
//   2. the tools cache: Chrome for Testing at the exact version the pinned Playwright expects;
//   3. download that build into the tools cache: npx @puppeteer/browsers install chrome@<version>;
//   4. last, npx playwright install chromium (Playwright's own download host).
// Tools cache: BUILD_SYSTEM_CACHE, else %LOCALAPPDATA%\build-system\cache (Windows) or
// ~/.cache/build-system (elsewhere). It holds binaries and models only, never a browser profile:
// every recording still launches a fresh, history-free browser context.
//
// CLI, run in the demo/ project:
//   node browser.mjs           resolve (downloading if needed) and print the result as JSON
//   node browser.mjs --check   resolve without downloading; exit 1 if anything is missing (tollgate row 20)
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {spawnSync} from 'node:child_process';
import {createRequire} from 'node:module';
import {fileURLToPath} from 'node:url';

// Pinned with the date checked: 2026-12-20.
export const PUPPETEER_BROWSERS='@puppeteer/browsers@3.3.3';

export function cacheDir(){
 if(process.env.BUILD_SYSTEM_CACHE)return path.resolve(process.env.BUILD_SYSTEM_CACHE);
 if(process.platform==='win32')return path.join(process.env.LOCALAPPDATA||path.join(os.homedir(),'AppData','Local'),'build-system','cache');
 return path.join(os.homedir(),'.cache','build-system');
}

const log=message=>console.log(`[browser] ${message}`);
// The line of a failed command's output that says why (not a closing brace of a stack dump).
const why=result=>{
 const lines=String(`${result.stderr||''}\n${result.stdout||''}`).split(/\r?\n/).map(l=>l.trim()).filter(Boolean);
 return lines.find(l=>/error|failed|denied|forbidden|\b40[0-9]\b|ECONN|ENOTFOUND|ETIMEDOUT/i.test(l))||lines.filter(l=>!/^[\]}),]+$/.test(l)).pop()||String(result.error||'no output');
};
const exists=file=>{try{return fs.statSync(file).isFile();}catch{return false;}};

function playwrightCore(project){
 const require=createRequire(process.env.PLAYWRIGHT_PACKAGE||path.join(path.resolve(project),'package.json'));
 const corePackage=require.resolve('playwright-core/package.json');
 const browsers=JSON.parse(fs.readFileSync(path.join(path.dirname(corePackage),'browsers.json'),'utf8')).browsers;
 return {require,root:path.dirname(corePackage),browsers};
}

// Windows needs a shell to run npx.cmd (Node refuses .cmd files without one), so quote every argument.
function npx(args,{cwd}){
 const win=process.platform==='win32';
 const command=win?'npx.cmd':'npx';
 const quoted=win?args.map(a=>/[\s"&|<>^]/.test(a)?`"${a.replaceAll('"','""')}"`:a):args;
 // A stalled download must not hang the take: give up after 10 minutes and fall through to the next source.
 return spawnSync(command,['--yes',...quoted],{cwd,encoding:'utf8',shell:win,windowsHide:true,stdio:['ignore','pipe','pipe'],timeout:600000});
}

// Chrome for Testing executables, as @puppeteer/browsers lays them out under <cache>/chrome/chrome/.
function chromeForTestingPath(root,version){
 const dir=path.join(root,'chrome');
 let entries=[];try{entries=fs.readdirSync(dir);}catch{return null;}
 for(const entry of entries.filter(e=>e.endsWith(`-${version}`))){
  const base=path.join(dir,entry);
  const candidates=[
   path.join(base,'chrome-linux64','chrome'),
   path.join(base,'chrome-win64','chrome.exe'),
   path.join(base,'chrome-win32','chrome.exe'),
   path.join(base,'chrome-mac-arm64','Google Chrome for Testing.app','Contents','MacOS','Google Chrome for Testing'),
   path.join(base,'chrome-mac-x64','Google Chrome for Testing.app','Contents','MacOS','Google Chrome for Testing'),
  ];
  const found=candidates.find(exists);
  if(found)return found;
 }
 return null;
}

/**
 * @param {{project?:string, install?:boolean}} options  install:false only looks (tollgate --check).
 * @returns {Promise<{executablePath:string, source:string, version:string}>}
 */
export async function resolveChromium({project=process.cwd(),install=true}={}){
 const {require,browsers}=playwrightCore(project);
 const version=browsers.find(b=>b.name==='chromium').browserVersion;
 const pick=(source,executablePath)=>{log(`chromium ${version} from ${source}: ${executablePath}`);return {executablePath,source,version};};
 // 1. An explicit executable.
 if(process.env.CHROMIUM_EXECUTABLE){
  if(exists(process.env.CHROMIUM_EXECUTABLE))return pick('CHROMIUM_EXECUTABLE',process.env.CHROMIUM_EXECUTABLE);
  log(`CHROMIUM_EXECUTABLE is set but ${process.env.CHROMIUM_EXECUTABLE} does not exist; trying the next source`);
 }
 // 2. The tools cache.
 const chromeRoot=path.join(cacheDir(),'chrome');
 const cached=chromeForTestingPath(chromeRoot,version);
 if(cached)return pick('tools cache',cached);
 if(install){
  // 3. Chrome for Testing from Google's own storage, at Playwright's expected version.
  fs.mkdirSync(chromeRoot,{recursive:true});
  const result=npx([PUPPETEER_BROWSERS,'install',`chrome@${version}`,'--path',chromeRoot],{cwd:project});
  const installed=chromeForTestingPath(chromeRoot,version);
  if(result.status===0&&installed)return pick('Chrome for Testing download (tools cache)',installed);
  log(`Chrome for Testing download failed: ${why(result)}`);
  // 4. Playwright's own download.
  const pw=npx(['playwright','install','chromium'],{cwd:project});
  if(pw.status!==0)log(`npx playwright install chromium failed: ${why(pw)}`);
 }
 const {chromium}=require('playwright');
 if(exists(chromium.executablePath()))return pick('Playwright install',chromium.executablePath());
 throw new Error(`No Chromium found for the recorder (wanted Chrome for Testing ${version}). Set CHROMIUM_EXECUTABLE to a Chrome/Chromium ${version.split('.')[0]} executable, or allow downloads from storage.googleapis.com or Playwright's host, then run: node browser.mjs`);
}

function hasVp9(ffmpeg){
 const r=spawnSync(ffmpeg,['-hide_banner','-encoders'],{encoding:'utf8',windowsHide:true});
 return r.status===0&&/libvpx-vp9/.test(r.stdout);
}

function systemFfmpeg(){
 const names=process.platform==='win32'?['ffmpeg.exe']:['ffmpeg'];
 const found=[];
 if(process.env.DEMO_FFMPEG)found.push(process.env.DEMO_FFMPEG);
 for(const dir of (process.env.PATH||'').split(path.delimiter).filter(Boolean))for(const name of names)found.push(path.join(dir,name));
 const real=found.filter(exists).map(f=>{try{return fs.realpathSync(f);}catch{return f;}});
 return real.find(hasVp9)||null;
}

/**
 * recordVideo encodes with Playwright's own ffmpeg (ffmpeg-<revision>/ffmpeg-{linux,mac,win64.exe} in
 * Playwright's browsers folder). If `npx playwright install ffmpeg` is refused, put a system ffmpeg
 * that has libvpx-vp9 at that path (a symlink; a copy on Windows).
 * @returns {Promise<{path:string, source:string}>}
 */
export async function ensurePlaywrightFfmpeg({project=process.cwd(),install=true}={}){
 const {root,browsers}=playwrightCore(project);
 const revision=browsers.find(b=>b.name==='ffmpeg').revision;
 const env=process.env.PLAYWRIGHT_BROWSERS_PATH;
 const defaultCache=process.platform==='win32'?(process.env.LOCALAPPDATA||path.join(os.homedir(),'AppData','Local'))
  :process.platform==='darwin'?path.join(os.homedir(),'Library','Caches'):(process.env.XDG_CACHE_HOME||path.join(os.homedir(),'.cache'));
 const registry=env==='0'?path.join(root,'.local-browsers'):env?path.resolve(env):path.join(defaultCache,'ms-playwright');
 const name=process.platform==='win32'?'ffmpeg-win64.exe':process.platform==='darwin'?'ffmpeg-mac':'ffmpeg-linux';
 const target=path.join(registry,`ffmpeg-${revision}`,name);
 const pick=(source)=>{log(`Playwright ffmpeg from ${source}: ${target}`);return {path:target,source};};
 if(exists(target))return pick('already installed');
 if(!install)throw new Error(`Playwright's ffmpeg is missing at ${target}. Run: node browser.mjs`);
 const pw=npx(['playwright','install','ffmpeg'],{cwd:project});
 if(pw.status===0&&exists(target))return pick('npx playwright install ffmpeg');
 log(`npx playwright install ffmpeg failed: ${why(pw)}`);
 const system=systemFfmpeg();
 if(!system)throw new Error(`Playwright's ffmpeg is missing at ${target}, its download failed, and no ffmpeg with libvpx-vp9 was found (DEMO_FFMPEG or PATH). Install one (gyan.dev "full" on Windows) and run: node browser.mjs`);
 fs.mkdirSync(path.dirname(target),{recursive:true});
 if(process.platform==='win32')fs.copyFileSync(system,target);
 else fs.symlinkSync(path.resolve(system),target);
 // A copied shim (Scoop, Chocolatey) or a shared build without its DLLs won't run from the new place.
 if(!hasVp9(target)){
  fs.rmSync(target,{force:true});
  throw new Error(`${system} has libvpx-vp9 but does not run from ${target} (a shim or a shared build). Point DEMO_FFMPEG at a static ffmpeg.exe (gyan.dev "full") and run: node browser.mjs`);
 }
 return pick(`system ffmpeg with libvpx-vp9 (${system})`);
}

if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 const check=process.argv.includes('--check');
 try{
  const chromium=await resolveChromium({install:!check});
  const ffmpeg=await ensurePlaywrightFfmpeg({install:!check});
  console.log(JSON.stringify({cache:cacheDir(),chromium,ffmpeg},null,2));
 }catch(error){console.error(error.message);process.exit(1);}
}
