/* ───────────────────────── painéis (KPIs, gráficos e listas) ───────────────────────── */
const maiuscula = s => s.charAt(0).toUpperCase() + s.slice(1);
const badgeSit = s => `<span class="sit sit-${s}">${SITUACOES[s].n}</span>`;
const pontos = n => `<span class="pts" aria-hidden="true">${[1, 2, 3].map(i => `<i${i <= n ? ' class="on"' : ''}></i>`).join('')}</span>`;
const estrelas = n => `<span class="estrelas" role="img" title="${n} de 5" aria-label="nota ${n} de 5">${[1, 2, 3, 4, 5].map(i => `<i${i <= n ? ' class="on"' : ''} aria-hidden="true">★</i>`).join('')}</span>`;
const varHtml = (v, bomSeCair = true) => (v == null || !isFinite(v) ? '<span class="mudo">—</span>' : `<span class="var ${Math.abs(v) < 0.0005 ? '' : (v < 0) === bomSeCair ? 'bom' : 'ruim'}">${Math.abs(v) < 0.0005 ? '0%' : fPct(v, true)}</span>`);

function cartao(def) {
  const el = document.createElement('section');
  el.className = 'card ' + (def.w || 'p-6'); el.id = 'p-' + def.id;
  el.innerHTML = `<header class="card-h"><div class="card-tt"><h3>${esc(def.tit)}</h3><p class="card-s"></p></div><div class="card-t"></div></header><div class="card-b"></div><div class="card-f legs"></div>`;
  return { el, sub: $('.card-s', el), tools: $('.card-t', el), corpo: $('.card-b', el), pe: $('.card-f', el) };
}
function segmento(host, opcoes, chave) {       // seletor de modo de um painel (guardado em S.ui)
  const el = document.createElement('div'); el.className = 'seg mini'; el.setAttribute('role', 'group');
  el.innerHTML = opcoes.map(([v, n]) => `<button type="button" data-v="${v}">${esc(n)}</button>`).join('');
  const marca = () => $$('button', el).forEach(b => b.setAttribute('aria-pressed', String(String(S.ui[chave]) === b.dataset.v)));
  el.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; S.ui[chave] = /^\d+$/.test(b.dataset.v) ? +b.dataset.v : b.dataset.v; marca(); salvar(); render(); });
  marca(); host.appendChild(el);
}
const legendaFixa = (el, itens) => setHtml(el, itens.map(([n, cor]) => `<span class="leg"><i style="background:${cor}"></i>${esc(n)}</span>`).join(''));

/* ───────── KPIs ───────── */
function Kpis(host, defs) {
  host.innerHTML = defs.map(d => `<article class="kpi" data-k="${d.k}"><header><span class="kpi-i" style="--k:${d.cor || 'var(--accent)'}">${icone(d.ic, 17)}</span><span class="kpi-n">${esc(d.n)}</span></header><div class="kpi-v"><b class="num"></b><span class="kpi-sp"></span></div><div class="kpi-t"></div><p class="kpi-s"></p></article>`).join('');
  return vals => {
    for (const d of defs) {
      const el = $(`[data-k="${d.k}"]`, host), v = vals[d.k]; if (!v) continue;
      const b = $('.kpi-v b', el);
      if (v.txt != null) { if (b._a) b._a.parar(); b._v = null; b.textContent = v.txt; } else contarAte(b, v.v, v.fmt || fInt);
      setHtml($('.kpi-sp', el), v.spark ? spark(v.spark, { cor: d.cor || 'var(--accent)', zero: v.zero, w: 84, h: 30, degrau: v.degrau }) : '');
      setHtml($('.kpi-t', el), (v.tend ? `<span class="tend ${v.tend.cls}">${icone(v.tend.dir, 12)}${esc(v.tend.txt)}</span>` : '') + `<span class="cmp">${esc(v.cmp || '')}</span>`);
      const ks = $('.kpi-s', el); ks.textContent = v.sub || ''; ks.title = v.sub || '';
      b.title = v.dica || '';
    }
  };
}
/* legenda das tendências de preço: o histórico pode ter começado dentro da janela de comparação (ou hoje mesmo) */
const cmpPrecos = (c, normal, curto) => (c.refDe >= c.I.ate ? 'histórico começa hoje' : c.pxIni > c.I.cur.de ? curto || `desde ${fDiaMes(c.pxIni)}` : normal);
const K = {
  acervo(c) {
    const I = c.I, tot = c.ac.filter(b => adqDe(b) == null || adqDe(b) <= I.ate), novos = c.ac.filter(b => dentro(adqDe(b), I.cur)).length;
    const fis = tot.filter(temFisico).length, dig = tot.filter(temDigital).length, amb = tot.filter(b => posseDe(b) === 'ambos').length, aud = tot.filter(b => b.fmt === 'audio').length;
    const datado = c.ac.some(b => adqDe(b) != null);   // sem nenhuma data de aquisição não há como falar em crescimento
    return { v: tot.length, tend: datado ? tend(tot.length, tot.length - novos, 'alta') : null, cmp: datado ? `+${fInt(novos)} ${I.cmpC}` : tot.length ? 'sem datas de aquisição' : '', sub: [plural(fis, 'físico', 'físicos'), plural(dig, 'digital', 'digitais'), aud ? `${fInt(aud)} em áudio` : '', amb ? `${fInt(amb)} nos dois` : ''].filter(Boolean).join(' · '), spark: acumulado(baldes(I.de, I.ate, 20), c.ac, b => adqDe(b)) };
  },
  investido(c) {
    const I = c.I, val = soma(c.acP, b => pagoDe(b) || 0), pagos = c.acP.filter(b => pagoDe(b) > 0).length;
    const cur = soma(c.ac, b => (dentro(adqDe(b), I.cur) ? pagoDe(b) || 0 : 0)), ant = soma(c.ac, b => (dentro(adqDe(b), I.ant) ? pagoDe(b) || 0 : 0));
    const t = tend(cur, ant, 'neutro');   // sem valor nos dois períodos não há comparação (nem legenda de comparação)
    return { v: val, fmt: fBRL0, tend: t, cmp: t ? I.cmp : '', sub: pagos ? `${plural(pagos, 'compra', 'compras')} · média de ${fBRL(val / pagos)}` : 'nenhuma compra com valor registrado', spark: porBalde(baldes(I.de, I.ate, 20), c.ac, b => adqDe(b), b => pagoDe(b) || 0), zero: true };
  },
  medio(c) {
    const pagos = c.acP.filter(b => pagoDe(b) > 0), val = soma(pagos, b => pagoDe(b));
    if (!pagos.length) return { txt: '—', sub: 'nenhuma compra com valor registrado' };
    const maior = pagos.reduce((m, b) => (pagoDe(b) > pagoDe(m) ? b : m));
    return { v: val / pagos.length, fmt: fBRL, cmp: `em ${plural(pagos.length, 'compra', 'compras')} com valor`, sub: `a mais cara: ${fBRL(pagoDe(maior))} · ${maior.t}`, dica: maior.t };
  },
  leituras(c) {
    const I = c.I, n = c.lidosP.length;
    const cur = c.lidos.filter(b => dentro(b.lidoEm, I.cur)).length, ant = c.lidos.filter(b => dentro(b.lidoEm, I.ant)).length;
    const pg = soma(c.lidosP, b => b.pg || 0), notas = c.lidosP.filter(b => b.nota > 0);
    const fora = c.lidosP.filter(b => b.col !== 'acervo').length, nota = notas.length ? fDec(soma(notas, b => b.nota) / notas.length) : '';
    const sub = (fora ? [`${fInt(n - fora)} do acervo + ${fInt(fora)} de fora`, nota ? `nota ${nota}` : ''] : [pg ? `~${fInt(Math.round(pg / 100) * 100)} páginas` : '', nota ? `nota média ${nota}` : '']).filter(Boolean).join(' · ');
    const t = tend(cur, ant, 'alta');
    return { v: n, tend: t, cmp: t ? I.cmp : '', sub: sub || (n ? 'sem páginas ou notas registradas' : 'nenhuma leitura concluída no recorte'), spark: porBalde(baldes(I.de, I.ate, 20), c.lidos, b => b.lidoEm), zero: true };
  },
  cesta(c) {
    const I = c.I, comPx = c.des.filter(b => b.px);
    if (!comPx.length) return { txt: '—', sub: c.des.length ? `${plural(c.des.length, 'item', 'itens')} sem cotação registrada` : 'nenhum item na lista com estes filtros' };
    const hoje = c.cestaEm(I.ate), ref = c.cestaEm(c.refDe);
    // desconto sobre a capa: só entre os itens que têm as duas pontas (preço de hoje e preço de capa)
    const comCapa = comPx.filter(b => b.capa > 0 && c.px(b).hoje), capa = soma(comCapa, b => b.capa), eco = capa > 0 ? 1 - soma(comCapa, b => c.px(b).hoje.p) / capa : 0;
    const n = Math.min(24, I.ate - c.pxDe + 1), sp = [];
    for (let i = 0; i < n; i++) sp.push(c.cestaEm(Math.round(c.pxDe + (I.ate - c.pxDe) * (n < 2 ? 0 : i / (n - 1)))));
    return { v: hoje, fmt: fBRL0, tend: c.refDe < I.ate ? tend(hoje, ref, 'baixa') : null, cmp: cmpPrecos(c, I.cmpC), sub: `${plural(c.des.length, 'item', 'itens')}${eco > 0.005 ? ` · ${fPct(eco)} abaixo da capa` : ''}`, spark: sp };
  },
  oport(c, lista) {
    const I = c.I, arr = lista || c.des, sits = arr.map(b => c.px(b).sit), agora = sits.filter(s => s === 'agora').length, quase = sits.filter(s => s === 'quase').length;
    const antes = arr.filter(b => situacaoDe(b, c.refDe) === 'agora').length;
    const custo = soma(arr, b => { const x = c.px(b); return x.sit === 'agora' ? x.hoje.p : 0; });
    return { v: agora, tend: c.refDe < I.ate ? tendAbs(agora - antes, 'alta') : null, cmp: arr.some(b => b.px) ? cmpPrecos(c, I.tudo ? 'vs. 12 meses atrás' : 'vs. início do período', 'vs. 1ª cotação') : '', sub: `${agora ? fBRL0(custo) + ' no total · ' : ''}${fInt(quase)} quase lá` };
  },
  recs(c) {
    if (S.acervo !== 'tudo' && S.visao !== 'recs') return { txt: '—', sub: 'recomendações não têm formato definido' };
    const I = c.I, fila = c.rec.filter(b => b.leit !== 'lido' && (b.add == null || b.add <= I.ate)), novos = fila.filter(b => dentro(b.add, I.cur)).length;
    const datado = c.rec.some(b => b.add != null);
    return { v: fila.length, tend: datado ? tendAbs(novos, 'neutro') : null, cmp: datado ? `${novos === 1 ? 'incluída' : 'incluídas'} ${I.cmpC}` : '', sub: `${plural(fila.filter(b => b._top).length, 'prioridade marcada', 'prioridades marcadas')} com #top`, spark: acumulado(baldes(I.de, I.ate, 20), fila, b => b.add) };
  },
  lendo(c) {
    const lendo = c.ac.filter(b => b.leit === 'lendo'), media = lendo.length ? soma(lendo, b => b.prog || 0) / lendo.length : 0, perto = lendo.slice().sort((a, z) => (z.prog || 0) - (a.prog || 0))[0];
    return { v: lendo.length, cmp: lendo.length ? `em média ${Math.round(media)}% lido` : '', sub: perto ? `mais adiantado: ${perto.t}` : 'abra um livro e use “Começar a ler”', dica: perto ? perto.t : '' };
  },
  fila(c) {
    // número de leitura: conta também os lidos que estão fora das listas por "ocultar o que já li" (c.L)
    const I = c.I, ac = c.L.ac, fila = ac.filter(b => b.leit !== 'lido' && b.leit !== 'aband'), lendo = ac.filter(b => b.leit === 'lendo').length, lidos = ac.filter(b => b.leit === 'lido').length;
    const entrou = ac.filter(b => dentro(adqDe(b), I.cur)).length, saiu = ac.filter(b => b.leit === 'lido' && dentro(b.lidoEm, I.cur)).length;
    const datado = ac.some(b => adqDe(b) != null || b.lidoEm != null);
    return { v: fila.length, tend: datado ? tendAbs(entrou - saiu, 'baixa') : null, cmp: datado ? I.cmpC : '', sub: `${fInt(lendo)} em leitura · ${ac.length ? fPct(lidos / ac.length) : '0%'} do acervo já lido` };
  },
};

/* ───────── painéis compartilhados ───────── */
const rotEixoX = (d, span) => (span > 150 ? fMesAno(d) : fDiaMes(d));
function pEvolucao(val) {      // val: em reais (Finanças); sem val: em livros (Visão geral)
  return { id: val ? 'evo-valor' : 'evolucao', w: 'p-8', tit: val ? 'Evolução do investimento' : 'Evolução do acervo', montar(k) {
    const g = GraficoLinha(k.corpo, { legenda: k.pe, rotulo: val ? 'Valor investido acumulado, por formato' : 'Evolução do acervo por formato' });
    return c => {
      const B = baldes(c.I.de, c.I.ate, 64), x = B.lista.map(b => b.f), semData = c.ac.filter(b => adqDe(b) == null && (!val || pagoDe(b) > 0)).length;
      const series = Object.keys(FORMATOS).map(f => ({ k: f, n: FORMATOS[f].n, cor: FORMATOS[f].cor, area: true, v: acumulado(B, c.ac.filter(b => b.fmt === f), b => adqDe(b), val ? b => pagoDe(b) || 0 : null) })).filter(s => s.v[s.v.length - 1] > 0);
      k.sub.textContent = `${val ? 'Valor investido acumulado' : 'Livros acumulados'} por formato · ${c.I.rot}${semData ? ` · ${plural(semData, val ? 'compra sem data não entra' : 'livro sem data não entra', val ? 'compras sem data não entram' : 'livros sem data não entram')}` : ''}`;
      g.atualizar({ x, series, empilhar: true, inteiro: !val, fmtY: val ? fBRL : fInt, fmtEixo: val ? fBRLc : fInt, rot: i => (B.g === 'dia' || B.g === 'semana' ? fDiaMes(x[i]) : B.g === 'ano' ? String(partes(x[i]).y) : fMesAno(x[i])), tit: i => 'Até ' + fData(x[i]), vazio: val ? 'Nenhuma compra com data e valor neste recorte. Edite um livro para informar quando ele chegou e quanto custou.' : 'Nenhum livro com data de aquisição neste recorte. A data é opcional: edite um livro para informar quando ele chegou.' });
    };
  } };
}
// para o subtítulo de um quadro de leitura: avisa quando ele está contando lidos que as listas não mostram
const comLidosOcultos = base => (FORA.lido && base.some(b => b.leit === 'lido') ? ' · conta os lidos ocultos' : '');
function pComposicao() {
  return { id: 'composicao', w: 'p-4 m-6', tit: 'Composição do acervo', montar(k) {
    segmento(k.tools, [['fmt', 'Formato'], ['tipo', 'Tipo'], ['leit', 'Leitura']], 'compor');
    const g = GraficoRosca(k.corpo, { rotulo: 'Composição do acervo', aoClicar(key) {
      if (S.ui.compor === 'fmt') { const alvo = key === 'fisico' || key === 'ambos' ? key : 'virtual'; S.acervo = S.acervo === alvo ? 'tudo' : alvo; }
      else if (S.ui.compor === 'tipo') { const alvo = tipoFiltro(key); S.tipo = S.tipo === alvo ? '' : alvo; }
      else return;
      filtrosMudaram();
    } });
    return c => {
      // por situação de leitura é número de leitura: conta os lidos que estão fora das listas (c.L), e diz que conta
      const m = S.ui.compor, mapa = m === 'fmt' ? POSSES : m === 'tipo' ? TIPOS : LEITURAS, base = m === 'leit' ? c.L.acP : c.acP, cont = contarPor(base, m === 'fmt' ? posseDe : m === 'tipo' ? b => b._tipo : b => b.leit);
      k.sub.textContent = `${c.I.tudo ? 'Todo o acervo' : 'Adquiridos ' + c.I.rot} · por ${m === 'fmt' ? 'formato' : m === 'tipo' ? 'tipo' : 'situação de leitura'}${m === 'leit' ? comLidosOcultos(base) : ''}`;
      g.atualizar({ unidade: 'livros', fatias: Object.keys(mapa).map(key => ({ k: key, n: mapa[key].n, cor: mapa[key].cor, v: cont.get(key) || 0, filtravel: m !== 'leit' })), vazio: 'Nenhum livro do acervo neste recorte.' });
    };
  } };
}
function pAquisicoes(val, w) {  // val: em reais (Finanças); sem val: em livros (Visão geral)
  return { id: val ? 'gastos' : 'aquisicoes', w: w || 'p-6 m-6', tit: val ? 'Gastos por período' : 'Aquisições por período', montar(k) {
    const g = GraficoBarras(k.corpo, { legenda: k.pe, rotulo: val ? 'Valor pago por período e formato' : 'Aquisições por período e formato' });
    return c => {
      const B = baldes(c.I.de, c.I.ate, 24), L = B.lista;
      k.sub.textContent = `${val ? 'Valor pago' : 'Livros adquiridos'} por ${L.length > 1 ? NOME_GRAN[B.g] + ' e ' : ''}formato · ${c.I.rot}`;
      g.atualizar({ rot: L.map(b => b.rot), tit: L.map(b => b.tit), parcial: L.length && L[L.length - 1].parcial ? L.length - 1 : -1, inteiro: !val, fmtY: val ? fBRL : fInt, fmtEixo: val ? fBRLc : fInt,
        series: Object.keys(FORMATOS).map(f => ({ k: f, n: FORMATOS[f].n, cor: FORMATOS[f].cor, v: porBalde(B, c.ac.filter(b => b.fmt === f), b => adqDe(b), val ? b => pagoDe(b) || 0 : null) })), vazio: val ? 'Nenhuma compra com data e valor neste recorte.' : 'Nenhuma aquisição com data neste recorte.' });
    };
  } };
}
function pCesta(w, id) {
  return { id: id || 'cesta', w: w || 'p-6', tit: 'Custo da cesta de aquisições', montar(k) {
    const g = GraficoLinha(k.corpo, { legenda: k.pe, rotulo: 'Custo da cesta de próximas aquisições ao longo do tempo' });
    return c => {
      const des = c.des.filter(b => b.px), ini = c.pxDe, fim = c.I.ate;
      const n = des.length && fim >= c.pxIni ? Math.min(90, fim - ini + 1) : 0, x = [];
      for (let i = 0; i < n; i++) x.push(Math.round(ini + (fim - ini) * (n < 2 ? 0 : i / (n - 1))));
      const ev = n ? eventosPromo(ini, fim) : [], alvo = soma(des, b => b.alvo || 0);
      k.sub.textContent = des.length ? `Soma do melhor preço de ${plural(des.length, 'item', 'itens')} da lista atual · ${c.I.tudo ? 'desde a primeira cotação' : c.I.rot}` : 'Soma do melhor preço de cada item da lista de compra';
      g.atualizar({ x, zero: false, fmtY: fBRL, fmtEixo: fBRLc, rot: i => rotEixoX(x[i], fim - ini), tit: i => fDiaMesAno(x[i]),
        series: [{ k: 'cesta', n: 'Melhor preço somado', cor: 'var(--accent)', area: true, larg: 2.2, v: x.map(d => c.cestaEm(d)) }],
        refs: alvo ? [{ v: alvo, n: 'alvos ' + fBRL0(alvo), leg: 'Soma dos preços-alvo', cor: 'var(--good)' }] : [],
        rodape: i => { const e = ev.find(e => x[i] >= e.de && x[i] <= e.ate); return e ? `<span>${esc(e.n)}</span>` : ''; },
        vazio: c.des.length ? 'Os itens da lista ainda não têm cotações neste período.' : 'A lista de próximas aquisições está vazia neste recorte.' });
    };
  } };
}
function pEixos(modo, w) {
  const tit = { geral: 'Catálogo por eixo temático', acervo: 'Acervo por eixo e leitura', recs: 'Recomendações por eixo' }[modo];
  return { id: 'eixos-' + modo, w, tit, montar(k) {
    const g = BarrasH(k.corpo, { aoClicar(e) { alternar(S.eixos, +e); filtrosMudaram(); } });
    return c => {
      const E = c.E, cont = arr => contarPor(arr, b => b.eixo);
      const grupos = modo === 'geral' ? [['Acervo', COLECOES.acervo.cor, cont(E.acP)], ['Próximas aquisições', COLECOES.desejo.cor, cont(E.des)], ['Recomendações', COLECOES.rec.cor, cont(E.recP)]]
        : modo === 'acervo' ? ['lido', 'lendo', 'fila', 'aband', ''].map(s => [LEITURAS[s].n, LEITURAS[s].cor, cont(E.acP.filter(b => b.leit === s))])
        : [['Prioridade (#top)', 'var(--accent)', cont(E.recP.filter(b => b._top && b.leit !== 'lido'))], ['Demais', 'var(--c4)', cont(E.recP.filter(b => !b._top && b.leit !== 'lido'))]];
      const usados = grupos.filter(gr => gr[2].size);
      const linhas = [];
      for (let e = 1; e <= 16; e++) linhas.push({ k: e, n: EIXOS[e].n, dica: EIXOS[e].l, ativo: S.eixos.has(e), segs: usados.map(gr => ({ n: gr[0], cor: gr[1], v: gr[2].get(e) || 0 })) });
      linhas.sort((a, z) => soma(z.segs, s => s.v) - soma(a.segs, s => s.v) || a.k - z.k);
      k.sub.textContent = (modo === 'geral' ? 'Livros por eixo e lista' : modo === 'acervo' ? 'Livros do acervo por situação de leitura' : 'Títulos sugeridos em cada eixo') + ' · clique para filtrar';
      legendaFixa(k.pe, usados.map(gr => [gr[0], gr[1]]));
      g.atualizar({ linhas, vazio: 'Nenhum livro neste recorte.' });
    };
  } };
}
/* capa de um livro: a imagem, quando há; por baixo dela, um "livro" desenhado com a inicial do título (é o que se vê
   enquanto a imagem carrega, quando ela falha e nos livros sem capa). A inicial vai num atributo: não entra no texto. */
const capaHtml = (b, cls) => { const u = urlCapa(b), l = (b.t.match(/[\p{L}\p{N}]/u) || ['?'])[0].toUpperCase(); return `<span class="capa${cls ? ' ' + cls : ''}" data-l="${esc(l)}" aria-hidden="true">${u ? `<img src="${esc(u)}" alt="" loading="lazy" decoding="async">` : ''}</span>`; };
const linhaLivro = (b, meio, fim) => `<button type="button" class="li" data-id="${b.id}">${capaHtml(b)}<span class="li-m"><b>${esc(b.t)}</b><span>${esc(b.a || 'Autor não informado')}</span></span>${meio || ''}${fim || ''}</button>`;
function pRanking(w) {
  return { id: 'ranking', w: w || 'p-5', tit: 'Melhores oportunidades', montar(k) {
    k.tools.innerHTML = `<button type="button" class="btn sm fantasma" data-ir="desejos">Ver lista${icone('dir', 14)}</button>`;
    k.corpo.classList.add('lista');
    return c => {
      const it = c.des.map(b => ({ b, x: c.px(b) })).filter(o => o.x.hoje && o.b.alvo).sort((a, z) => a.x.hoje.p / a.b.alvo - z.x.hoje.p / z.b.alvo).slice(0, 7);
      k.sub.textContent = 'Itens da lista de compra mais perto (ou abaixo) do preço-alvo';
      setHtml(k.corpo, it.length ? it.map(({ b, x }) => `<button type="button" class="li" data-id="${b.id}">${capaHtml(b)}<span class="li-m"><b>${esc(b.t)}</b><span>${esc(x.hoje.f)} · alvo ${fBRL0(b.alvo)}</span></span>` +
        `<span class="li-sp">${x.res ? spark(amostra(x.res.serie, x.res.de, x.res.ate, 20), { w: 60, h: 24, cor: SITUACOES[x.sit].cor, area: false }) : ''}</span>` +
        `<span class="li-pb"><b class="num">${fBRL(x.hoje.p)}</b>${badgeSit(x.sit)}</span></button>`).join('')
        : vazioHtml(c.des.length ? 'Defina um preço-alvo e registre cotações para ver as oportunidades.' : 'Nenhum item na lista de próximas aquisições neste recorte.'));
    };
  } };
}

/* ───────── biblioteca ───────── */
function pAdqLidos() {
  return { id: 'adq-lidos', w: 'p-8', tit: 'Adquiridos × lidos', montar(k) {
    const g = GraficoLinha(k.corpo, { legenda: k.pe, rotulo: 'Livros adquiridos e livros lidos, acumulados' });
    return c => {
      const B = baldes(c.I.de, c.I.ate, 64), x = B.lista.map(b => b.f);
      const ac = c.L.ac, adq = acumulado(B, ac, b => adqDe(b)), lid = acumulado(B, ac.filter(b => b.leit === 'lido'), b => b.lidoEm);     // número de leitura: ver c.L
      const tem = adq.length && adq[adq.length - 1] > 0;
      k.sub.textContent = `Acumulado no acervo · a distância entre as linhas é a fila de leitura · ${c.I.rot}${comLidosOcultos(ac)}`;
      g.atualizar({ x: tem ? x : [], inteiro: true, zero: c.I.tudo, rot: i => (B.g === 'dia' || B.g === 'semana' ? fDiaMes(x[i]) : B.g === 'ano' ? String(partes(x[i]).y) : fMesAno(x[i])), tit: i => 'Até ' + fData(x[i]),
        series: tem ? [{ k: 'adq', n: 'Adquiridos', cor: 'var(--c2)', area: true, v: adq }, { k: 'lidos', n: 'Lidos', cor: 'var(--c6)', area: true, v: lid }] : [],
        rodape: i => `<span>${fInt(Math.max(0, adq[i] - lid[i]))} por ler</span>`, vazio: 'Nenhum livro com data de aquisição neste recorte.' });
    };
  } };
}
function pStatus() {
  return { id: 'status', w: 'p-4 m-6', tit: 'Situação de leitura', montar(k) {
    const g = GraficoRosca(k.corpo, { rotulo: 'Situação de leitura do acervo' });
    return c => {
      const base = c.L.acP, cont = contarPor(base, b => b.leit);     // número de leitura: ver c.L
      k.sub.textContent = (c.I.tudo ? 'Todo o acervo' : 'Livros adquiridos ' + c.I.rot) + comLidosOcultos(base);
      g.atualizar({ unidade: 'livros', fatias: Object.keys(LEITURAS).map(s => ({ k: s || 'nd', n: LEITURAS[s].n, cor: LEITURAS[s].cor, v: cont.get(s) || 0, filtravel: false })), vazio: 'Nenhum livro do acervo neste recorte.' });
    };
  } };
}
function pLeituras() {
  return { id: 'leituras', w: 'p-6 m-6', tit: 'Leituras concluídas', montar(k) {
    const g = GraficoBarras(k.corpo, { legenda: k.pe, rotulo: 'Leituras concluídas por período e formato' });
    return c => {
      const B = baldes(c.I.de, c.I.ate, 24), L = B.lista, semData = c.lidos.filter(b => b.lidoEm == null).length;
      k.sub.textContent = `Livros terminados por ${L.length > 1 ? NOME_GRAN[B.g] + ' e ' : ''}formato · ${c.I.rot}${semData && c.I.tudo ? ` · ${plural(semData, 'lido sem data', 'lidos sem data')}` : ''}`;
      g.atualizar({ rot: L.map(b => b.rot), tit: L.map(b => b.tit), parcial: L.length && L[L.length - 1].parcial ? L.length - 1 : -1, inteiro: true,
        series: Object.keys(FORMATOS).map(f => ({ k: f, n: FORMATOS[f].n, cor: FORMATOS[f].cor, v: porBalde(B, c.lidos.filter(b => b.fmt === f), b => b.lidoEm) })), vazio: 'Nenhuma leitura concluída com data neste recorte.' });
    };
  } };
}
function pOrigens(val) {        // val: em reais (Finanças); sem val: em livros (Biblioteca)
  return { id: val ? 'gasto-loja' : 'origens', w: 'p-6 m-6', tit: val ? 'Gasto por loja ou origem' : 'Onde comprei', montar(k) {
    const g = BarrasH(k.corpo, {});
    return c => {
      const m = new Map();
      for (const b of c.acP) { if (!lojaDe(b)) continue; const o = m.get(b.loja) || { n: 0, v: 0, f: {} }; o.n++; o.v += pagoDe(b) || 0; o.f[b.fmt] = (o.f[b.fmt] || 0) + (val ? pagoDe(b) || 0 : 1); m.set(b.loja, o); }
      const linhas = [...m].sort((a, z) => (val ? z[1].v - a[1].v : z[1].n - a[1].n)).slice(0, 10).map(([loja, o]) => ({ k: loja, n: loja, segs: Object.keys(FORMATOS).map(f => ({ n: FORMATOS[f].n, cor: FORMATOS[f].cor, v: o.f[f] || 0 })), rodape: val ? `<span>${plural(o.n, 'livro', 'livros')} · ${fBRL(o.v)}${o.n ? ' · média ' + fBRL(o.v / o.n) : ''}</span>` : `<span>${plural(o.n, 'livro', 'livros')}</span>` }));
      k.sub.textContent = `${val ? 'Valor pago' : 'Livros'} por loja ou origem · ${c.I.rot}`;
      legendaFixa(k.pe, Object.keys(FORMATOS).filter(f => linhas.some(l => l.segs.some(s => s.n === FORMATOS[f].n && s.v > 0))).map(f => [FORMATOS[f].n, FORMATOS[f].cor]));
      g.atualizar({ linhas, fmt: val ? fBRL0 : fInt, vazio: 'Nenhuma origem registrada neste recorte. Informe a loja ao editar um livro.' });
    };
  } };
}
function pLendo(w, id) {
  return { id: id || 'lendo', w: w || 'p-5 m-6', tit: 'Na cabeceira', montar(k) {
    k.corpo.classList.add('lista');
    return c => {
      const lendo = c.ac.filter(b => b.leit === 'lendo').sort((a, z) => (z.prog || 0) - (a.prog || 0)).slice(0, 4);
      // as lidas que o usuário pediu para ocultar contam nos números, mas não aparecem nesta lista — que avisa quantas são
      const lidasVis = c.lidosP.filter(b => !oculto(b)), lidasFora = c.lidosP.length - lidasVis.length;
      const ult = lidasVis.sort((a, z) => (z.lidoEm == null ? -1 : z.lidoEm) - (a.lidoEm == null ? -1 : a.lidoEm) || a._busca.localeCompare(z._busca)).slice(0, 5);   // com data primeiro, da mais recente para trás; depois as sem data
      k.sub.textContent = 'Em leitura agora e últimas leituras concluídas' + (c.I.tudo ? '' : ' ' + c.I.rot);
      let h = '';
      if (lendo.length) h += '<h4 class="li-t">Lendo agora</h4>' + lendo.map(b => linhaLivro(b, '', `<span class="li-prog" title="${b.prog || 0}% lido"><span class="barra"><i style="width:${clamp(b.prog || 0, 0, 100)}%"></i></span><b class="num">${b.prog || 0}%</b></span><span class="fmt so-ic" title="${FORMATOS[b.fmt] ? FORMATOS[b.fmt].n : ''}">${icone(ICONE_FMT[b.fmt] || 'livro', 15)}</span>`)).join('');
      if (ult.length) h += '<h4 class="li-t">Concluídas</h4>' + ult.map(b => linhaLivro(b, '', `<span class="li-v"><b>${b.nota ? estrelas(b.nota) : '<span class="mudo">sem nota</span>'}</b><span>${b.lidoEm != null ? fData(b.lidoEm) : 'sem data'}</span></span>`)).join('');
      if (lidasFora) h += `<p class="li-fora">${icone('olhoOff', 14)}<span>${plural(lidasFora, 'leitura concluída está oculta', 'leituras concluídas estão ocultas')}: você pediu para ocultar o que já leu.</span></p>`;
      setHtml(k.corpo, h || vazioHtml('Nada em leitura nem leituras concluídas neste recorte. Abra um livro e use “Começar a ler” ou “Já li”.'));
    };
  } };
}

/* ───────── recomendações ───────── */
function pMatriz() {
  return { id: 'matriz', w: 'p-5 m-6', tit: 'Fôlego de leitura', montar(k) {
    let h = '<div class="matriz"><span class="mz-q"><span>extensão →</span><span>dificuldade ↓</span></span>' + [1, 2, 3].map(e => `<span class="mz-h"><b>${EXTENSOES[e].n}</b><em>${EXTENSOES[e].d}</em></span>`).join('');
    for (const d of [1, 2, 3]) { h += `<span class="mz-r">${NIVEIS[d].n}</span>`; for (const e of [1, 2, 3]) h += `<button type="button" class="mz" data-d="${d}" data-e="${e}"><b class="num">0</b><span></span></button>`; }
    k.corpo.innerHTML = h + '</div>';
    const cels = $$('.mz', k.corpo);
    k.corpo.addEventListener('click', ev => {
      const b = ev.target.closest('.mz'); if (!b) return;
      const d = +b.dataset.d, e = +b.dataset.e, mesmo = S.dif.size === 1 && S.dif.has(d) && S.ext.size === 1 && S.ext.has(e);
      S.dif.clear(); S.ext.clear(); if (!mesmo) { S.dif.add(d); S.ext.add(e); }
      filtrosMudaram();
    });
    return c => {
      const base = c.DE.recP.filter(b => b.leit !== 'lido'), m = {}; let max = 1;
      for (const b of base) { if (!b._d || !b._e) continue; const key = b._d + '-' + b._e; m[key] = (m[key] || 0) + 1; if (m[key] > max) max = m[key]; }
      k.sub.textContent = 'Dificuldade × extensão das recomendações · clique numa célula para filtrar';
      for (const el of cels) {
        const d = +el.dataset.d, e = +el.dataset.e, n = m[d + '-' + e] || 0, sel = S.dif.has(d) && S.ext.has(e), filtrado = S.dif.size > 0 || S.ext.size > 0;
        el.style.setProperty('--i', (n / max).toFixed(3));
        el.classList.toggle('sel', sel); el.classList.toggle('fora', filtrado && !sel); el.setAttribute('aria-pressed', String(sel));
        el.title = `${NIVEIS[d].n} · ${EXTENSOES[e].n.toLowerCase()} (${EXTENSOES[e].d}): ${plural(n, 'título', 'títulos')}`;
        contarAte($('b', el), n, fInt); $('span', el).textContent = base.length ? fPct(n / base.length) : '';
      }
    };
  } };
}
function pTipoRecs() {
  return { id: 'tipo-recs', w: 'p-4 m-6', tit: 'Ficção × não ficção', montar(k) {
    const g = GraficoRosca(k.corpo, { rotulo: 'Recomendações por tipo', aoClicar(key) { const alvo = tipoFiltro(key); S.tipo = S.tipo === alvo ? '' : alvo; filtrosMudaram(); } });
    return c => {
      const cont = contarPor(c.recP.filter(b => b.leit !== 'lido'), b => b._tipo);     // a fila: o que ainda não foi lido
      k.sub.textContent = 'Recomendações por tipo' + (c.I.tudo ? '' : ' · incluídas ' + c.I.rot);
      g.atualizar({ unidade: 'títulos', fatias: Object.keys(TIPOS).map(t => ({ k: t, n: TIPOS[t].n, cor: TIPOS[t].cor, v: cont.get(t) || 0 })), vazio: 'Nenhuma recomendação neste recorte.' });
    };
  } };
}
function pTemas() {
  // grupos de marcadores que fazem sentido contar nas recomendações (ficam de fora as pendências e as marcas do usuário)
  const grupos = GRUPOS_TAG.map((g, i) => [i, g[0]]).filter(([, n]) => n !== 'Pendências' && n !== 'Suas marcas');
  return { id: 'temas', w: 'p-4 m-6', tit: 'Temas e camadas', montar(k) {
    k.tools.innerHTML = `<label class="sel-w"><span class="so-leitor">Grupo de marcadores</span><select aria-label="Grupo de marcadores">${grupos.map(([i, n]) => `<option value="${i}">${esc(n)}</option>`).join('')}</select></label>`;
    const sel = $('select', k.tools);
    sel.addEventListener('change', () => { S.ui.temas = GRUPOS_TAG[+sel.value][0]; salvar(); render(); });       // guarda o nome: a posição muda quando entra um grupo novo
    const g = BarrasH(k.corpo, { aoClicar(t) { alternar(S.tags, t); filtrosMudaram(); } });
    return c => {
      const i = (grupos.find(x => x[1] === S.ui.temas) || grupos[1])[0], lista = GRUPOS_TAG[i][1], cont = new Map();
      sel.value = String(i);
      // enquanto os marcadores do grupo se somam, as barras são contadas sem a escolha do próprio grupo: continuam todas à vista
      // (as ligadas em destaque) e o número de cada uma é o que ela acrescenta; com o grupo em "todos", conta-se dentro do recorte
      for (const b of c.semGrupo(i).recP) if (b.leit !== 'lido') for (const t of b.tags) if (lista.includes(t)) cont.set(t, (cont.get(t) || 0) + 1);
      for (const t of lista) if (S.tags.has(t) && !cont.has(t)) cont.set(t, 0);       // marcador ligado que não acha nada: a barra fica, com zero, para poder ser desligada ali mesmo
      k.sub.textContent = 'Marcadores mais frequentes nas recomendações · clique para filtrar';
      // as nove mais frequentes; uma barra ligada nunca sai de cena (entra no lugar da menos frequente)
      const ord = [...cont].sort((a, z) => z[1] - a[1]), lig = ord.filter(([t]) => S.tags.has(t));
      const nove = lig.concat(ord.filter(([t]) => !S.tags.has(t)).slice(0, Math.max(0, 9 - lig.length))).sort((a, z) => z[1] - a[1]);
      g.atualizar({ linhas: nove.map(([t, n]) => ({ k: t, n: maiuscula(rotCurto(t)), dica: DICA_TAG[t] || '#' + t, ativo: S.tags.has(t), segs: [{ n: 'recomendações', cor: 'var(--c2)', v: n }] })), vazio: 'Nenhum marcador deste grupo no recorte atual.' });
    };
  } };
}

/* ───────── trilhas de leitura ───────── */
// "tenho 7 de 8 · li 1 · falta 1" — falta o que não está no acervo nem foi lido; sem nada faltando (e sem ter todos), diz que não há o que comprar
const frasesTrilha = x => [x.tenho === x.n ? 'tenho todos os ' + x.n : `tenho ${x.tenho} de ${x.n}`, x.lidos ? `li ${x.lidos}` : '', x.faltam.length ? (x.faltam.length === 1 ? 'falta 1' : 'faltam ' + x.faltam.length) : x.tenho < x.n ? 'nenhum por comprar' : '', x.esc ? plural(x.esc, 'oculto', 'ocultos') : ''].filter(Boolean).join(' · ');
// barra da trilha: lidos (cheio), em casa mas não lidos (claro) e o que falta (vazio)
const barraTrilha = x => { const lidos = x.livros.filter(b => b.leit === 'lido').length, casa = x.livros.filter(b => b.col === 'acervo' && b.leit !== 'lido').length; return `<span class="tr-b" aria-hidden="true"><i class="l" style="width:${x.n ? (lidos / x.n * 100).toFixed(1) : 0}%"></i><i class="c" style="width:${x.n ? (casa / x.n * 100).toFixed(1) : 0}%"></i></span>`; };
// O progresso e a posse são coisas diferentes: ter todos não significa ter lido todos.
const progressoTrilha = x => x.n && !x.esc && x.lidos === x.n ? 'concluida' : x.lidos || x.livros.some(b => b.leit === 'lendo') ? 'andamento' : 'nao-iniciada';
const prontaParaComecar = x => progressoTrilha(x) === 'nao-iniciada' && !!proximoDaTrilha(x);
const resumoTiposTrilhas = ts => `${ts.length} trilhas · ${ts.filter(x => x.t.tipo === 'livros').length} de livros · ${ts.filter(x => x.t.tipo === 'hqs').length} de HQs · ${ts.filter(x => x.t.tipo === 'hibrida').length} híbridas`;
function pAtalhoTrilhas(id, w) {
  return { id: id || 'trilhas-atalho', w: w || 'p-5 m-6', tit: 'Trilhas de leitura', montar(k) {
    k.corpo.innerHTML = `<p class="nota">Explore percursos de leitura com livros do acervo e recomendações.</p><p><button type="button" class="btn" data-ir="trilhas">Ver todas as trilhas ${icone('dir', 14)}</button></p>`;
    return c => { k.sub.textContent = resumoTiposTrilhas(c.trilhas); };
  } };
}
function pTrilhas(w, id) {
  return { id: id || 'trilhas', w: w || 'p-12', tit: 'Trilhas de leitura', montar(k) {
    segmento(k.tools, [['ordem', 'Na ordem'], ['perto', 'Falta pouco'], ['agora', 'Começar agora']], 'trilhas');
    const destaque = document.createElement('div'); destaque.className = 'tr-destaque';
    destaque.innerHTML = `<strong>Explore também quadrinhos e histórias nos dois formatos</strong><div><button type="button" class="btn tr-atalho-tipo" data-tr-atalho="hqs"></button><button type="button" class="btn tr-atalho-tipo" data-tr-atalho="hibrida"></button></div>`;
    k.el.insertBefore(destaque, k.corpo);
    const filtros = document.createElement('div'); filtros.className = 'tr-filtros';
    filtros.innerHTML = `<label>Buscar<input type="search" data-tr-f="q" placeholder="Trilha, livro, autor ou tema" autocomplete="off"></label>
      <label>Tipo<select data-tr-f="tipo"><option value="">Todas</option><option value="livros">Livros</option><option value="hqs">HQs</option><option value="hibrida">Híbridas</option></select></label>
      <label>Eixo dos livros<select data-tr-f="eixo"><option value="">Todos os eixos</option>${EIXOS.slice(1).map((e, i) => `<option value="${i + 1}">${esc(e.n)}</option>`).join('')}</select></label>
      <label>Tema dos livros<select data-tr-f="tema"><option value="">Todos os temas</option></select></label>
      <label>Dificuldade<select data-tr-f="dif"><option value="">Todas</option><option value="1">Leve (d1)</option><option value="2">Média (d2)</option><option value="3">Exigente (d3)</option></select></label>
      <label>Posse<select data-tr-f="posse"><option value="">Todas</option><option value="todos">Todos no acervo</option><option value="faltam">Com livros visíveis fora do acervo</option><option value="nenhum">Nenhum no acervo</option></select></label>
      <label>Leitura<select data-tr-f="progresso"><option value="">Todas</option><option value="nao-iniciada">Não iniciadas</option><option value="andamento">Em andamento</option><option value="concluida">Concluídas</option><option value="agora">Prontas para começar</option></select></label>
      <button type="button" class="btn sm" data-tr-limpar>Limpar</button>`;
    k.el.insertBefore(filtros, k.corpo);
    const valores = () => Object.fromEntries([...filtros.querySelectorAll('[data-tr-f]')].map(e => [e.dataset.trF, e.value]));
    destaque.addEventListener('click', e => { const b = e.target.closest('[data-tr-atalho]'); if (!b) return; filtros.querySelector('[data-tr-f=tipo]').value = b.dataset.trAtalho; render(); });
    filtros.addEventListener('input', e => { if (e.target.matches('input')) render(); });
    filtros.addEventListener('change', e => { if (e.target.matches('select')) render(); });
    filtros.addEventListener('click', e => { if (e.target.closest('[data-tr-limpar]')) { filtros.querySelectorAll('[data-tr-f]').forEach(el => { el.value = ''; }); render(); } });
    k.corpo.classList.add('lista', 'tr-lista-ampla');
    k.corpo.addEventListener('click', e => { const b = e.target.closest('[data-trilha]'); if (!b) return; const t = TRILHAS.find(x => x.tag === b.dataset.trilha); if (t) dlgTrilha(t); });
    legendaFixa(k.pe, [['lidos', 'var(--good)'], ['no acervo, por ler', 'var(--c2)'], ['faltam', 'var(--line-2)']]);
    const cobertura = document.createElement('span'); cobertura.className = 'nota'; k.pe.appendChild(cobertura);
    return c => {
      const todas = c.trilhas, selectTema = filtros.querySelector('[data-tr-f=tema]'), temaAtual = selectTema.value;
      for (const [tipo, rotulo] of [['hqs', 'HQs'], ['hibrida', 'Híbridas']]) {
        const botao = destaque.querySelector(`[data-tr-atalho="${tipo}"]`), n = todas.filter(x => x.t.tipo === tipo).length;
        botao.textContent = `${n} trilhas ${rotulo}`;
        botao.setAttribute('aria-pressed', String(filtros.querySelector('[data-tr-f=tipo]').value === tipo));
      }
      const temas = [...new Set(todas.flatMap(x => x.livros.flatMap(tagsTema)))].sort((a, b) => rotTag(a).localeCompare(rotTag(b), 'pt-BR'));
      setHtml(selectTema, '<option value="">Todos os temas</option>' + temas.map(t => `<option value="${esc(t)}">${esc(rotTag(t))}</option>`).join(''));
      selectTema.value = temas.includes(temaAtual) ? temaAtual : '';
      const f = valores(), q = norm(f.q.trim());
      const xs = todas.filter(x => {
        const busca = [x.t.nome, x.t.desc, ...x.livros.flatMap(b => [b.t, b.a, ...tagsTema(b).map(rotTag)])].join(' ');
        if (q && !norm(busca).includes(q)) return false;
        if (f.tipo && x.t.tipo !== f.tipo) return false;
        if (f.eixo && !x.livros.some(b => b.eixo === +f.eixo)) return false;
        if (f.tema && !x.livros.some(b => tagsTema(b).includes(f.tema))) return false;
        if (f.dif && !x.livros.some(b => b._d === +f.dif)) return false;
        if (f.posse === 'todos' && (!x.n || x.esc || x.tenho !== x.n)) return false;
        if (f.posse === 'faltam' && x.tenho >= x.n) return false;
        if (f.posse === 'nenhum' && (x.tenho || !x.n || x.esc)) return false;
        if (f.progresso === 'agora' && !prontaParaComecar(x)) return false;
        if (f.progresso && f.progresso !== 'agora' && progressoTrilha(x) !== f.progresso) return false;
        return true;
      });
      if (S.ui.trilhas === 'perto') xs.sort((a, z) => (a.faltam.length ? 0 : 1) - (z.faltam.length ? 0 : 1) || a.faltam.length - z.faltam.length || z.n - a.n || a.t.n - z.t.n);
      if (S.ui.trilhas === 'agora') xs.sort((a, z) => Number(!!proximoDaTrilha(z)) - Number(!!proximoDaTrilha(a)) || a.t.n - z.t.n);
      const emTrilha = new Set(todas.flatMap(x => x.livros.filter(b => b.col === 'acervo').map(b => b.id)));
      const acervo = DB.livros.filter(b => b.col === 'acervo' && !oculto(b, true)).length;
      cobertura.textContent = `Acervo visível em trilhas: ${emTrilha.size} de ${acervo} livros distintos${acervo ? ` (${(100 * emTrilha.size / acervo).toFixed(1).replace('.', ',')}%)` : ''}.`;
      k.sub.textContent = `${xs.length} de ${todas.length} roteiros · eixo, tema e dificuldade: ao menos um livro visível correspondente a cada filtro. Os filtros globais de livros não se aplicam aqui; regras de ocultação continuam valendo e podem ser alteradas nas outras guias.`;
      setHtml(k.corpo, xs.length ? xs.map(x => { const proximo = proximoDaTrilha(x), extra = TRILHAS_LIVRES.has(x.t.tag) ? 'Coleção de escolha livre' : proximo ? 'Próximo disponível: ' + proximo.t : progressoTrilha(x) === 'concluida' ? 'Leitura concluída' : 'Próximo na ordem indisponível ou oculto';
        return `<button type="button" class="li tr" data-trilha="${x.t.tag}" title="${esc(x.t.nome)}"><span class="tr-n">${x.t.n}</span><span class="li-m"><b>${esc(x.t.nome)}</b><span>${frasesTrilha(x)}</span><span>${esc(extra)}</span></span><span class="pill tr-tipo tr-tipo-${x.t.tipo}">${ROTULO_TRILHA_TIPO[x.t.tipo]}</span>${barraTrilha(x)}</button>`; }).join('') : vazioHtml('Nenhuma trilha corresponde aos filtros. Experimente limpar ou mudar a busca.'));
    };
  } };
}
// Coleções são escolhas livres, não uma sequência nem um pré-requisito.
const TRILHAS_LIVRES = new Set(['trilha-portas-de-entrada', 'trilha-grandes-desafios']);
// Nas sequências, sugere apenas o primeiro não lido, se disponível; não infere dependências externas de série.
const proximoDaTrilha = x => { if (x.esc || TRILHAS_LIVRES.has(x.t.tag)) return null; const b = x.livros.find(y => y.leit !== 'lido'); return b && b.col === 'acervo' ? b : null; };
const estadoNaTrilha = b => (b.leit === 'lido' ? ['leit-lido', b.col === 'acervo' ? 'Lido' : 'Lido · não tenho'] : b.col === 'acervo' ? (b.leit === 'lendo' ? ['leit-lendo', 'Lendo'] : ['col-acervo', 'Tenho']) : b.col === 'desejo' ? ['col-desejo', 'Na lista de compra'] : ['', 'Falta']);
// Ligações curatoriais explícitas; as restantes são sugeridas por livros em comum.
const PONTES_TRILHAS = {
  'trilha-aco-e-fe': ['trilha-rosas-e-espadas'],
  'trilha-rosas-e-espadas': ['trilha-aco-e-fe', 'trilha-catedrais-e-cortes'],
  'trilha-lovecraft-widows-bay': ['trilha-pesadelos-de-papel'],
  'trilha-pesadelos-de-papel': ['trilha-lovecraft-widows-bay'],
  'trilha-psicanalise-em-degraus': ['trilha-sociologia-em-degraus'],
  'trilha-sociologia-em-degraus': ['trilha-psicanalise-em-degraus'],
  'trilha-origens': ['trilha-evolucao'], 'trilha-evolucao': ['trilha-origens']
};
function sugestoesTrilha(t) {
  const explicitas = (PONTES_TRILHAS[t.tag] || []).map(tag => TRILHAS.find(x => x.tag === tag)).filter(Boolean);
  const chaves = new Set(t.linhas);
  const outras = TRILHAS.filter(x => x !== t && !explicitas.includes(x))
    .map(x => ({ t: x, n: x.linhas.filter(k => chaves.has(k)).length }))
    .filter(x => x.n).sort((a, b) => b.n - a.n || a.t.n - b.t.n).map(x => x.t);
  return explicitas.concat(outras).slice(0, 3);
}
function dlgTrilha(t) {
  const corpo = () => {
    const x = ctxAtual().trilhas.find(y => y.t === t), paraLista = x.faltam.filter(b => b.col === 'rec');
    const ds = x.livros.map(b => b._d).filter(d => d >= 1 && d <= 3);
    const es = x.livros.map(b => b._e);
    const paginas = es.length && es.every(e => e >= 1 && e <= 3) ? es.reduce((n, e) => n + [0, 170, 375, 800][e], 0) : null;
    const proximo = proximoDaTrilha(x), relacionadas = sugestoesTrilha(t);
    return { x, paraLista, html: `<p class="dlg-sub"><span class="pill tr-tipo tr-tipo-${t.tipo}">${ROTULO_TRILHA_TIPO[t.tipo]}</span> ${esc(t.desc)}</p>
      ${TRILHAS_LIVRES.has(t.tag) ? '<p class="nota">Coleção de escolha livre: os livros podem ser lidos em qualquer ordem.</p>' : ''}
      <p class="nota">${x.livros.length && !TRILHAS_LIVRES.has(t.tag) ? `Porta de entrada: ${esc(x.livros[0].t)}. ` : ''}${ds.length ? `Dificuldade: d${Math.min(...ds)}–d${Math.max(...ds)}${ds.length < x.n ? ' (parcial)' : ''}. ` : ''}${paginas ? `<label>Ritmo: <input data-tr-ritmo type="number" min="1" max="1000" value="30" style="width:5em"> páginas/dia.</label> <span data-tr-tempo data-paginas="${paginas}">Estimativa muito aproximada: ${Math.ceil(paginas / 30)} dias.</span> Calculada por faixas de extensão, não por páginas reais; séries podem durar mais.` : 'Sem estimativa de tempo: faltam dados de extensão.'}${x.esc ? ' Calculado apenas para livros visíveis.' : ''}</p>
      ${proximo ? `<p class="nota">Para começar agora: <button type="button" class="lk" data-livro="${proximo.id}">${esc(proximo.t)}</button> (primeiro não lido disponível).</p>` : ''}
      ${relacionadas.length ? `<p class="nota">Se gostou, siga para: ${relacionadas.map(r => `<button type="button" class="lk" data-tr-rel="${r.tag}">${esc(r.curto)}</button>`).join(' · ')}</p>` : ''}
      <p class="tr-res">${barraTrilha(x)}<span><b>${maiuscula(frasesTrilha(x))}</b></span><span class="tr-a"><button type="button" class="lk" data-tr-tabela>ver na tabela</button><button type="button" class="lk" data-tr-imprimir title="Imprimir esta trilha — a caixa de impressão também salva em PDF">imprimir</button><button type="button" class="lk" data-tr-copiar title="Copiar esta trilha como texto, para colar numa mensagem ou num bloco de notas">copiar</button></span></p>
      <ol class="tr-l">${x.vis.map((b, i) => { const [cls, rot] = estadoNaTrilha(b); return `<li><button type="button" class="li" data-livro="${b.id}"><span class="tr-n">${i + 1}</span>${capaHtml(b)}<span class="li-m"><b>${esc(b.t)}</b><span>${esc(b.a || 'Autor não informado')}</span></span>${t.tipo === 'hibrida' ? `<span class="pill tr-formato">${b._tipo === 'HQ' ? 'HQ' : 'Livro'}</span>` : ''}<span class="pill ${cls}">${rot}</span></button></li>`; }).join('')}</ol>
      ${x.esc ? `<p class="nota tr-fora">${icone('olhoOff', 14)}<span>${plural(x.esc, 'livro desta trilha não aparece', 'livros desta trilha não aparecem')} aqui: você pediu para ocultar. Para vê-${x.esc === 1 ? 'lo' : 'los'}, use “Ocultar”, na barra de filtros.</span></p>` : ''}
      <p class="nota">${TRILHAS_LIVRES.has(t.tag) ? 'Seleção livre, sem ordem obrigatória.' : 'A ordem é a sugerida no catálogo (catalogo/trilhas.md).'} Clique num livro para abrir a ficha.</p>` };
  };
  const r = corpo();
  Dlg.abrir({ titulo: `Trilha ${t.n} · ${t.nome}`, largo: true, corpo: r.html,
    botoes: (r.paraLista.length ? [{ n: r.paraLista.length === 1 ? 'Quero comprar o que falta' : `Quero comprar os ${r.paraLista.length} que faltam`, acao() {
        const livros = corpo().paraLista; for (const b of livros) { paraListaDeCompra(b); marcarMeu(b); marcarPosse(b); derivar(b); }
        salvar(); render(); if (Gaveta.id) desenharGaveta();
        toast(`${plural(livros.length, 'livro foi', 'livros foram')} para as próximas aquisições.`);
      } }] : []).concat([{ n: 'Fechar', cls: 'pri' }]),
    aoAbrir(el) {
      el.addEventListener('input', e => {
        if (!e.target.matches('[data-tr-ritmo]')) return;
        const saida = el.querySelector('[data-tr-tempo]'), ritmo = Number(e.target.value);
        if (saida) saida.textContent = ritmo >= 1 && ritmo <= 1000 ? `Estimativa muito aproximada: ${Math.ceil(Number(saida.dataset.paginas) / ritmo)} dias.` : 'Informe um ritmo entre 1 e 1000 páginas/dia.';
      });
      el.addEventListener('click', e => {
        const li = e.target.closest('[data-livro]'); if (li) { const id = li.dataset.livro; Dlg.fechar(); abrirLivro(id); return; }
        const rel = e.target.closest('[data-tr-rel]'); if (rel) { const outra = TRILHAS.find(y => y.tag === rel.dataset.trRel); if (outra) { Dlg.fechar(); dlgTrilha(outra); } return; }
        if (e.target.closest('[data-tr-imprimir]')) { imprimirFolha(folhaDaTrilha(t, corpo().x)); return; }
        if (e.target.closest('[data-tr-copiar]')) { copiarFolha(folhaDaTrilha(t, corpo().x)); return; }
        // "ver na tabela": fecha tudo e mostra, na visão geral, só os livros da trilha
        if (e.target.closest('[data-tr-tabela]')) { Dlg.fechar(); fecharGaveta(); limparFiltros(false); S.tags.add(t.tag); irPara('geral'); toast(`Filtrando pela trilha “${t.curto}”.`); }
      });
    } });
}

/* ───────── o que comprar primeiro ───────── */
function pCompra(w, id, quantos) {
  const N = quantos || 8;
  return { id: id || 'compra', w: w || 'p-7', tit: 'O que comprar primeiro', montar(k) {
    k.corpo.classList.add('lista', 'oc');
    k.corpo.addEventListener('click', e => { const bt = e.target.closest('[data-desejar]'); if (!bt) return; const b = porId(bt.dataset.desejar); if (b) acao(b, 'desejar'); });
    k.pe.className = 'card-f oc-pe';
    k.pe.innerHTML = '<span class="oc-n"></span><button type="button" class="lk" data-oc-tudo>ver a lista inteira nesta ordem</button>';
    k.pe.addEventListener('click', e => { if (e.target.closest('[data-oc-tudo]')) verOrdemDeCompra(); });
    return c => {
      const noRecorte = new Set(c.rec), ordem = c.compra, vis = ordem.lista.filter(o => noRecorte.has(o.b)), it = vis.slice(0, N);
      k.sub.textContent = 'Recomendações que ainda não tenho, na ordem sugerida · o motivo vem ao lado';
      setHtml(k.corpo, it.length ? it.map(o => `<div class="oc-l"><button type="button" class="li" data-id="${o.b.id}"><span class="tr-n">${o.pos}º</span>${capaHtml(o.b)}<span class="li-m"><b>${esc(o.b.t)}</b><span>${esc(o.b.a || 'Autor não informado')}</span><span class="oc-m" title="${esc(o.motivos.join(' · '))}">${esc(o.motivos.join(' · ') || 'sem destaque no catálogo')}</span></span></button><button type="button" class="ib oc-b" data-desejar="${o.b.id}" aria-label="Quero comprar: ${esc(o.b.t)}" title="Quero comprar (vai para as próximas aquisições)">${icone('sacola', 16)}</button></div>`).join('')
        : vazioHtml(ordem.total ? 'Nenhuma recomendação por comprar neste recorte.' : 'Não há recomendações por comprar: tudo o que o catálogo recomenda já está no acervo, na lista de compra ou foi lido.'));
      $('.oc-n', k.pe).textContent = vis.length ? `${vis.length === ordem.total ? '' : fInt(vis.length) + ' no recorte · '}${plural(ordem.total, 'recomendação por comprar', 'recomendações por comprar')} · a ordem não olha preços` : '';
      $('[data-oc-tudo]', k.pe).hidden = vis.length <= N;
    };
  } };
}
/* abre a tabela das recomendações ordenada pela ordem de compra */
function verOrdemDeCompra() {
  S.tab.recs = Object.assign(S.tab.recs || {}, { aba: 'todos', q: '', ord: 'compra', dir: 1, pag: 0 });
  irPara('recs');
  const t = $('#p-tab-recs'); if (!t) return;
  const q = $('input[type=search]', t); if (q) q.value = '';
  t.scrollIntoView({ block: 'start' }); focar($('th[data-c="compra"] button', t) || t, 3);
}
function pSugestoes(w, id) {
  return { id: id || 'sugestoes', w: w || 'p-4 m-6', tit: 'Sugestões da vez', montar(k) {
    k.tools.innerHTML = `<button type="button" class="btn sm" data-sortear>${icone('sortear', 14)}Sortear</button>`;
    k.tools.addEventListener('click', e => { if (e.target.closest('[data-sortear]')) { S.ui.sorteio = (S.ui.sorteio || 0) + 1; render(); } });
    k.corpo.classList.add('lista');
    return c => {
      const r = mulberry32(hashStr('sug|' + (S.ui.sorteio || 0) + '|' + c.T));
      const esc5 = c.recP.filter(b => b.leit !== 'lido').map(b => [b, (b._top ? 0.5 : 0) + r()]).sort((a, z) => z[1] - a[1]).slice(0, 5).map(x => x[0]);
      k.sub.textContent = 'Cinco títulos do recorte atual, com preferência pelas prioridades';
      setHtml(k.corpo, esc5.length ? esc5.map(b => linhaLivro(b, '', `<span class="li-v"><b>${pontos(b._d)}</b><span>${b._d ? NIVEIS[b._d].n.toLowerCase() : '—'} · ${b._e ? EXTENSOES[b._e].n.toLowerCase() : '—'}</span></span>${b._top ? `<span class="top" title="Prioridade (#top)">${icone('estrela', 14)}</span>` : '<span class="top vazio"></span>'}`)).join('') : vazioHtml('Nenhuma recomendação neste recorte.'));
    };
  } };
}

/* ───────── próximas aquisições ───────── */
function pPrioridade() {
  return { id: 'prioridade', w: 'p-4 m-6', tit: 'Cesta por prioridade', montar(k) {
    segmento(k.tools, [['valor', 'Valor'], ['itens', 'Itens']], 'prio');
    const g = GraficoRosca(k.corpo, { rotulo: 'Cesta de aquisições por prioridade' });
    return c => {
      const val = S.ui.prio === 'valor';
      k.sub.textContent = val ? 'Melhor preço de hoje somado por prioridade' : 'Itens da lista por prioridade';
      g.atualizar({ unidade: val ? 'na cesta' : 'itens', fmt: val ? fBRL0 : fInt, fmtTotal: val ? fBRL0 : fInt, vazio: c.des.length ? 'Os itens da lista ainda não têm cotação.' : 'A lista de próximas aquisições está vazia neste recorte.',
        fatias: [1, 2, 3, 0].map(p => ({ k: 'p' + p, n: PRIORIDADES[p].n, cor: PRIORIDADES[p].cor, filtravel: false, v: soma(c.des.filter(b => (b.prio || 0) === p), b => (val ? (c.px(b).hoje ? c.px(b).hoje.p : 0) : 1)) })) });
    };
  } };
}
function pDistancia() {
  return { id: 'distancia', w: 'p-7', tit: 'Distância até o preço-alvo', montar(k) {
    k.corpo.classList.add('rolavel');
    const g = BarrasDiv(k.corpo, { dicaClique: 'clique para abrir o livro', aoClicar: id => abrirLivro(id) });
    return c => {
      k.sub.textContent = 'Melhor preço de hoje em relação ao alvo · à esquerda, já vale comprar';
      g.atualizar({ linhas: c.des.map(b => ({ b, x: c.px(b) })).filter(o => o.x.hoje && o.b.alvo).map(({ b, x }) => ({ k: b.id, n: b.t, v: x.hoje.p / b.alvo - 1, dica: [{ n: 'Melhor preço · ' + x.hoje.f, v: fBRL(x.hoje.p) }, { n: 'Preço-alvo', v: fBRL(b.alvo) }, { n: 'Diferença', v: fBRL(x.hoje.p - b.alvo), forte: true }] })).sort((a, z) => a.v - z.v),
        vazio: c.des.length ? 'Defina preços-alvo e registre cotações para comparar.' : 'A lista de próximas aquisições está vazia neste recorte.' });
    };
  } };
}
function pLojasBaratas() {
  return { id: 'lojas', w: 'p-5 m-6', tit: 'Onde está mais barato', montar(k) {
    const g = BarrasH(k.corpo, {});
    const extra = document.createElement('div'); extra.className = 'resumo-fmt'; k.corpo.appendChild(extra);
    return c => {
      const m = new Map();
      for (const b of c.des) { const x = c.px(b); if (!x.hoje) continue; const o = m.get(x.hoje.f) || { n: 0, v: 0 }; o.n++; o.v += x.hoje.p; m.set(x.hoje.f, o); }
      k.sub.textContent = 'Loja com o melhor preço de hoje para cada item da lista';
      g.atualizar({ linhas: [...m].sort((a, z) => z[1].n - a[1].n).map(([f, o]) => ({ k: f, n: f, segs: [{ n: 'itens mais baratos aqui', cor: corFonte(f), v: o.n }], rodape: `<span>${fBRL(o.v)} somados</span>` })), vazio: 'Sem cotações para comparar lojas.' });
      let barato = 0, caro = 0, comp = 0;             // quanto custa não comparar: melhor × pior loja de cada item
      for (const b of c.des) {
        const x = c.px(b); if (!x.hoje) continue;
        const ps = fontesDe(b).map(f => precoEm(b.px[f], c.I.ate)).filter(Boolean).map(o => o[1]); if (ps.length < 2) continue;
        comp++; barato += x.hoje.p; caro += Math.max(...ps);
      }
      const porFmt = contarPor(c.des, b => b.fmt || 'fisico');
      setHtml(extra, (comp && caro > barato ? `<span class="rf-t">Vale comparar · ${plural(comp, 'item cotado', 'itens cotados')} em 2 ou mais lojas</span><span class="pr-i"><em>Na mais barata</em><b class="num">${fBRL0(barato)}</b></span><span class="pr-i"><em>Na mais cara</em><b class="num">${fBRL0(caro)}</b></span><span class="pr-i"><em>Diferença</em><b class="num bom">${fBRL0(caro - barato)}</b><span>${fPct(1 - barato / caro)} a menos</span></span>` : '') +
        (c.des.length ? '<span class="rf-t">Formato desejado</span>' + Object.keys(FORMATOS).filter(f => porFmt.get(f)).map(f => `<span class="rf"><span class="fmt">${icone(ICONE_FMT[f], 15)}${FORMATOS[f].n}</span><b class="num">${fInt(porFmt.get(f))}</b></span>`).join('') : ''));
    };
  } };
}

/* ───────── preços ───────── */
const cotavel = b => b.col === 'desejo' || (b.col === 'rec' && b.track);      // pode receber cotação: está na lista de compra ou é uma recomendação monitorada
function livroSel(c) {
  let b = c.rast.find(x => x.id === S.sel);
  if (!b) b = c.rast.find(x => c.px(x).sit === 'agora') || c.rast[0] || null;
  S.sel = b ? b.id : '';
  return b;
}
function pPrecoLoja() {
  return { id: 'px-loja', w: 'p-8', tit: 'Preço por loja', montar(k) {
    k.tools.innerHTML = '<label class="sel-w"><span class="so-leitor">Livro acompanhado</span><select aria-label="Livro acompanhado"></select></label>';
    const sel = $('select', k.tools);
    sel.addEventListener('change', () => { S.sel = sel.value; render(); });
    const g = GraficoLinha(k.corpo, { legenda: k.pe, rotulo: 'Histórico de preço por loja' });
    const res = document.createElement('div'); res.className = 'px-res'; k.corpo.after(res);
    res.addEventListener('click', e => { const b = e.target.closest('[data-id]'); if (b) abrirLivro(b.dataset.id); });
    return c => {
      const b = livroSel(c), ord = arr => arr.slice().sort((a, z) => a.t.localeCompare(z.t, 'pt-BR'));
      const grupo = (n, arr) => (arr.length ? `<optgroup label="${n}">${ord(arr).map(x => `<option value="${x.id}">${esc(x.t)}</option>`).join('')}</optgroup>` : '');
      setHtml(sel, grupo('Próximas aquisições', c.rast.filter(x => x.col === 'desejo')) + grupo('Recomendações monitoradas', c.rast.filter(x => x.col !== 'desejo')));
      sel.value = b ? b.id : ''; sel.disabled = !b; sel.parentNode.hidden = !b;
      if (!b) { k.sub.textContent = 'Histórico de cotações de um livro, loja a loja'; setHtml(res, ''); g.atualizar({ x: [], series: [], rot: () => '', vazio: c.seg.some(cotavel) ? 'Nenhum item com cotações neste recorte. Use “Registrar cotação”, nesta página, para começar a acompanhar.' : DB.livros.some(cotavel) ? 'Nenhum item com cotações com os filtros atuais.' : 'Nenhum item com cotações ainda. Abra uma recomendação e use “Monitorar preço” para começar a acompanhar.' }); return; }
      const fontes = Object.keys(b.px).filter(f => b.px[f].length), prim = Math.min(...fontes.map(f => b.px[f][0][0])), ini = Math.max(c.I.de, prim), fim = c.I.ate;
      let x = [];
      if (fim >= ini) { const dias = new Set([ini, fim]); for (const f of fontes) for (const p of b.px[f]) if (p[0] > ini && p[0] < fim) dias.add(p[0]); x = [...dias].sort((a, z) => a - z); }
      if (x.length > 420) { const passo = x.length / 420, y = []; for (let i = 0; i < 420; i++) y.push(x[Math.floor(i * passo)]); y[y.length - 1] = x[x.length - 1]; x = y; }
      const doFmt = fontesDe(b), ev = x.length ? eventosPromo(ini, fim) : [], xp = c.px(b);
      k.sub.textContent = `${b.t}${b.a ? ' — ' + b.a : ''} · ${c.I.tudo ? 'desde a primeira cotação' : c.I.rot}`;
      g.atualizar({ x, zero: false, ordenarDica: true, fmtY: fBRL, fmtEixo: fBRLc, rot: i => rotEixoX(x[i], fim - ini), tit: i => fDiaMesAno(x[i]),
        series: fontes.map(f => ({ k: f, n: f + (doFmt.includes(f) ? '' : tipoFonte(f) === 'virtual' ? ' (e-book)' : ' (físico)'), cor: corFonte(f), degrau: true, larg: 2, tracejado: !doFmt.includes(f), v: x.map(d => { const o = precoEm(b.px[f], d); return o ? o[1] : null; }) })),
        refs: b.alvo ? [{ v: b.alvo, n: 'alvo ' + fBRL(b.alvo), leg: 'Preço-alvo', cor: 'var(--good)' }] : [],
        rodape: i => { const e = ev.find(e => x[i] >= e.de && x[i] <= e.ate); return e ? `<span>${esc(e.n)}</span>` : ''; }, vazio: 'Este livro ainda não tinha cotações neste período.' });
      setHtml(res, xp.hoje ? `<span class="pr-i"><em>Melhor preço</em><b class="num">${fBRL(xp.hoje.p)}</b><span>${esc(xp.hoje.f)}</span></span>` +
        (xp.res ? `<span class="pr-i"><em>Mínimo no período</em><b class="num">${fBRL(xp.res.min)}</b><span>${fDiaMes(xp.res.minDia)} · ${esc(xp.res.minFonte)}</span></span><span class="pr-i"><em>Variação</em><b>${varHtml(xp.res.var)}</b><span>melhor preço</span></span>` : '') +
        `<span class="pr-i"><em>Preço-alvo</em><b class="num">${b.alvo ? fBRL(b.alvo) : '—'}</b><span>${badgeSit(xp.sit)}</span></span><button type="button" class="btn sm" data-id="${b.id}">Abrir livro${icone('dir', 14)}</button>` : '');
    };
  } };
}
function pAlertas() {
  return { id: 'alertas', w: 'p-4 m-6', tit: 'Alertas de preço', montar(k) {
    k.corpo.classList.add('lista', 'rolavel');
    return c => {
      const T = c.I.ate, al = [];
      for (const b of c.rast) {
        const x = c.px(b); if (!x.hoje) continue;
        const s7 = melhorEm(b, T - 7), v7 = s7 ? x.hoje.p / s7.p - 1 : 0, r180 = resumoPrecos(b, T - 180, T), onde = `${fBRL(x.hoje.p)} · ${x.hoje.f}`;
        if (x.sit === 'agora') al.push({ b, ic: 'alvo', cls: 'bom', t: x.hoje.p < b.alvo - 0.005 ? `${fPct(1 - x.hoje.p / b.alvo)} abaixo do alvo de ${fBRL0(b.alvo)}` : `No preço-alvo de ${fBRL0(b.alvo)}`, d: onde, o: x.hoje.p / b.alvo });
        else if (v7 <= -0.08) al.push({ b, ic: 'queda', cls: 'bom', t: `Caiu ${fPct(-v7)} em 7 dias`, d: onde, o: 2 + v7 });
        else if (r180 && x.hoje.p <= r180.min + 0.005 && r180.max > r180.min * 1.04) al.push({ b, ic: 'queda', cls: 'bom', t: 'Menor preço em 6 meses', d: onde, o: 2.5 });
        else if (x.sit === 'quase') al.push({ b, ic: 'relogio', cls: 'aviso', t: `Faltam ${fBRL(x.hoje.p - b.alvo)} para o alvo`, d: onde, o: 3 + x.hoje.p / b.alvo });
        else if (v7 >= 0.08) al.push({ b, ic: 'alta', cls: 'ruim', t: `Subiu ${fPct(v7)} em 7 dias`, d: onde, o: 6 - v7 });
      }
      al.sort((a, z) => a.o - z.o);
      k.sub.textContent = al.length ? `${plural(al.length, 'aviso', 'avisos')} em ${fData(T)}` : 'Quedas, altas e itens perto do alvo';
      setHtml(k.corpo, al.length ? al.map(a => `<button type="button" class="li al" data-sel="${a.b.id}"><span class="al-i ${a.cls}">${icone(a.ic, 15)}</span><span class="li-m"><b>${esc(a.b.t)}</b><span class="al-t ${a.cls}">${esc(a.t)}</span><span class="al-d">${esc(a.d)}</span></span></button>`).join('') : vazioHtml(c.rast.length ? 'Nenhum movimento relevante: nada abaixo do alvo nem variações acima de 8% na semana.' : 'Sem itens acompanhados neste recorte.'));
    };
  } };
}
function pVariacao() {
  return { id: 'variacao', w: 'p-7', tit: 'Variação do melhor preço', montar(k) {
    k.corpo.classList.add('rolavel');
    const g = BarrasDiv(k.corpo, { dicaClique: 'clique para ver o histórico por loja', aoClicar: id => selecionarPreco(id) });
    return c => {
      k.sub.textContent = `Do início ao fim do período, por item acompanhado · ${c.I.tudo ? 'desde a primeira cotação' : c.I.rot}`;
      g.atualizar({ linhas: c.rast.map(b => ({ b, r: c.px(b).res })).filter(o => o.r).map(({ b, r }) => ({ k: b.id, n: b.t, v: r.var, ativo: b.id === S.sel, dica: [{ n: 'Início · ' + fData(r.de), v: fBRL(r.ini) }, { n: 'Fim · ' + fData(r.ate), v: fBRL(r.fim) }, { n: 'Mínimo · ' + r.minFonte, v: fBRL(r.min) }, { n: 'Média', v: fBRL(r.media) }] })).sort((a, z) => a.v - z.v), vazio: 'Sem cotações no período para calcular variações.' });
    };
  } };
}
function pCotacao() {
  return { id: 'cotacao', w: 'p-5 m-6', tit: 'Registrar cotação', montar(k) {
    k.sub.textContent = 'O painel não consulta lojas: confira o preço e anote aqui';
    // a lista traz também quem ainda não tem nenhuma cotação (é aqui que a primeira entra)
    let novo = '';
    const f = formCotacao(k.corpo, { comLivro: true, aoEscolher(b) { novo = b.id; }, aoSalvar(b) { S.sel = b.id; novo = ''; } });
    const sem = document.createElement('div'); sem.className = 'cot-sem'; sem.hidden = true; k.corpo.appendChild(sem);
    return c => {
      const lista = c.seg.filter(cotavel);
      // sem nenhum livro para cotar, um formulário que não pode ser usado só confunde: no lugar dele, como começar
      f.el.hidden = !lista.length; sem.hidden = !!lista.length;
      if (!lista.length) setHtml(sem, vazioHtml(DB.livros.some(cotavel) ? 'Nenhum item da lista de compra com os filtros atuais.'
        : 'Nenhum livro para cotar ainda. Abra uma recomendação e use “Quero comprar” ou “Monitorar preço”: ela passa a aparecer aqui.'));
      f.atualizar(lista, lista.find(b => b.id === novo && !rastreado(b)) || livroSel(c) || lista[0] || null);
    };
  } };
}
function selecionarPreco(id) {
  S.sel = id; render();
  const el = $('#p-px-loja'); if (el && el.getBoundingClientRect().top < 0) el.scrollIntoView({ behavior: semMovimento() ? 'auto' : 'smooth', block: 'start' });
}

/* ───────── definição de cada visão ───────── */
const VIS = {
  geral: {
    kpis: [
      { k: 'acervo', n: 'Acervo', ic: 'estante', cor: 'var(--c2)' }, { k: 'leituras', n: 'Leituras concluídas', ic: 'livro', cor: 'var(--c6)' },
      { k: 'fila', n: 'Por ler', ic: 'pilha', cor: 'var(--c4)' }, { k: 'recs', n: 'Recomendações na fila', ic: 'bussola', cor: 'var(--c4)' },
    ],
    valores: c => ({ acervo: K.acervo(c), leituras: K.leituras(c), fila: K.fila(c), recs: K.recs(c) }),
    paineis: () => [pComposicao(), pEixos('geral', 'p-8'), pAtalhoTrilhas('trilhas-inicio', 'p-12'), pLendo('p-6 m-6', 'lendo-geral'), pSugestoes('p-6 m-6', 'sugestoes-geral'), pEvolucao(), pAquisicoes(false, 'p-4 m-6')],
  },
  biblioteca: {
    kpis: [
      { k: 'acervo', n: 'Livros no acervo', ic: 'estante', cor: 'var(--c2)' }, { k: 'leituras', n: 'Leituras concluídas', ic: 'livro', cor: 'var(--c6)' },
      { k: 'fila', n: 'Por ler', ic: 'pilha', cor: 'var(--c4)' }, { k: 'lendo', n: 'Lendo agora', ic: 'livro', cor: 'var(--c3)' },
    ],
    valores: c => ({ acervo: K.acervo(c), leituras: K.leituras(c), fila: K.fila(c), lendo: K.lendo(c) }),
    paineis: () => [pAdqLidos(), pStatus(), pLeituras(), pOrigens(), pEixos('acervo', 'p-7'), pLendo()],
  },
  financas: {
    kpis: [
      { k: 'investido', n: 'Investido', ic: 'carteira', cor: 'var(--c1)' }, { k: 'medio', n: 'Preço médio pago', ic: 'etiqueta', cor: 'var(--c2)' },
      { k: 'cesta', n: 'Cesta de aquisições', ic: 'sacola', cor: 'var(--c1)' }, { k: 'oport', n: 'Abaixo do preço-alvo', ic: 'alvo', cor: 'var(--good)' },
    ],
    valores: c => ({ investido: K.investido(c), medio: K.medio(c), cesta: K.cesta(c), oport: K.oport(c) }),
    paineis: () => [pEvolucao(true), pAquisicoes(true, 'p-4 m-6'), pOrigens(true), pRanking('p-6 m-6'), pCesta('p-12')],
  },
  trilhas: {
    kpis: [
      { k: 'roteiros', n: 'Roteiros', ic: 'rota', cor: 'var(--c2)' }, { k: 'concluidas', n: 'Leituras concluídas', ic: 'livro', cor: 'var(--c6)' },
      { k: 'andamento', n: 'Em andamento', ic: 'pilha', cor: 'var(--c3)' }, { k: 'prontas', n: 'Prontas para começar', ic: 'raio', cor: 'var(--c4)' },
    ],
    valores(c) {
      const ts = c.trilhas;
      return {
        roteiros: { v: ts.length, sub: resumoTiposTrilhas(ts) },
        concluidas: { v: ts.filter(x => progressoTrilha(x) === 'concluida').length, sub: 'todos os livros marcados como lidos' },
        andamento: { v: ts.filter(x => progressoTrilha(x) === 'andamento').length, sub: 'ao menos um livro lido ou em leitura' },
        prontas: { v: ts.filter(prontaParaComecar).length, sub: 'não iniciadas com primeiro livro no acervo' },
      };
    },
    paineis: () => [pTrilhas()],
  },
  recs: {
    kpis: [
      { k: 'recs', n: 'Recomendações na fila', ic: 'bussola', cor: 'var(--c4)' }, { k: 'top', n: 'Prioridades', ic: 'estrela', cor: 'var(--c3)' },
      { k: 'leves', n: 'Leves e curtas', ic: 'raio', cor: 'var(--c6)' }, { k: 'pend', n: 'Pendências', ic: 'info', cor: 'var(--c8)' },
    ],
    valores(c) {
      const fila = c.rec.filter(b => b.leit !== 'lido'), top = fila.filter(b => b._top).length, topDes = c.des.filter(b => b._top).length;
      const leves = fila.filter(b => b._d === 1 && b._e === 1).length, semPt = fila.filter(b => b.tags.includes('sem-pt')).length, verif = fila.filter(b => b.tags.includes('verificar')).length;
      return {
        recs: K.recs(c),
        top: { v: top, cmp: fila.length ? fPct(top / fila.length) + ' da fila' : '', sub: topDes ? `${topDes === 1 ? 'outra 1 já está' : 'outras ' + fInt(topDes) + ' já estão'} na lista de compra` : 'marcadas com #top no catálogo' },
        leves: { v: leves, cmp: fila.length ? fPct(leves / fila.length) + ' da fila' : '', sub: 'leitura leve, até ~250 páginas' },
        pend: { v: semPt + verif, cmp: '', sub: `${fInt(semPt)} sem edição em PT · ${fInt(verif)} a verificar` },
      };
    },
    paineis: () => [pEixos('recs', 'p-7'), pMatriz(), pCompra(), pAtalhoTrilhas(), pTipoRecs(), pTemas(), pSugestoes()],
  },
  desejos: {
    kpis: [
      { k: 'itens', n: 'Itens na lista', ic: 'lista', cor: 'var(--c4)' }, { k: 'cesta', n: 'Custo da cesta hoje', ic: 'sacola', cor: 'var(--c1)' },
      { k: 'oport', n: 'Prontos para comprar', ic: 'alvo', cor: 'var(--good)' }, { k: 'minimo', n: 'Cesta no menor preço', ic: 'queda', cor: 'var(--c2)' },
    ],
    valores(c) {
      const I = c.I, novos = c.des.filter(b => dentro(b.add, I.cur)).length, pr = p => c.des.filter(b => (b.prio || 0) === p).length;
      const comRes = c.des.filter(b => c.px(b).res), min = soma(comRes, b => c.px(b).res.min), hoje = soma(comRes, b => c.px(b).res.fim);
      return {
        itens: { v: c.des.length, tend: c.des.some(b => b.add != null) ? tendAbs(novos, 'neutro') : null, cmp: c.des.some(b => b.add != null) ? `${novos === 1 ? 'incluído' : 'incluídos'} ${I.cmpC}` : '', sub: `${fInt(pr(1))} alta · ${fInt(pr(2))} média · ${fInt(pr(3))} baixa` },
        cesta: K.cesta(c), oport: K.oport(c),
        minimo: comRes.length ? { v: min, fmt: fBRL0, cmp: `menor preço de cada item ${I.tudo ? 'no histórico' : I.rot}`, sub: hoje - min > 0.5 ? `${fBRL0(hoje - min)} abaixo do custo de hoje` : 'igual ao custo de hoje' } : { txt: '—', sub: 'sem cotações no período' },
      };
    },
    paineis: () => [pCesta('p-8', 'cesta-lista'), pPrioridade(), pDistancia(), pLojasBaratas(), pCompra('p-12', 'compra-lista', 6)],
  },
  precos: {
    kpis: [
      { k: 'monit', n: 'Itens acompanhados', ic: 'sino', cor: 'var(--c4)' }, { k: 'oport', n: 'Abaixo do preço-alvo', ic: 'alvo', cor: 'var(--good)' },
      { k: 'queda', n: 'Maior queda', ic: 'queda', cor: 'var(--c2)' }, { k: 'cot', n: 'Cotações registradas', ic: 'etiqueta', cor: 'var(--c1)' },
    ],
    valores(c) {
      const I = c.I, nDes = c.rast.filter(b => b.col === 'desejo').length, lojas = new Set();
      let n = 0, meus = 0, ult = null;
      for (const b of c.rast) for (const f in b.px) { lojas.add(f); for (const p of b.px[f]) { if (p[0] >= c.pxDe && p[0] <= I.ate) { n++; if (p[2]) meus++; } if (p[0] <= I.ate && (ult == null || p[0] > ult)) ult = p[0]; } }
      const quedas = c.rast.map(b => ({ b, r: c.px(b).res })).filter(o => o.r && o.r.var < -0.0005).sort((a, z) => a.r.var - z.r.var), q = quedas[0];
      return {
        monit: c.rast.length ? { v: c.rast.length, cmp: `em ${plural(lojas.size, 'loja', 'lojas')}`, sub: `${fInt(nDes)} da lista · ${fInt(c.rast.length - nDes)} só monitorados` } : { v: 0, sub: 'nenhum livro com cotação' },
        oport: K.oport(c, c.rast),
        queda: q ? { txt: fPct(q.r.var, true), cmp: `${fBRL(q.r.ini)} → ${fBRL(q.r.fim)}`, sub: q.b.t, dica: q.b.t } : { txt: '—', sub: c.rast.length ? 'nenhum item ficou mais barato no período' : 'sem itens acompanhados' },
        cot: { v: n, cmp: I.tudo ? 'em todo o histórico' : I.rot, sub: ult != null ? `${meus ? fInt(meus) + (meus === 1 ? ' sua' : ' suas') : 'nenhuma sua'} · última em ${fDiaMes(ult)}` : 'nenhuma cotação ainda' },
      };
    },
    paineis: () => [pPrecoLoja(), pAlertas(), pVariacao(), pCotacao()],
  },
};
