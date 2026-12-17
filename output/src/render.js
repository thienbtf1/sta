// usage: node render.js preview t1,t2,...  -> writes preview_<t>.jpg
//        node render.js full out_video_noaudio.mp4
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), { spawn } = require('child_process');
(async () => {
  const [mode, arg] = process.argv.slice(2);
  const dir = __dirname;
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
  page.on('pageerror', e => { console.error('PAGEERROR', e.message); });
  page.on('console', m => { if (m.type() === 'error') console.error('CONSOLE', m.text()); });
  await page.setContent('<html><body style="margin:0;background:#000"><canvas id="c"></canvas></body></html>');
  await page.addScriptTag({ content: fs.readFileSync(path.join(dir, 'scene.js'), 'utf8') });
  await page.evaluate(() => document.fonts.ready);
  const grab = async f => {
    const b64 = await page.evaluate(f => { render(f); return document.getElementById('c').toDataURL('image/jpeg', 0.93).split(',')[1]; }, f);
    return Buffer.from(b64, 'base64');
  };
  if (mode === 'preview') {
    for (const ts of arg.split(',')) fs.writeFileSync(path.join(dir, `preview_${ts}.jpg`), await grab(Math.round(parseFloat(ts) * 30)));
  } else {
    const total = await page.evaluate(() => window.TOTAL);
    const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '19', '-preset', 'medium', arg], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let f = 0; f < total; f++) {
      const buf = await grab(f);
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (f % 150 === 0) console.log('frame', f, '/', total);
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
  }
  await browser.close();
})();
