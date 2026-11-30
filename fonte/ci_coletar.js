// Roda o coletar.js num Chrome sem tela (GitHub Actions) e grava o JSON da coleta.
// Uso: node fonte/ci_coletar.js <ultimo_id> <saida.json>
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const [ultimo, saida] = process.argv.slice(2);
  const script = fs.readFileSync(path.join(__dirname, 'coletar.js'), 'utf8');
  const browser = await chromium.launch();
  const page = await (await browser.newContext({ locale: 'pt-BR' })).newPage();
  const r = await page.goto(`https://guias.avoraai.io/${ultimo}/obrigado`, { waitUntil: 'domcontentloaded' });
  console.log('Página inicial:', r.status(), page.url());
  if (r.status() !== 200 || !(await page.$('article.guide'))) {
    console.error('ERRO: o site não entregou o guia ao navegador automático (bloqueio ou mudança de layout).');
    await browser.close(); process.exit(2);
  }
  await page.evaluate(`window.__CI = true; window.__DESDE = ${JSON.stringify(ultimo)};`);
  await page.evaluate(script);
  const res = await page.evaluate('window.__RESULT');
  await browser.close();
  if (!res) { console.error('ERRO: coleta não devolveu resultado'); process.exit(3); }
  fs.writeFileSync(saida, JSON.stringify(res));
  console.log(`Coleta: ${res.guias.length} guias novos, ${res.erros.length} com erro, primeiro 404: ${res.primeiro_404}`);
})();
