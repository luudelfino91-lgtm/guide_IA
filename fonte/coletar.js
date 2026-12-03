/*
 * coletar.js — coleta os guias NOVOS de guias.avoraai.io e baixa um único arquivo .json.
 *
 * COMO USAR (leva ~1 minuto):
 *   1. No Chrome, abra qualquer página de guia, ex.: https://guias.avoraai.io/k44/obrigado
 *      (tem que ser no site guias.avoraai.io, para o navegador deixar buscar as outras páginas).
 *   2. F12 -> aba "Console" -> cole TODO este arquivo -> Enter.
 *      (Se o Chrome pedir, digite "permitir colagem" e tente de novo.)
 *   3. Aguarde a mensagem "PRONTO" no console. O navegador baixa  avora-coleta-AAAA-MM-DD.json.
 *   4. Entregue esse arquivo ao Claude (anexe no chat) ou rode: python3 -I arquivar.py --importar avora-coleta-....json
 *
 * ULTIMO_ARQUIVADO (abaixo) é atualizado sozinho pelo arquivar.py --importar (hoje: p23): a coleta parte do ID seguinte.
 * Para forçar outro ponto: window.__DESDE = 'k50' no Console, antes de colar. Vira para a letra seguinte (l10...) sozinho; para quando acabarem os IDs.
 */
(async () => {
  const ULTIMO_ARQUIVADO = window.__DESDE || 'p23';   // gravado automaticamente pelo arquivar.py
  const FALHAS_SEGUIDAS = 3;        // 404s seguidos para considerar o fim de uma letra
  const LOTE = 8;                   // requisições em paralelo

  if (location.hostname !== 'guias.avoraai.io') { console.error('Abra uma página de guias.avoraai.io antes de colar o script.'); return; }

  const get = async (url) => { const r = await fetch(url); return r.ok ? r.text() : null; };
  const doc = (t) => new DOMParser().parseFromString(t, 'text/html');

  // innerText "de verdade": a página é montada fora da tela, com o CSS do site, para o texto sair igual ao da tela.
  const comLayout = (no, fn) => {
    const box = document.createElement('div');
    box.className = 'container container--guide';
    box.style.cssText = 'position:absolute;left:-99999px;top:0;width:860px';
    const n = document.importNode(no, true);
    n.querySelectorAll('script,style,noscript').forEach((s) => s.remove());
    box.appendChild(n); document.body.appendChild(box);
    try { return fn(n); } finally { box.remove(); }
  };

  async function guia(id) {
    const t = await get(`/${id}/obrigado`);
    if (!t) return null;
    const d = doc(t);
    const art = d.querySelector('article.guide');
    if (!art) return { id, erro: 'sem article.guide' };
    const r = comLayout(art, (n) => ({
      titulo: (n.querySelector('.guide__title') || {}).textContent?.replace(/\s+/g, ' ').trim() || '',
      texto: n.innerText.trim(),
      codigos: [...n.querySelectorAll('.code pre')].map((p) => p.textContent.replace(/\s+$/, '')),   // texto exato de cada prompt (botão Copiar)
      todos: [...n.querySelectorAll('.tools a.tool')].map((a) => [
        ((a.querySelector('.tool__name') || {}).innerText || '').trim() + ' ' + ((a.querySelector('.tool__type') || {}).innerText || '').trim(),
        a.getAttribute('href')]),
    }));
    if (window.__SO_CODIGOS) return { id, titulo: r.titulo, texto: r.texto, codigos: r.codigos };   // reenriquecer guias já arquivados
    let ig = '', utm = '';
    const links = [];
    for (const [rot, href] of r.todos) {
      let u; try { u = new URL(href, location.origin); } catch (e) { links.push([rot, href]); continue; }
      if (u.hostname === 'academy.avoraai.io') { utm = u.searchParams.get('utm_source') || utm; continue; }
      if (/instagram\.com$/.test(u.hostname) && /^\/(p|reel|reels)\//.test(u.pathname) && !ig) ig = u.pathname.slice(1);
      links.push([rot, href]);
    }
    // página pública de apresentação (/<id>): título e texto da "promessa" do guia
    let landing = { titulo: '', texto: '' };
    const lt = await get(`/${id}`);
    if (lt) {
      const ld = doc(lt), main = ld.querySelector('main') || ld.body;
      landing = {
        titulo: (ld.title || '').replace(/^Guia gratuito:\s*/, '').trim(),
        texto: (main.querySelectorAll('script,style,noscript').forEach((x) => x.remove()), main.textContent.replace(/\s+/g, ' ').trim()),
      };
    }
    return { id, titulo: r.titulo, texto: r.texto, codigos: r.codigos, ig, utm, links, landing };
  }

  const proximo = (id) => { const l = id[0], n = +id.slice(1); return n >= 99 ? String.fromCharCode(l.charCodeAt(0) + 1) + '10' : l + (n + 1); };

  const achados = [], fim = [];
  if (window.__TESTE_IDS) { for (const i of window.__TESTE_IDS) achados.push(await guia(i)); window.__COLETA = achados; console.log('teste ok'); return; }  // uso interno de verificação
  let id = proximo(ULTIMO_ARQUIVADO), seguidos404 = 0;
  console.log('Começando em', id);
  while (true) {
    const ids = []; let c = id;
    for (let i = 0; i < LOTE; i++) { ids.push(c); c = proximo(c); }
    const res = await Promise.all(ids.map(guia));
    let parar = false;
    for (let i = 0; i < ids.length; i++) {
      if (res[i] === null) {
        seguidos404++; fim.push(ids[i]);
        // 404 logo no primeiro ID de uma letra nova = acabou a série; senão, pula para a letra seguinte depois de N falhas
        if (+ids[i].slice(1) === 10 || seguidos404 >= FALHAS_SEGUIDAS) { parar = true; break; }
      } else { seguidos404 = 0; achados.push(res[i]); }
    }
    console.log('coletados:', achados.length, '· último testado:', ids[Math.min(ids.length - 1, res.findIndex((x) => x === null) < 0 ? ids.length - 1 : res.findIndex((x) => x === null))]);
    if (parar) break;
    id = c;
  }
  const erros = achados.filter((g) => g.erro);
  const ok = achados.filter((g) => !g.erro);
  const saida = { geradoEm: new Date().toISOString(), a_partir_de: proximo(ULTIMO_ARQUIVADO), primeiro_404: fim[0] || null, guias: ok, erros };
  if (window.__CI) { window.__RESULT = saida; return; }   // execução automática (GitHub Actions): devolve o objeto em vez de baixar
  const blob = new Blob([JSON.stringify(saida)], { type: 'application/json' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = `avora-coleta-${new Date().toISOString().slice(0, 10)}.json`;
  document.body.appendChild(a); a.click(); a.remove();
  console.log(`PRONTO: ${ok.length} guias (${ok[0]?.id} … ${ok[ok.length - 1]?.id}), ${erros.length} com erro. Primeiro ID inexistente: ${fim[0]}`);
})();
