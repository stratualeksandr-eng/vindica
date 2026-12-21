// The background on the real services: the page with the place allowed at each spot, «Сегодня» photographed, and
// what was found (country, the town's arms or the country's). BigDataCloud is never asked from here: it is for the
// phone itself.   node scripts/gb-check.js <url> <folder> "Брашов=45.65,25.61" …
const { chromium } = require('playwright-core');
const fs = require('fs');
const [url, out, ...places] = process.argv.slice(2);
(async () => {
  const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome' });
  const res = [];
  for (const p of places) {
    const [name, ll] = p.split('=');
    const [lat, lon] = ll.split(',').map(Number);
    const ctx = await browser.newContext({ viewport: { width: 412, height: 915 }, deviceScaleFactor: 2, geolocation: { latitude: lat, longitude: lon },
      permissions: ['geolocation'], colorScheme: 'dark', locale: 'ru-RU' });
    const page = await ctx.newPage();
    const errors = [], net = [];
    page.on('pageerror', e => errors.push(String(e)));
    page.on('response', r => { const u = r.url(); if (/nominatim|wikidata|commons\.wikimedia|upload\.wikimedia/.test(u)) net.push(r.status() + ' ' + u.slice(0, 170)); });
    await page.route('https://api.bigdatacloud.net/**', r => r.abort());
    await page.addInitScript(() => { try { localStorage.setItem('vindica.ob', 'skip'); } catch (e) {} });
    await page.goto(url);
    let st = null;
    for (let i = 0; i < 50 && !st; i++) {
      await page.waitForTimeout(1000);
      st = await page.evaluate(() => { const g = document.getElementById('sky-gb'); return g && g.classList.contains('on') ? Object.assign({}, g.dataset) : null; });
    }
    await page.waitForTimeout(2000);
    const file = name.replace(/[^\p{L}\p{N}]+/gu, '_') + '.png';
    await page.screenshot({ path: out + '/' + file });
    const memo = await page.evaluate(() => localStorage.getItem('vindica.gb'));
    res.push({ name, lat, lon, shown: st, file, errors, net, memo: JSON.parse(memo || 'null') });
    console.log(`::notice title=Страница: ${name}::${st ? st.cc + (st.town === '1' ? ' герб города «' : ' герб страны «') + st.arms + '» на «' + st.flag + '»' : 'фон не появился'}`);
    await ctx.close();
    await new Promise(r => setTimeout(r, 1500));
  }
  fs.writeFileSync(out + '/page.json', JSON.stringify(res, null, 1));
  await browser.close();
})();
