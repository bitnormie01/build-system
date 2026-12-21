// build-system demo-studio recorder: machine.mjs cpuBudget() (the same cgroup fixtures as
// test_machine_lengths.py) and produce.mjs's length gate. Node built-ins only; no project needed:
//   node --test <kit>/demo-studio/recorder/tests/machine.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {cpuBudget,cgroupCpu} from '../machine.mjs';
import {lengthGate,gateAllowance,gateTable,parseArgs} from '../produce.mjs';

function fixture(files){
 const root=fs.mkdtempSync(path.join(os.tmpdir(),'cgroup '));
 for(const [name,text] of Object.entries(files)){fs.mkdirSync(path.dirname(path.join(root,name)),{recursive:true});fs.writeFileSync(path.join(root,name),text);}
 return root;
}
function budget(files,env={}){
 const saved={root:process.env.DEMO_CGROUP_ROOT,threads:process.env.DEMO_THREADS,par:os.availableParallelism};
 process.env.DEMO_CGROUP_ROOT=fixture(files);
 delete process.env.DEMO_THREADS;Object.assign(process.env,env);
 os.availableParallelism=()=>6;   // six CPUs this process may use, on every platform
 try{return cpuBudget();}
 finally{
  fs.rmSync(process.env.DEMO_CGROUP_ROOT,{recursive:true,force:true});
  saved.root===undefined?delete process.env.DEMO_CGROUP_ROOT:process.env.DEMO_CGROUP_ROOT=saved.root;
  saved.threads===undefined?delete process.env.DEMO_THREADS:process.env.DEMO_THREADS=saved.threads;
  os.availableParallelism=saved.par;
 }
}

test('affinity without a quota',()=>assert.deepEqual(budget({}),{threads:6,affinity:6,quotaCpus:null,override:null}));
test('DEMO_THREADS wins',()=>assert.deepEqual(budget({'cpu.max':'200000 100000\n'},{DEMO_THREADS:'3'}),{threads:3,affinity:6,quotaCpus:2,override:3}));
test('a bad DEMO_THREADS is ignored',()=>{for(const v of ['0','-2','two','1.5'])assert.equal(budget({},{DEMO_THREADS:v}).threads,6,v);});
test('cgroup v2 quota',()=>assert.deepEqual(budget({'cpu.max':'250000 100000\n'}),{threads:2,affinity:6,quotaCpus:2,override:null}));
test('cgroup v2 quota below one CPU still gives one thread',()=>assert.equal(budget({'cpu.max':'50000 100000\n'}).threads,1));
test('cgroup v2 max is no quota',()=>assert.deepEqual(budget({'cpu.max':'max 100000\n'}),{threads:6,affinity:6,quotaCpus:null,override:null}));
test('cgroup v1 quota',()=>assert.deepEqual(budget({'cpu/cpu.cfs_quota_us':'400000\n','cpu/cpu.cfs_period_us':'100000\n'}),{threads:4,affinity:6,quotaCpus:4,override:null}));
test('cgroup v1 joined controllers',()=>assert.equal(budget({'cpu,cpuacct/cpu.cfs_quota_us':'300000\n','cpu,cpuacct/cpu.cfs_period_us':'100000\n'}).quotaCpus,3));
test('cgroup v1 -1 is no quota',()=>assert.deepEqual(budget({'cpu/cpu.cfs_quota_us':'-1\n','cpu/cpu.cfs_period_us':'100000\n'}),{threads:6,affinity:6,quotaCpus:null,override:null}));
test('a quota above affinity uses affinity',()=>assert.equal(budget({'cpu.max':'1600000 100000\n'}).threads,6));

test('cgroupCpu reads v2 and v1 counters',()=>{
 const saved=process.env.DEMO_CGROUP_ROOT;
 try{
  process.env.DEMO_CGROUP_ROOT=fixture({'cpu.stat':'usage_usec 2500000\nuser_usec 2000000\nnr_throttled 7\nthrottled_usec 1500000\n'});
  assert.deepEqual(cgroupCpu(),{usageSeconds:2.5,throttledSeconds:1.5,nrThrottled:7});
  process.env.DEMO_CGROUP_ROOT=fixture({'cpuacct/cpuacct.usage':'3000000000\n','cpu/cpu.stat':'nr_periods 10\nnr_throttled 2\nthrottled_time 500000000\n'});
  assert.deepEqual(cgroupCpu(),{usageSeconds:3,throttledSeconds:0.5,nrThrottled:2});
  process.env.DEMO_CGROUP_ROOT=fixture({});
  assert.equal(cgroupCpu(),null);
 }finally{saved===undefined?delete process.env.DEMO_CGROUP_ROOT:process.env.DEMO_CGROUP_ROOT=saved;}
});

test('length gate arithmetic',()=>{
 assert.equal(gateAllowance(60),3);
 assert.ok(Math.abs(gateAllowance(140)-4.2)<1e-9);
 assert.deepEqual(lengthGate({predictedSeconds:143,targetSeconds:140}).over,false);   // 3 s over, 4.2 allowed
 assert.equal(lengthGate({predictedSeconds:144.3,targetSeconds:140}).over,true);
 assert.equal(lengthGate({predictedSeconds:63,targetSeconds:60}).over,false);          // exactly the allowance
 assert.equal(lengthGate({predictedSeconds:63.01,targetSeconds:60}).over,true);
 assert.deepEqual(lengthGate({predictedSeconds:500}),{checked:false,over:false});     // no target: gate off
 const table=gateTable({scenes:[{id:'s1',minSeconds:5,narrationSeconds:3.9,plannedSeconds:5,sentences:1},{id:'s3',minSeconds:8,narrationSeconds:23.5,plannedSeconds:23.5,sentences:5}]});
 assert.match(table,/^scene\s+seconds\s+narration\s+over by\s+sentences/);
 assert.match(table,/s3\s+23\.5\s+23\.5\s+15\.5\s+5/);
});

test('produce options',()=>{
 assert.deepEqual(parseArgs(['--threads','2','--stop-after','record','--allow-long']),{threads:'2',stopAfter:'record',allowLong:true,music:null,musicVolume:null,voice:null,speed:null});
 assert.throws(()=>parseArgs(['--threads','0']),/at least 1/);
 assert.throws(()=>parseArgs(['--stop-after','qc']),/voice, record, compose or finish/);
 assert.throws(()=>parseArgs(['--bogus']),/Unknown option/);
});
