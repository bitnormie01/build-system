// build-system demo-studio recorder: showCard must render styled on a page with a strict CSP.
// Needs a scaffolded recording project (init.mjs + npm install) for playwright and qrcode:
//   DEMO_PROJECT=<project-repo>/demo node --test <kit>/demo-studio/recorder/tests/cards.test.mjs
// (PowerShell: $env:DEMO_PROJECT='<project-repo>\demo'; node --test ...). Skips if DEMO_PROJECT is unset.
import test from 'node:test';
import assert from 'node:assert/strict';
import http from 'node:http';
import path from 'node:path';
import {createRequire} from 'node:module';
import {pathToFileURL} from 'node:url';

const project=process.env.DEMO_PROJECT?path.resolve(process.env.DEMO_PROJECT):null;

test('outro card renders styled, QR inside 1920x1080, on a page that sends a strict CSP',{skip:project?false:'DEMO_PROJECT is not set'},async()=>{
 const {showCard}=await import(pathToFileURL(path.join(project,'cards.mjs')).href);
 const {resolveChromium}=await import(pathToFileURL(path.join(project,'browser.mjs')).href);
 const {chromium}=createRequire(path.join(project,'package.json'))('playwright');
 const server=http.createServer((req,res)=>{
  res.writeHead(200,{'Content-Type':'text/html; charset=utf-8','Content-Security-Policy':"default-src 'self'"});
  res.end('<!doctype html><title>CSP fixture</title><h1>App</h1>');
 });
 await new Promise(r=>server.listen(0,'127.0.0.1',r));
 const {executablePath}=await resolveChromium({project});
 const browser=await chromium.launch({headless:true,executablePath});
 try{
  const page=await (await browser.newContext({viewport:{width:1920,height:1080}})).newPage();
  const response=await page.goto(`http://127.0.0.1:${server.address().port}/`);
  assert.equal(response.headers()['content-security-policy'],"default-src 'self'");
  await showCard(page,'outro',{repo:'https://github.com/example/demo',track:'Track: Payments'});
  const background=await page.evaluate(()=>getComputedStyle(document.body).backgroundColor);
  assert.equal(background,'rgb(11, 13, 18)','card background must be #0B0D12 (styles applied)');
  const box=await page.locator('.qr svg').boundingBox();
  assert.ok(box&&box.width>100&&box.height>100,`QR svg must be drawn at size, got ${JSON.stringify(box)}`);
  assert.ok(box.x>=0&&box.y>=0&&box.x+box.width<=1920&&box.y+box.height<=1080,`QR svg must lie inside 1920x1080, got ${JSON.stringify(box)}`);
 }finally{
  await browser.close();server.close();
 }
});
