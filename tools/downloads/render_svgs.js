// Render the lesson's SVG diagrams to PNG with Chrome, so Bangla text is shaped correctly.
// Usage: CHROME_PATH=/path/to/chrome node render_svgs.js <repo root> <out dir>
// Needs puppeteer-core. build.py reads the PNGs from FIG_CACHE (default /tmp/figcache).
const pp = require('puppeteer-core'); const fs = require('fs'); const path = require('path');
(async () => {
  const [root, out] = process.argv.slice(2);
  const b = await pp.launch({ executablePath: process.env.CHROME_PATH, args: ['--no-sandbox', '--font-render-hinting=none'], headless: true });
  const p = await b.newPage();
  const dirs = fs.readdirSync(path.join(root, 'assets/img')).filter(d => /^day\d\d$/.test(d));
  let n = 0;
  for (const d of dirs) for (const f of fs.readdirSync(path.join(root, 'assets/img', d)).filter(f => f.endsWith('.svg'))) {
    const src = fs.readFileSync(path.join(root, 'assets/img', d, f), 'utf8');
    const vb = /viewBox="[\d.\s-]*?([\d.]+)\s+([\d.]+)"/.exec(src);
    const w = Math.round(vb ? +vb[1] : 1200), h = Math.round(vb ? +vb[2] : 800);
    await p.setViewport({ width: w, height: h, deviceScaleFactor: 2 });
    await p.setContent(`<html><head><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@400;600;700&display=swap"><style>html,body{margin:0;background:#fff}img{display:block;width:${w}px;height:${h}px}</style></head><body>${src.replace(/<\?xml[^>]*>/, '').replace('<svg', `<svg width="${w}" height="${h}"`)}</body></html>`, { waitUntil: 'networkidle0' }).catch(() => {});
    await p.evaluate(() => document.fonts.ready);
    fs.mkdirSync(path.join(out, d), { recursive: true });
    await p.screenshot({ path: path.join(out, d, f.replace(/\.svg$/, '.png')), clip: { x: 0, y: 0, width: w, height: h } });
    n++;
  }
  console.log('rendered', n);
  await b.close();
})();
