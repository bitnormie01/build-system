// build-system demo-studio recorder (kit-only; not part of the vendored real-demo-video snapshot).
// Disconnect-proof jobs: each long step runs as a detached child that outlives the session that
// started it, logs to build/logs/<step>.log and, when it ends, writes build/<step>.done:
// {"exitCode", "startedAt", "endedAt", "seconds"}. A new session runs `node run.mjs status` and carries on.
//
//   node run.mjs voice   [args]   python voice_kokoro_onnx.py --project . [args]   (background narration)
//   node run.mjs record  [args]   node record.mjs [args]
//   node run.mjs compose [args]   python compose.py --project . [args]
//   node run.mjs proof   [args]   python compose.py --project . --proof [args]     (540p moving proof)
//   node run.mjs finish  [args]   python finish.py --project . [args]
//   node run.mjs status [--json]  every step's state
//   node run.mjs wait <step>      block until <step> ends; exit with its exit code (safe to re-run)
//                                 (a job whose runner was killed shows `died`; start it again)
//
// Voice may overlap browser setup and recording; it never overlaps compose, proof or finish (they
// share the CPU, which is what turned a 3-minute export into 23 minutes). This runner refuses to
// start one of those while the voice job runs, and the reverse.
// Python: DEMO_PYTHON (a path to an executable, no arguments), else `py` (Windows) or `python3`. The
// voice step prefers DEMO_VOICE_PYTHON, then the tools-cache venv <cache>/venv-voice, then DEMO_PYTHON
// (references/demo-stack.md §Jobs and §Windows bootstrap), and checks that kokoro-onnx imports before it
// detaches, so a wrong interpreter fails here and not minutes later in the log.
import fs from 'node:fs';
import path from 'node:path';
import {spawn,spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {cacheDir} from './browser.mjs';

const STEPS=['voice','record','compose','proof','finish'];
const ENCODE=['compose','proof','finish'];
// Steps that must not run at the same time as the key.
const CONFLICTS={voice:ENCODE,record:ENCODE,compose:['voice','record','proof','finish'],proof:['voice','record','compose','finish'],finish:['voice','record','compose','proof']};

const root=process.cwd();
const build=path.join(root,'build'),logs=path.join(build,'logs');
const here=fileURLToPath(import.meta.url);
const win=process.platform==='win32';
const defaultPython=process.env.DEMO_PYTHON||(win?'py':'python3');

function voicePython(){
 if(process.env.DEMO_VOICE_PYTHON)return process.env.DEMO_VOICE_PYTHON;
 const venv=path.join(cacheDir(),'venv-voice',win?path.join('Scripts','python.exe'):path.join('bin','python'));
 return fs.existsSync(venv)?venv:defaultPython;
}

function command(step,args){
 switch(step){
  case 'voice':return [voicePython(),['voice_kokoro_onnx.py','--project','.',...args]];
  case 'record':return [process.execPath,['record.mjs',...args]];
  case 'compose':return [defaultPython,['compose.py','--project','.',...args]];
  case 'proof':return [defaultPython,['compose.py','--project','.','--proof',...args]];
  case 'finish':return [defaultPython,['finish.py','--project','.',...args]];
 }
}

const runningFile=step=>path.join(build,`${step}.running`);
const doneFile=step=>path.join(build,`${step}.done`);
const readJson=file=>{try{return JSON.parse(fs.readFileSync(file,'utf8'));}catch{return null;}};
const alive=pid=>{try{process.kill(pid,0);return true;}catch(error){return error.code==='EPERM';}};

function state(step){
 const running=readJson(runningFile(step));
 if(running){
  const seconds=Math.round((Date.now()-Date.parse(running.startedAt))/1000);
  if(running.pid?alive(running.pid):seconds<30)return {step,state:'running',pid:running.pid,startedAt:running.startedAt,seconds};
  return {step,state:'died',startedAt:running.startedAt,note:'the job ended without writing .done (killed or the machine slept); check the log and start it again'};
 }
 const done=readJson(doneFile(step));
 if(done)return {step,state:done.exitCode===0?'done':'failed',...done};
 return {step,state:'not started'};
}

function preflight(step){
 if(step!=='voice')return;
 const python=voicePython();
 const r=spawnSync(python,['-c','import sys;assert (3,10)<=sys.version_info[:2]<=(3,13),sys.version;import kokoro_onnx,soundfile'],{encoding:'utf8',windowsHide:true});
 if(r.status!==0){
  console.error(`Refusing to start voice: ${python} cannot run kokoro-onnx (${String(r.stderr||r.error||'').trim().split(/\r?\n/).pop()}). `+
   `Create the voice venv (references/demo-stack.md §Windows bootstrap; elsewhere §Jobs) or set DEMO_VOICE_PYTHON to a Python 3.10-3.13 with kokoro-onnx==0.6.1 and soundfile.`);
  process.exit(1);
 }
}

function start(step,args){
 preflight(step);
 const busy=[step,...CONFLICTS[step]].map(state).filter(s=>s.state==='running');
 if(busy.length){
  console.error(`Refusing to start ${step}: ${busy.map(s=>`${s.step} is running${s.pid?` (pid ${s.pid})`:''}`).join(', ')}. `+
   (busy.some(s=>s.step==='voice')?'Voice never overlaps compose, proof or finish. ':'')+`Run: node run.mjs wait ${busy[0].step}`);
  process.exit(1);
 }
 fs.mkdirSync(logs,{recursive:true});
 fs.rmSync(doneFile(step),{force:true});
 const log=fs.openSync(path.join(logs,`${step}.log`),'w');
 // Mark the job before it starts, so an immediate `status` already sees it; the child replaces this with its pid.
 fs.writeFileSync(runningFile(step),JSON.stringify({pid:null,startedAt:new Date().toISOString(),command:[step,...args]})+'\n');
 const child=spawn(process.execPath,[here,'__child',step,...args],{cwd:root,detached:true,stdio:['ignore',log,log],windowsHide:true});
 child.unref();
 console.log(`Started ${step} (pid ${child.pid}); log build/logs/${step}.log. Check with: node run.mjs status`);
}

function child(step,args){
 const [cmd,cmdArgs]=command(step,args);
 const startedAt=new Date().toISOString(),t0=Date.now();
 fs.writeFileSync(runningFile(step),JSON.stringify({pid:process.pid,startedAt,command:[cmd,...cmdArgs]})+'\n');
 console.log(`[run] ${startedAt} ${cmd} ${cmdArgs.join(' ')}`);
 // UTF-8 output, so a non-ASCII path in a final print can't fail a job whose stdout is a log file (Windows cp1252).
 const job=spawn(cmd,cmdArgs,{cwd:root,stdio:'inherit',windowsHide:true,env:{...process.env,PYTHONIOENCODING:'utf-8'}});
 let finished=false;
 const finish=(exitCode,signal)=>{
  if(finished)return;finished=true;
  const endedAt=new Date().toISOString(),seconds=Math.round((Date.now()-t0)/100)/10;
  fs.writeFileSync(doneFile(step),JSON.stringify({exitCode,signal:signal||undefined,startedAt,endedAt,seconds})+'\n');
  fs.rmSync(runningFile(step),{force:true});
  console.log(`[run] ${endedAt} ${step} ended: exit ${exitCode}${signal?` (${signal})`:''} after ${seconds}s`);
 };
 job.on('error',error=>{console.error(`[run] could not start ${cmd}: ${error.message}`);finish(127);process.exit(127);});
 job.on('exit',(code,signal)=>{finish(code??1,signal);process.exit(code??1);});
 // A closing terminal (SIGHUP) must not end the job; an explicit stop is passed on to it.
 process.on('SIGHUP',()=>{});
 for(const sig of ['SIGTERM','SIGINT'])process.on(sig,()=>job.kill(sig));
}

async function wait(step){
 for(;;){
  const s=state(step);
  if(s.state==='running'){await new Promise(r=>setTimeout(r,1000));continue;}
  console.log(JSON.stringify(s));
  const log=path.join(logs,`${step}.log`);
  if(fs.existsSync(log))console.log(fs.readFileSync(log,'utf8').trim().split('\n').slice(-8).join('\n'));
  process.exit(s.state==='done'?0:Number.isInteger(s.exitCode)&&s.exitCode>0?s.exitCode:1);
 }
}

const [step,...args]=process.argv.slice(2);
if(step==='__child')child(args[0],args.slice(1));
else if(step==='status'){
 const all=STEPS.map(state);
 if(args.includes('--json'))console.log(JSON.stringify(all,null,2));
 else for(const s of all)console.log(`${s.step.padEnd(8)} ${s.state.padEnd(12)}${s.seconds!==undefined?` ${s.seconds}s`:''}${s.exitCode!==undefined?` exit ${s.exitCode}`:''}${s.note?`  ${s.note}`:''}`);
}
else if(step==='wait'&&STEPS.includes(args[0]))await wait(args[0]);
else if(STEPS.includes(step))start(step,args);
else{console.error('Use: node run.mjs <voice|record|compose|proof|finish> [args] | status [--json] | wait <step>');process.exit(1);}
