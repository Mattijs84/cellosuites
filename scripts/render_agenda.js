// Gebruik: node scripts/render_agenda.js URL [URL...]
// Voor zaalagenda's die pas in de browser worden opgebouwd: opent elke pagina in Chromium (Playwright,
// voorgeïnstalleerd), scrolt, klikt "meer laden" en bladert door genummerde pagina's (2, 3, ...); print per pagina de zichtbare tekst.
const { chromium } = require('playwright');
const MORE = /^(toon meer|meer laden|laad meer|meer concerten|voir plus|afficher plus|charger plus|load more|show more)/i;
async function settle(p) {
  for (let i = 0; i < 10; i++) {
    await p.mouse.wheel(0, 20000); await p.waitForTimeout(700);
    const more = p.locator('button, a').filter({ hasText: MORE }).first();
    if (await more.count() && await more.isVisible()) { await more.click().catch(() => {}); await p.waitForTimeout(1500); }
  }
  return (await p.innerText('body')).replace(/\s+/g, ' ');
}
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ locale: 'nl-NL' });
  for (const url of process.argv.slice(2)) {
    const p = await ctx.newPage();
    try {
      const r = await p.goto(url, { waitUntil: 'networkidle', timeout: 60000 });
      console.log(`=== ${url} [${r && r.status()}] pagina 1\n${await settle(p)}\n`);
      for (let n = 2; n <= 12; n++) {
        const link = p.locator('a, button').filter({ hasText: new RegExp(`^\\s*${n}\\s*$`) }).last();
        if (!(await link.count()) || !(await link.isVisible())) break;
        await link.click(); await p.waitForLoadState('networkidle').catch(() => {}); await p.waitForTimeout(1500);
        console.log(`=== ${url} pagina ${n} (${p.url()})\n${await settle(p)}\n`);
      }
    } catch (e) { console.log(`=== ${url} FOUT ${e.message.split('\n')[0]}\n`); }
    await p.close();
  }
  await b.close();
})();
