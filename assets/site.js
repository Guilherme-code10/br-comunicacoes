// Site público da BR Comunicações
(() => {
  const WHATSAPP = "5511966169498";
  const SB_URL = "https://qphtqrphpgvuwysxpmqz.supabase.co/rest/v1/rpc/";
  const SB_KEY = "sb_publishable_hhjzvYfP0Kb3sE-juy4q4Q_8VHY1GC6";
  const zap = (msg = "Oi! Vi o site da BR Comunicações e quero saber mais sobre os serviços.") =>
    `https://wa.me/${WHATSAPP}?text=${encodeURIComponent(msg)}`;
  const esc = v => String(v ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const fmt = n => Number(n).toLocaleString("pt-BR");
  const mesBR = d => new Date(d + "T12:00").toLocaleDateString("pt-BR", { month: "long", year: "numeric" });
  const iniciais = n => n.replace(/^(Espaço|Studio)\s+/i, "").split(/\s+/).slice(0, 2).map(p => p[0]).join("").toUpperCase();
  const CORES = [["#ffc2dc", "#8a1048"], ["#bff3f5", "#1d6b70"], ["#ffe1a8", "#7a4b00"], ["#d9d2ff", "#3b2a8f"], ["#d6f5d6", "#2b6b2b"]];
  const cor = n => CORES[[...n].reduce((s, c) => s + c.charCodeAt(0), 0) % CORES.length];
  const reelId = u => (String(u).match(/instagram\.com\/(?:reel|p)\/([A-Za-z0-9_-]+)/) || [])[1];

  // links de WhatsApp, menu, ano
  document.querySelectorAll("[data-zap]").forEach(a => { a.href = zap(); a.target = "_blank"; a.rel = "noopener"; });
  const ano = document.getElementById("ano"); if (ano) ano.textContent = new Date().getFullYear();
  const btn = document.querySelector(".menu-btn"), menu = document.getElementById("menu");
  if (btn) btn.onclick = () => { const aberto = menu.classList.toggle("aberto"); btn.setAttribute("aria-expanded", aberto); };

  // animação ao rolar
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add("vis"); io.unobserve(e.target); } }), { threshold: .12 });
  const revelar = (root = document) => root.querySelectorAll(".revela:not(.vis)").forEach(el => io.observe(el));
  revelar();

  // Reels do Instagram (carrega o script do Instagram só quando precisa)
  let instaCarregado = false;
  function carregarReels() {
    if (!document.querySelector(".instagram-media")) return;
    if (instaCarregado) { window.instgrm?.Embeds.process(); return; }
    instaCarregado = true;
    const s = document.createElement("script"); s.async = true; s.src = "https://www.instagram.com/embed.js"; document.body.append(s);
  }
  const reels = document.querySelector("[data-reels]");
  if (reels) new IntersectionObserver((es, o) => { if (es[0].isIntersecting) { o.disconnect(); carregarReels(); } }, { rootMargin: "400px" }).observe(reels);

  const rpc = nome => fetch(SB_URL + nome, { method: "POST", headers: { apikey: SB_KEY, "Content-Type": "application/json" }, body: "{}" })
    .then(r => r.ok ? r.json() : []).catch(() => []);
  const precisaDados = document.querySelector("[data-clientes],[data-resultados],[data-cliente]");
  const dados = precisaDados ? Promise.all([rpc("site_clientes"), rpc("vitrine")]) : null;

  const cartaoCliente = c => {
    const [bg, fg] = cor(c.nome);
    return `<a class="caso revela" href="cliente.html?c=${c.id}">
      <div class="topo"><div class="avatar" style="background:${bg};color:${fg}">${esc(iniciais(c.nome))}</div><div><h3>${esc(c.nome)}</h3><div class="seg">${esc(c.segmento || "")}</div></div></div>
      ${c.descricao ? `<p>${esc(c.descricao)}</p>` : ""}
      <div class="chips">${(c.servicos || []).slice(0, 3).map(s => `<span class="chip">${esc(s)}</span>`).join("")}</div>
      <span class="ver">Ver trabalho →</span></a>`;
  };
  const cartaoResultado = r => {
    const nums = [["seguidores", r.seguidores], ["de alcance", r.alcance], ["mensagens", r.mensagens]].filter(([, v]) => v != null);
    return `<a class="servico revela resultado" href="cliente.html?c=${r.cliente_id}"><h3>${esc(r.nome)}</h3><p>${esc(r.segmento || "")} · ${mesBR(r.mes)}</p>
      ${nums.map(([l, v]) => `<div class="res"><div class="res-num">${fmt(v)}</div><small>${l}</small></div>`).join("")}
      ${r.destaque ? `<p class="dest">${esc(r.destaque)}</p>` : ""}</a>`;
  };

  if (dados) dados.then(([clientes, resultados]) => {
    // listas de clientes
    document.querySelectorAll("[data-clientes]").forEach(box => {
      const lim = box.dataset.clientes === "todos" ? Infinity : +box.dataset.clientes;
      if (!clientes.length) { box.innerHTML = '<p class="carregando">Em breve.</p>'; return; }
      const desenhar = seg => {
        const lista = clientes.filter(c => !seg || c.segmento === seg).slice(0, lim);
        box.innerHTML = lista.map(cartaoCliente).join(""); revelar(box);
      };
      desenhar();
      const filtros = document.querySelector("[data-filtros]");
      if (filtros && box.dataset.clientes === "todos") {
        const segs = [...new Set(clientes.map(c => c.segmento).filter(Boolean))].sort();
        if (segs.length > 1) {
          filtros.innerHTML = `<button class="filtro ativo" data-seg="">Todos</button>` + segs.map(s => `<button class="filtro" data-seg="${esc(s)}">${esc(s)}</button>`).join("");
          filtros.querySelectorAll("button").forEach(b => b.onclick = () => {
            filtros.querySelectorAll("button").forEach(x => x.classList.toggle("ativo", x === b));
            desenhar(b.dataset.seg);
          });
        }
      }
    });
    // resultados em destaque (o mais recente de cada cliente)
    document.querySelectorAll("[data-resultados]").forEach(box => {
      const vistos = new Set();
      const lista = resultados.filter(r => !vistos.has(r.cliente_id) && vistos.add(r.cliente_id)).slice(0, +box.dataset.resultados);
      if (!lista.length) return;
      box.innerHTML = lista.map(cartaoResultado).join("");
      box.closest("[data-bloco-resultados]")?.classList.remove("oculto"); revelar(box);
    });
    // página de um cliente
    const alvo = document.querySelector("[data-cliente]");
    if (alvo) {
      const id = new URLSearchParams(location.search).get("c");
      const c = clientes.find(x => x.id === id);
      if (!c) { alvo.innerHTML = '<section class="topo-pagina"><div class="wrap"><h1>Cliente não encontrado</h1><p><a class="link-seta" href="clientes.html">← Ver todos os clientes</a></p></div></section>'; return; }
      document.title = `${c.nome} | BR Comunicações`;
      const [bg, fg] = cor(c.nome);
      const hist = resultados.filter(r => r.cliente_id === c.id).sort((a, b) => a.mes.localeCompare(b.mes));
      const ult = hist[hist.length - 1], prim = hist[0];
      const cresc = (campo, rot) => {
        if (!ult || ult[campo] == null) return "";
        const base = hist.length > 1 && prim[campo] ? Math.round((ult[campo] - prim[campo]) / prim[campo] * 100) : null;
        return `<div class="num-cli"><strong>${fmt(ult[campo])}</strong><small>${rot}</small>${base != null ? `<span class="var ${base >= 0 ? "sobe" : "desce"}">${base >= 0 ? "▲ +" : "▼ "}${base}% desde ${mesBR(prim.mes)}</span>` : ""}</div>`;
      };
      const ids = (c.reels || []).map(reelId).filter(Boolean);
      alvo.innerHTML = `
        <section class="topo-pagina cliente-topo">
          <div class="wrap">
            <a class="link-seta volta" href="clientes.html">← Todos os clientes</a>
            <div class="cli-cab"><div class="avatar grande" style="background:${bg};color:${fg}">${esc(iniciais(c.nome))}</div>
              <div><span class="tag">${esc(c.segmento || "Cliente")}</span><h1>${esc(c.nome)}</h1>
              ${c.instagram ? `<a class="link-seta" href="https://www.instagram.com/${esc(c.instagram)}/" target="_blank" rel="noopener">@${esc(c.instagram)} no Instagram →</a>` : ""}</div></div>
            ${c.descricao ? `<p class="cli-desc">${esc(c.descricao)}</p>` : ""}
            ${(c.servicos || []).length ? `<div class="chips claros">${c.servicos.map(s => `<span class="chip">${esc(s)}</span>`).join("")}</div>` : ""}
          </div>
        </section>
        ${ult ? `<section style="padding-top:0"><div class="wrap"><div class="titulo"><span class="tag">Resultados</span><h2>Números de ${mesBR(ult.mes)}</h2></div>
          <div class="nums-cli">${cresc("seguidores", "seguidores")}${cresc("alcance", "de alcance")}${cresc("mensagens", "mensagens")}</div>
          ${ult.destaque ? `<div class="destaque-cli">✨ ${esc(ult.destaque)}</div>` : ""}</div></section>` : ""}
        ${ids.length ? `<section style="padding-top:0"><div class="wrap"><div class="titulo"><span class="tag">Vídeos</span><h2>Reels que fizemos</h2></div>
          <div class="reels">${ids.map(r => `<div class="reel-emb"><blockquote class="instagram-media" data-instgrm-permalink="https://www.instagram.com/reel/${r}/" data-instgrm-version="14"><a href="https://www.instagram.com/reel/${r}/" target="_blank" rel="noopener">Assistir no Instagram</a></blockquote></div>`).join("")}</div></div></section>` : ""}`;
      revelar(alvo); carregarReels();
    }
  });

  // formulário de contato -> WhatsApp
  const form = document.getElementById("form-contato");
  if (form) form.onsubmit = e => {
    e.preventDefault();
    const v = id => document.getElementById(id).value.trim();
    const msg = [`Oi! Vim pelo site da BR Comunicações.`, `Nome: ${v("c-nome")}`, v("c-negocio") && `Negócio: ${v("c-negocio")}`, v("c-insta") && `Instagram: ${v("c-insta")}`, `Procuro: ${v("c-servico")}`, v("c-msg") && `Mensagem: ${v("c-msg")}`].filter(Boolean).join("\n");
    window.open(zap(msg), "_blank", "noopener");
  };
})();
