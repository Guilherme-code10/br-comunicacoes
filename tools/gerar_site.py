"""Gera as páginas públicas do site da BR Comunicações.

Rode na raiz do repositório:  python3 tools/gerar_site.py
Cabeçalho, rodapé e scripts são iguais em todas as páginas.
"""
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
import time
VERSAO = str(int(time.time()))
REELS = re.findall(r'instagram\.com/reel/([A-Za-z0-9_-]+)/', (RAIZ / "tools" / "reels.txt").read_text())

MENU = [("/", "Início"), ("/servicos/", "Serviços"), ("/clientes/", "Clientes"),
        ("/sobre/", "Sobre"), ("/contato/", "Contato")]

def head(titulo, descricao):
    return f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titulo}</title>
<meta name="description" content="{descricao}">
<meta property="og:title" content="{titulo}">
<meta property="og:description" content="{descricao}">
<meta property="og:image" content="/assets/icon-512.png">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" href="/assets/logo-br.svg" type="image/svg+xml">
<link rel="icon" href="/assets/favicon-32.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,500;0,9..144,700;1,9..144,500&family=DM+Sans:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css?v=__V__">
</head>
<body>
'''

def header(ativo):
    itens = "".join(f'<li><a href="{h}"{" aria-current=\"page\"" if h == ativo else ""}>{n}</a></li>' for h, n in MENU)
    return f'''<header>
  <div class="wrap nav">
    <a href="/" class="logo"><img src="/assets/logo-br.svg" alt="" width="36" height="36">BR <span>Comunicações</span></a>
    <button class="menu-btn" aria-label="Abrir menu" aria-expanded="false" aria-controls="menu">☰</button>
    <ul id="menu">{itens}</ul>
    <a class="btn nav-cta" data-zap href="/contato/">Orçamento</a>
  </div>
</header>
'''

FOOTER = '''
<footer>
  <div class="wrap rodape">
    <div><a href="/" class="logo"><img src="/assets/logo-br.svg" alt="" width="32" height="32">BR <span>Comunicações</span></a>
      <p>Conteúdo que conecta. Marcas que vendem.</p></div>
    <nav><a href="/servicos/">Serviços</a><a href="/clientes/">Clientes</a><a href="/sobre/">Sobre</a><a href="/contato/">Contato</a></nav>
    <div class="redes"><a href="https://www.instagram.com/br.comunicacoes/" target="_blank" rel="noopener">Instagram</a><a data-zap href="/contato/">WhatsApp</a><a href="mailto:rafaellavideos1@gmail.com">E-mail</a></div>
  </div>
  <p class="copy">© <span id="ano"></span> BR Comunicações · Todos os direitos reservados</p>
</footer>

<a class="zap" data-zap href="/contato/" aria-label="Falar no WhatsApp">
  <svg viewBox="0 0 32 32"><path d="M16 3C8.8 3 3 8.7 3 15.8c0 2.5.7 4.9 2 7L3 29l6.4-2c2 1.1 4.3 1.7 6.6 1.7 7.2 0 13-5.7 13-12.8S23.2 3 16 3zm0 23.4c-2.1 0-4.1-.6-5.8-1.6l-.4-.2-3.8 1.2 1.2-3.7-.3-.4c-1.2-1.8-1.8-3.8-1.8-5.9C5.1 9.9 10 5.2 16 5.2s10.9 4.7 10.9 10.6S22 26.4 16 26.4zm6-7.9c-.3-.2-1.9-.9-2.2-1-.3-.1-.5-.2-.7.2-.2.3-.8 1-1 1.2-.2.2-.4.2-.7.1-.3-.2-1.4-.5-2.6-1.6-1-.9-1.6-1.9-1.8-2.2-.2-.3 0-.5.1-.7l.5-.6c.2-.2.2-.4.3-.6.1-.2 0-.4 0-.6l-1-2.4c-.3-.6-.5-.5-.7-.5h-.6c-.2 0-.6.1-.9.4-.3.3-1.2 1.1-1.2 2.7s1.2 3.2 1.4 3.4c.2.2 2.4 3.6 5.8 5 .8.3 1.4.5 1.9.7.8.3 1.5.2 2.1.1.6-.1 1.9-.8 2.2-1.5.3-.7.3-1.3.2-1.5-.1-.1-.3-.2-.6-.4z"/></svg>
</a>
<script src="/assets/site.js?v=__V__"></script>
</body>
</html>
'''

ROTA = {"index.html": "/", "servicos.html": "/servicos/", "clientes.html": "/clientes/", "sobre.html": "/sobre/",
        "contato.html": "/contato/", "cliente.html": "/cliente/"}

def pagina(nome, titulo, descricao, corpo):
    rota = ROTA[nome]
    destino = RAIZ / rota.strip("/") / "index.html" if rota != "/" else RAIZ / "index.html"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text((head(titulo, descricao) + header(rota) + "<main>\n" + corpo + "\n</main>\n" + FOOTER).replace("__V__", VERSAO))
    if nome != "index.html":  # endereço antigo .html redireciona para o novo
        (RAIZ / nome).write_text(f'<!DOCTYPE html><meta charset="utf-8"><title>{titulo}</title><meta http-equiv="refresh" content="0; url={rota}"><script>location.replace("{rota}" + location.search)</script><a href="{rota}">{titulo}</a>')

def reels_html(ids):
    return "".join(f'<div class="reel-emb"><blockquote class="instagram-media" data-instgrm-permalink="https://www.instagram.com/reel/{r}/" data-instgrm-version="14"><a href="https://www.instagram.com/reel/{r}/" target="_blank" rel="noopener">Assistir no Instagram</a></blockquote></div>' for r in ids)

CTA = '''
  <section style="padding-top:0">
    <div class="wrap">
      <div class="cta revela">
        <h2>Vamos fazer sua marca crescer?</h2>
        <p>Chama no WhatsApp e conta sobre o seu negócio. A gente monta uma proposta sob medida.</p>
        <a class="btn" data-zap href="/contato/">Falar no WhatsApp</a>
      </div>
    </div>
  </section>'''

SERVICOS = [
    ("📱", "Gestão de redes sociais", "Planejamento mensal, calendário de posts, legendas, stories e acompanhamento de resultados.",
     ["Planejamento e calendário do mês", "Criação de posts, carrosséis e legendas", "Stories estratégicos", "Relatório mensal de resultados"]),
    ("🎬", "Captação e edição de vídeos", "Reels e stories gravados e editados com ritmo, legenda e linguagem que prendem a atenção.",
     ["Roteiro e direção na gravação", "Captação no seu espaço", "Edição com cortes, legendas e trilha", "Formatos para Reels, TikTok e stories"]),
    ("🎨", "Design e identidade visual", "Artes, posts personalizados, identidade visual e materiais gráficos, também como serviço avulso.",
     ["Identidade visual do perfil", "Templates de posts e destaques", "Artes avulsas e materiais impressos", "Ajustes de marca e paleta"]),
    ("✨", "Storymaker", "Cobertura do dia a dia, bastidores e eventos em stories que aproximam a marca do público.",
     ["Cobertura de eventos e bastidores", "Stories em tempo real", "Conteúdo humanizado da equipe", "Caixinhas, enquetes e interação"]),
    ("📈", "Tráfego pago", "Anúncios no Instagram e Facebook para levar mais gente certa até o seu WhatsApp.",
     ["Campanhas para mensagens no WhatsApp", "Público por região e interesse", "Acompanhamento do custo por contato", "Relatório de resultados"]),
    ("💻", "Sites", "Sites rápidos e bonitos que mostram seu trabalho e facilitam o dia a dia do seu negócio.",
     ["Site com a cara da sua marca", "Botão de WhatsApp e agendamento", "Portfólio e serviços", "Funciona bem no celular"]),
]

def cards_servicos(resumido):
    out = []
    for i, (ic, t, d, itens) in enumerate(SERVICOS):
        lista = "" if resumido else "<ul>" + "".join(f"<li>{x}</li>" for x in itens) + "</ul>"
        out.append(f'<div class="servico{" destaque" if i == 0 else ""} revela"><div class="ic">{ic}</div><h3>{t}{" <span class=\"chip novo\">Novo</span>" if t == "Tráfego pago" else ""}</h3><p>{d}</p>{lista}</div>')
    return "".join(out)

# ---------------- Início ----------------
pagina("index.html", "BR Comunicações | Conteúdo que conecta. Marcas que vendem.",
       "Gestão de redes sociais, produção de conteúdo, design, edição de vídeos, sites e tráfego pago.", f'''
  <section class="hero">
    <div class="bolha b1"></div><div class="bolha b2"></div>
    <div class="wrap">
      <div>
        <span class="tag">Social media · Conteúdo · Vídeo</span>
        <h1>Conteúdo que <em>conecta.</em><br>Marcas que <span class="azul">vendem.</span></h1>
        <p>Cuidamos das redes sociais do seu negócio do começo ao fim: estratégia, captação, design, edição de vídeos e postagem, com conteúdo humanizado que transforma seguidores em clientes.</p>
        <div class="acoes">
          <a class="btn" data-zap href="/contato/">Quero crescer nas redes</a>
          <a class="btn claro" href="/clientes/">Ver clientes</a>
        </div>
        <div class="selos">
          <div><strong>+4</strong>anos de experiência</div>
          <div><strong>15</strong>marcas atendidas</div>
          <div><strong>10</strong>segmentos</div>
        </div>
      </div>
      <div class="celulares" aria-hidden="true">
        <div class="cel c1"><div class="tela"><div class="play"></div>Reels &amp; Stories<small>Captação e edição</small></div></div>
        <div class="cel c2"><div class="tela"><div class="play"></div>Feed estratégico<small>Design e identidade</small></div></div>
      </div>
    </div>
  </section>

  <section>
    <div class="wrap">
      <div class="titulo-linha revela"><div class="titulo"><span class="tag">O que fazemos</span><h2>Tudo o que sua marca precisa para aparecer e vender</h2></div><a class="link-seta" href="/servicos/">Ver todos os serviços →</a></div>
      <div class="servicos">{cards_servicos(True)}</div>
    </div>
  </section>

  <section class="escuro">
    <div class="wrap">
      <div class="titulo-linha revela"><div class="titulo"><span class="tag">Clientes</span><h2>Marcas que confiam no nosso trabalho</h2></div><a class="link-seta" href="/clientes/">Ver todos os clientes →</a></div>
      <div class="casos" data-clientes="6"><p class="carregando">Carregando clientes…</p></div>
    </div>
  </section>

  <section data-bloco-resultados class="oculto">
    <div class="wrap">
      <div class="titulo revela vis"><span class="tag">Resultados</span><h2>Números que falam por nós</h2></div>
      <div class="servicos" data-resultados="6"></div>
    </div>
  </section>

  <section>
    <div class="wrap">
      <div class="titulo revela"><span class="tag">Vídeos</span><h2>Alguns dos nossos Reels</h2><p>Captação, roteiro e edição feitos pela nossa equipe. Arraste para ver mais.</p></div>
      <div class="reels" data-reels>{reels_html(REELS)}</div>
    </div>
  </section>

  <section style="padding-top:0">
    <div class="wrap">
      <div class="titulo revela"><span class="tag">Como funciona</span><h2>Simples do primeiro contato ao primeiro post</h2></div>
      <div class="passos">
        <div class="passo revela"><h3>Conversa</h3><p>Entendemos seu negócio, seu público e seus objetivos.</p></div>
        <div class="passo revela"><h3>Estratégia</h3><p>Montamos o plano de conteúdo e o calendário do mês.</p></div>
        <div class="passo revela"><h3>Produção</h3><p>Captação, design e edição. Você aprova antes de postar.</p></div>
        <div class="passo revela"><h3>Resultados</h3><p>Acompanhamos os números e ajustamos para crescer cada mês.</p></div>
      </div>
    </div>
  </section>
{CTA}''')

# ---------------- Serviços ----------------
pagina("servicos.html", "Serviços | BR Comunicações",
       "Gestão de redes sociais, captação e edição de vídeos, design, storymaker, tráfego pago e sites.", f'''
  <section class="topo-pagina">
    <div class="wrap"><span class="tag">Serviços</span><h1>Do planejamento ao post publicado</h1>
      <p>Você escolhe o que precisa: acompanhamento mensal completo ou serviços avulsos. Cada pacote é montado para o momento do seu negócio.</p></div>
  </section>
  <section style="padding-top:0">
    <div class="wrap"><div class="servicos completos">{cards_servicos(False)}</div></div>
  </section>
  <section class="escuro">
    <div class="wrap">
      <div class="titulo revela"><span class="tag">Como funciona</span><h2>Nosso processo</h2></div>
      <div class="passos escuros">
        <div class="passo revela"><h3>Conversa</h3><p>Entendemos seu negócio, seu público e seus objetivos.</p></div>
        <div class="passo revela"><h3>Estratégia</h3><p>Montamos o plano de conteúdo e o calendário do mês.</p></div>
        <div class="passo revela"><h3>Produção</h3><p>Captação, design e edição. Você aprova antes de postar.</p></div>
        <div class="passo revela"><h3>Resultados</h3><p>Relatório mensal com os números e ajustes para crescer.</p></div>
      </div>
    </div>
  </section>
  <section>
    <div class="wrap faq">
      <div class="titulo revela"><span class="tag">Dúvidas</span><h2>Perguntas frequentes</h2></div>
      <details class="revela"><summary>Preciso ter um perfil grande para contratar?</summary><p>Não. Atendemos marcas em todos os estágios, de quem está começando a quem já tem uma base grande de seguidores.</p></details>
      <details class="revela"><summary>Vocês gravam no meu espaço?</summary><p>Sim. A captação pode ser feita no seu espaço, com roteiro e direção para que você fique à vontade na frente da câmera.</p></details>
      <details class="revela"><summary>Posso contratar só um serviço?</summary><p>Pode. Além dos pacotes mensais, fazemos design, edição de vídeos e artes de forma avulsa.</p></details>
      <details class="revela"><summary>Como acompanho os resultados?</summary><p>Todo mês você recebe um relatório com seguidores, alcance, contatos e os destaques do período.</p></details>
      <details class="revela"><summary>Atendem fora de São Paulo?</summary><p>Sim. A gestão das redes funciona a distância; a captação presencial é combinada conforme a região.</p></details>
    </div>
  </section>
{CTA}''')

# ---------------- Clientes ----------------
pagina("clientes.html", "Clientes | BR Comunicações", "Conheça as marcas que confiam na BR Comunicações.", f'''
  <section class="topo-pagina">
    <div class="wrap"><span class="tag">Clientes</span><h1>Marcas que crescem com a gente</h1>
      <p>Estratégias pensadas para cada negócio. Toque em um cliente para ver o trabalho completo.</p>
      <div class="filtros" data-filtros></div></div>
  </section>
  <section style="padding-top:0">
    <div class="wrap"><div class="casos claros" data-clientes="todos"><p class="carregando">Carregando clientes…</p></div></div>
  </section>
  <section data-bloco-resultados class="oculto" style="padding-top:0">
    <div class="wrap">
      <div class="titulo revela vis"><span class="tag">Resultados</span><h2>Números que falam por nós</h2></div>
      <div class="servicos" data-resultados="12"></div>
    </div>
  </section>
{CTA}''')

# ---------------- Cliente ----------------
pagina("cliente.html", "Cliente | BR Comunicações", "Trabalho da BR Comunicações para este cliente.", f'''
  <div data-cliente>
    <section class="topo-pagina"><div class="wrap"><p class="carregando">Carregando…</p></div></section>
  </div>
{CTA}''')

# ---------------- Sobre ----------------
pagina("sobre.html", "Sobre | BR Comunicações", "Conheça a BR Comunicações e a Rafaella Lima.", f'''
  <section class="topo-pagina">
    <div class="wrap"><span class="tag">Sobre</span><h1>Comunicação feita com olhar humano</h1></div>
  </section>
  <section style="padding-top:0">
    <div class="wrap sobre">
      <div class="foto revela"><img src="/assets/rafaella.jpg" alt="Rafaella Lima, fundadora da BR Comunicações"><small><strong>Rafaella Lima</strong><br>Fundadora · social media, storymaker e designer</small></div>
      <div class="revela">
        <h2 style="font-size:clamp(1.8rem,3.5vw,2.6rem)">Da paixão por comunicação a uma agência</h2>
        <p>A BR Comunicações nasceu da paixão da Rafaella Lima por comunicação e criatividade. Ela começou cedo e hoje soma mais de 4 anos como designer, filmmaker e social media, cuidando de páginas de forma estratégica, da identidade visual ao planejamento e à produção de conteúdo.</p>
        <p>Estudante de Publicidade e Propaganda, a Rafaella une o olhar criativo ao estratégico para fortalecer marcas, atrair clientes e impulsionar vendas.</p>
        <p>Hoje a BR cuida de marcas de saúde, beleza, moda, esportes, educação, coworking e muitos outros segmentos.</p>
      </div>
    </div>
  </section>
  <section class="escuro">
    <div class="wrap">
      <div class="titulo revela"><span class="tag">No que acreditamos</span><h2>Nossos valores</h2></div>
      <div class="passos escuros sem-numero">
        <div class="passo revela"><h3>💗 Conteúdo humanizado</h3><p>Pessoas se conectam com pessoas. Mostramos quem está por trás da marca.</p></div>
        <div class="passo revela"><h3>🎯 Estratégia</h3><p>Cada post tem um objetivo: alcance, autoridade ou venda.</p></div>
        <div class="passo revela"><h3>📊 Resultado</h3><p>Acompanhamos os números todo mês e ajustamos o caminho.</p></div>
        <div class="passo revela"><h3>🤝 Proximidade</h3><p>Atendimento próximo e direto, sem burocracia.</p></div>
      </div>
    </div>
  </section>
  <section>
    <div class="wrap">
      <div class="titulo revela"><span class="tag">Segmentos</span><h2>Experiência em vários nichos</h2></div>
      <div class="segmentos revela"><span>Saúde</span><span>Esportes</span><span>Beleza</span><span>Moda</span><span>Coworking</span><span>Empresas</span><span>Igrejas</span><span>Educação</span><span>Personalizados</span><span>Bebês</span><span>Clipes</span></div>
    </div>
  </section>
{CTA}''')

# ---------------- Contato ----------------
pagina("contato.html", "Contato | BR Comunicações", "Fale com a BR Comunicações pelo WhatsApp, Instagram ou e-mail.", '''
  <section class="topo-pagina">
    <div class="wrap"><span class="tag">Contato</span><h1>Vamos conversar?</h1><p>Conta um pouco sobre o seu negócio e a gente responde rapidinho pelo WhatsApp.</p></div>
  </section>
  <section style="padding-top:0">
    <div class="wrap contato">
      <form class="form-contato revela" id="form-contato">
        <label for="c-nome">Seu nome</label><input id="c-nome" required autocomplete="name">
        <label for="c-negocio">Nome do negócio</label><input id="c-negocio">
        <label for="c-insta">Instagram do negócio</label><input id="c-insta" placeholder="@seunegocio">
        <label for="c-servico">O que você procura?</label>
        <select id="c-servico"><option>Gestão de redes sociais</option><option>Captação e edição de vídeos</option><option>Design e identidade visual</option><option>Storymaker</option><option>Tráfego pago</option><option>Site</option><option>Ainda não sei</option></select>
        <label for="c-msg">Mensagem</label><textarea id="c-msg" rows="3" placeholder="Conte um pouco sobre o que você precisa"></textarea>
        <button class="btn">Enviar pelo WhatsApp</button>
      </form>
      <div class="canais revela">
        <a class="canal" data-zap href="#"><strong>WhatsApp</strong><span>Resposta rápida</span></a>
        <a class="canal" href="https://www.instagram.com/br.comunicacoes/" target="_blank" rel="noopener"><strong>Instagram</strong><span>@br.comunicacoes</span></a>
        <a class="canal" href="mailto:rafaellavideos1@gmail.com"><strong>E-mail</strong><span>rafaellavideos1@gmail.com</span></a>
      </div>
    </div>
  </section>''')

print("ok")
