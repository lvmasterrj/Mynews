"""Gera as páginas estáticas de um perfil:

  index.html   página de notícias do dia, com player do episódio e os últimos dias
  status.html  como foi a criação de cada episódio (feeds, modelos, erros)

Só usa a biblioteca padrão. Todo texto que vem de fora (títulos, nomes de fonte, erros)
é escapado, e só links http/https viram link clicável.
"""
from __future__ import annotations

import html
from datetime import datetime
from pathlib import Path
from urllib.parse import quote, urlsplit
from zoneinfo import ZoneInfo

TZ = ZoneInfo("America/Sao_Paulo")
DIAS_CURTOS = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
EMOJI_TEMPO = {0: "☀️", 1: "🌤️", 2: "⛅", 3: "☁️", 45: "🌫️", 48: "🌫️", 51: "🌦️", 53: "🌦️", 55: "🌦️",
               56: "🌧️", 57: "🌧️", 61: "🌧️", 63: "🌧️", 65: "🌧️", 66: "🌧️", 67: "🌧️", 71: "❄️",
               73: "❄️", 75: "❄️", 77: "❄️", 80: "🌦️", 81: "🌧️", 82: "⛈️", 85: "❄️", 86: "❄️",
               95: "⛈️", 96: "⛈️", 99: "⛈️"}

CSS = """
:root{--bg:#f4f6f8;--card:#fff;--tx:#14181c;--mut:#59636d;--bd:#dfe4e9;--ac:#0b62c4;
--ok:#1a9d4b;--warn:#d99a00;--bad:#d1342f;--off:#9aa4ad}
@media (prefers-color-scheme:dark){:root{--bg:#0d1013;--card:#161a1f;--tx:#e8ecef;--mut:#96a1ab;
--bd:#272d34;--ac:#6db3ff;--ok:#3ec46d;--warn:#f0b429;--bad:#ff6b66;--off:#6b757e}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--tx);font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
.wrap{max-width:760px;margin:0 auto;padding:16px}
.wrap.largo{max-width:1240px}
h1{font-size:1.45rem;margin:.2rem 0 .1rem}
h2{font-size:1.05rem;margin:0}
.sub{color:var(--mut);margin:0 0 14px;font-size:.92rem}
.card{background:var(--card);border:1px solid var(--bd);border-radius:12px;padding:14px;margin:0 0 14px}
audio{width:100%;margin:8px 0 2px}
select{width:100%;padding:9px 10px;border-radius:8px;border:1px solid var(--bd);background:var(--card);
color:var(--tx);font:inherit}
.clima{display:grid;grid-template-columns:repeat(auto-fit,minmax(110px,1fr));gap:8px}
.clima div{border:1px solid var(--bd);border-radius:10px;padding:8px;text-align:center;font-size:.9rem}
.clima .e{font-size:1.6rem;line-height:1.2}.clima b{display:block}
details.tema{padding:0}
details.tema>summary{cursor:pointer;padding:12px 14px;list-style:none;display:flex;gap:8px;align-items:center}
details.tema>summary::-webkit-details-marker{display:none}
details.tema>summary::after{content:"▾";margin-left:auto;color:var(--mut)}
details.tema[open]>summary::after{content:"▴"}
.n{color:var(--mut);font-weight:400;font-size:.85rem;white-space:nowrap}
details.tema>summary h2{min-width:0}
.temas{display:grid;grid-template-columns:minmax(0,1fr);gap:14px;align-items:start}
.temas>.card{margin:0}
ul.mat{list-style:none;margin:0;padding:0 14px 8px}
ul.mat li{padding:10px 0;border-top:1px solid var(--bd)}
ul.mat li:first-child{border-top:0;padding-top:2px}
ul.mat a.tt{color:var(--ac);text-decoration:none;font-weight:600;overflow-wrap:anywhere}
ul.mat a.tt:hover{text-decoration:underline}
.trad{color:var(--ac);text-decoration:none;font-weight:600;white-space:nowrap}
.trad:hover{text-decoration:underline}
li.row{display:flex;gap:12px;align-items:flex-start;justify-content:space-between}
li.row .tx{min-width:0;flex:1}
.thumb{display:block;flex:none;overflow:hidden;border-radius:8px;background:var(--bd)}
.thumb img{display:block;width:100%;height:100%;object-fit:cover}
li.row .thumb{width:96px;aspect-ratio:4/3}
li.lead .thumb{width:100%;aspect-ratio:16/9;margin-bottom:8px}
li.lead a.tt{font-size:1.1rem;line-height:1.3}
@media (min-width:640px){li.row .thumb{width:112px}}
@media (min-width:900px){.temas{grid-template-columns:repeat(2,minmax(0,1fr))}li.lead .thumb{aspect-ratio:21/9}}
@media (min-width:1500px){.wrap.largo{max-width:1480px}.temas{grid-template-columns:repeat(3,minmax(0,1fr))}}
.meta{display:block;color:var(--mut);font-size:.83rem}
footer{color:var(--mut);font-size:.85rem;margin:22px 0 8px}
footer a{color:var(--ac)}
footer p{margin:.35rem 0}
.dot{display:inline-block;width:.8em;height:.8em;border-radius:50%;background:var(--off);margin-right:.4em;
vertical-align:baseline;flex:none}
.dot.ok{background:var(--ok)}.dot.warn{background:var(--warn)}.dot.bad{background:var(--bad)}
.legenda span{margin-right:14px;white-space:nowrap;font-size:.88rem}
details.exec>summary{cursor:pointer;padding:12px 14px;font-weight:600}
.exec .corpo{padding:0 14px 14px}
.kv{display:grid;grid-template-columns:auto 1fr;gap:2px 12px;margin:6px 0 12px;font-size:.92rem}
.kv dt{color:var(--mut)}.kv dd{margin:0}
.tm{border-top:1px solid var(--bd);padding:10px 0}
.tm h3{font-size:.98rem;margin:0 0 4px}
.fd{font-size:.86rem;margin:3px 0 3px 1.2em;word-break:break-word}
.fd small{color:var(--mut)}
.ocor{background:rgba(217,154,0,.12);border:1px solid var(--warn);border-radius:8px;padding:8px 12px 8px 30px;margin:0;font-size:.86rem}
.ocor li{margin:3px 0;word-break:break-word}
.ruim{border-color:var(--bad);background:rgba(209,52,47,.1)}
"""


def esc(x) -> str:
    return html.escape(str(x if x is not None else ""), quote=True)


def link_seguro(url) -> str:
    u = str(url or "").strip()
    return u if u.lower().startswith(("http://", "https://")) else ""


def img_segura(url) -> str:
    """Só imagens https entram na página (http seria bloqueado pelo navegador numa página https)."""
    u = str(url or "").strip()
    return u if u.lower().startswith("https://") and len(u) <= 600 else ""


def fmt_dt(iso, so_hora: bool = False) -> str:
    try:
        d = datetime.fromisoformat(str(iso))
    except ValueError:
        return ""
    if d.tzinfo:
        d = d.astimezone(TZ)
    return d.strftime("%H:%M" if so_hora else "%d/%m %H:%M")


def fmt_dur(seg) -> str:
    seg = int(seg or 0)
    return f"{seg // 60} min {seg % 60:02d} s" if seg >= 60 else f"{seg} s"


def dot(cor: str, texto: str = "") -> str:
    rotulo = {"ok": "ok", "warn": "atenção", "bad": "falhou", "off": "fora do ar hoje"}.get(cor, cor)
    t = f"{esc(texto)}" if texto else ""
    return f'<span class="dot {cor}" role="img" aria-label="{rotulo}"></span>{t}'


def _cabeca(titulo: str, descricao: str = "", largo: bool = False) -> str:
    return ('<!doctype html>\n<html lang="pt-BR">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            '<meta name="robots" content="noindex, nofollow">\n'
            '<meta name="color-scheme" content="light dark">\n'
            f"<title>{esc(titulo)}</title>\n"
            f'<meta name="description" content="{esc(descricao)}">\n'
            f"<style>{CSS}</style>\n</head>\n<body>\n<div class=\"wrap{' largo' if largo else ''}\">\n")


RODAPE_FIM = "</div>\n</body>\n</html>\n"


# ------------------------------------------------------------- página de notícias

def _clima(prev: dict | None) -> str:
    if not prev:
        return ""
    d = prev["daily"]
    cards = []
    for i, dia in enumerate(d["time"]):
        dt = datetime.strptime(dia, "%Y-%m-%d")
        rot = "Hoje" if i == 0 else "Amanhã" if i == 1 else f"{DIAS_CURTOS[dt.weekday()]} {dt:%d/%m}"
        prob = d["precipitation_probability_max"][i]
        chuva = f"chuva {round(prob)}%" if prob is not None else ""
        cards.append(f'<div><b>{esc(rot)}</b><span class="e">{EMOJI_TEMPO.get(int(d["weather_code"][i]), "🌡️")}</span>'
                     f'{round(d["temperature_2m_min"][i])}° / {round(d["temperature_2m_max"][i])}°'
                     f'<span class="meta">{esc(chuva)}</span></div>')
    return (f'<div class="card"><h2>Previsão do tempo · {esc(prev.get("cidade", ""))}</h2>'
            f'<div class="clima" style="margin-top:10px">{"".join(cards)}</div></div>')


def _imagem(url: str, href: str) -> str:
    return (f'<a class="thumb" href="{esc(href)}" target="_blank" rel="noopener noreferrer" tabindex="-1" aria-hidden="true">'
            f'<img src="{esc(url)}" alt="" loading="lazy" decoding="async" referrerpolicy="no-referrer"></a>')


def url_traducao(href: str) -> str:
    return "https://translate.google.com/translate?sl=auto&tl=pt&u=" + quote(href, safe="")


def _materia(i: dict, destaque: bool) -> str:
    href = link_seguro(i.get("link"))
    titulo = esc(i.get("titulo", ""))
    a = (f'<a class="tt" href="{esc(href)}" target="_blank" rel="noopener noreferrer">{titulo}</a>'
         if href else f"<b>{titulo}</b>")
    trad = (f'<a class="trad" href="{esc(url_traducao(href))}" target="_blank" rel="noopener noreferrer" '
            f'title="Abrir a matéria traduzida para o português (Google Tradutor)">🌐 traduzir</a>'
            if i.get("trad") and href else "")
    tambem = i.get("tambem") or []
    tambem_txt = ("também em " + esc(", ".join(str(x) for x in tambem[:3]))) if tambem else ""
    meta = " · ".join(x for x in (esc(i.get("fonte", "")), fmt_dt(i.get("dt")), tambem_txt, trad) if x)
    texto = f'<div class="tx">{a}<span class="meta">{meta}</span></div>'
    img = img_segura(i.get("img"))
    foto = _imagem(img, href) if img and href else ""
    if destaque and foto:
        return f'<li class="lead">{foto}{texto}</li>'
    return f'<li class="row">{texto}{foto}</li>'


def _temas(temas: list[dict]) -> str:
    saida = []
    for t in temas:
        materias = list(t.get("itens", []))
        # a primeira matéria que tem imagem vira a manchete do tema (aparece no topo, em tamanho maior)
        for n, i in enumerate(materias):
            if img_segura(i.get("img")) and link_seguro(i.get("link")):
                materias.insert(0, materias.pop(n))
                break
        itens = [_materia(i, destaque=(n == 0)) for n, i in enumerate(materias)]
        saida.append(f'<details class="card tema" open><summary><h2>{esc(t["nome"])}</h2>'
                     f'<span class="n">{len(itens)} {"matéria" if len(itens) == 1 else "matérias"}</span></summary>'
                     f'<ul class="mat">{"".join(itens)}</ul></details>')
    return f'<div class="temas">{"".join(saida)}</div>' if saida else ""


def gerar_index(cfg: dict, estado: dict, pasta: Path) -> bool:
    eps = sorted(estado.get("episodios", []), key=lambda e: e["data_iso"], reverse=True)
    if not eps:
        return False
    opcoes, dias = [], []
    for n, ep in enumerate(eps):
        did = "d" + ep["data_iso"][:10].replace("-", "")
        opcoes.append(f'<option value="{did}"{" selected" if n == 0 else ""}>{esc(ep["titulo"])}</option>')
        oculto = "" if n == 0 else " hidden"
        corpo = _clima(ep.get("previsao")) + _temas(ep.get("temas", []))
        if not ep.get("temas"):
            corpo += '<div class="card"><p class="sub">Este episódio não guardou a lista de matérias.</p></div>'
        dias.append(f'<section class="dia" id="{did}" data-mp3="{esc(ep["arquivo"])}"{oculto}>{corpo}</section>')
    ult = eps[0]
    titulo = cfg["titulo_podcast"]
    saida = _cabeca(titulo, f"Resumo diário de notícias de {cfg['nome']}", largo=True)
    saida += (f"<h1>{esc(titulo)}</h1>\n"
              f'<p class="sub">Atualizado em {esc(fmt_dt(ult["data_iso"]))} · episódio de {esc(fmt_dur(ult["segundos"]))}</p>\n'
              f'<div class="card"><h2>Ouvir o episódio</h2>'
              f'<audio id="player" controls preload="none" src="{esc(ult["arquivo"])}"></audio>'
              f'<select id="dia" aria-label="Escolher o dia" style="margin-top:8px">{"".join(opcoes)}</select></div>\n')
    saida += "\n".join(dias)
    saida += ('\n<footer>'
              '<p>Resumo gerado por inteligência artificial a partir de matérias de terceiros. Os textos '
              'pertencem às fontes: use os links para ler a matéria original.</p>'
              '<p><a href="status.html">Como foi a criação do episódio de hoje</a> · '
              '<a href="feed.xml">Feed do podcast</a></p></footer>\n'
              "<script>(function(){var s=document.getElementById('dia'),a=document.getElementById('player');"
              "if(!s)return;s.addEventListener('change',function(){var id=s.value;"
              "document.querySelectorAll('.dia').forEach(function(d){d.hidden=d.id!==id});"
              "var m=document.getElementById(id).getAttribute('data-mp3');"
              "if(a.getAttribute('src')!==m){a.pause();a.setAttribute('src',m);a.load();}});})();"
              "document.querySelectorAll('.thumb img').forEach(function(i){var f=function(){var b=i.closest('.thumb');if(b)b.remove()};"
              "i.addEventListener('error',f);if(i.complete&&i.currentSrc&&i.naturalWidth===0)f();});</script>\n")
    saida += RODAPE_FIM
    (pasta / "index.html").write_text(saida, encoding="utf-8")
    return True


# ----------------------------------------------------------------- página de status

def _cor_feed(f: dict) -> str:
    if f.get("estado") == "falha":
        return "bad"
    return "ok" if f.get("usadas", 0) > 0 else "warn"


def _texto_feed(f: dict) -> str:
    if f.get("estado") == "falha":
        return f"não respondeu: {f.get('erro', '')}"
    if f.get("estado") == "vazio":
        return "respondeu, mas o feed veio vazio"
    return (f"{f.get('entradas', 0)} itens no feed, {f.get('novas', 0)} novos e válidos, "
            f"{f.get('usadas', 0)} usados no episódio")


def _cor_tema(t: dict) -> str:
    if t.get("estado") == "fora":
        return "off"
    feeds = t.get("feeds", [])
    if t.get("estado") == "falhou" or (feeds and all(f.get("estado") == "falha" for f in feeds)):
        return "bad"
    if t.get("estado") == "sem_materias" or any(f.get("estado") == "falha" for f in feeds):
        return "warn"
    return "ok"


def _cor_execucao(ex: dict) -> str:
    rel = ex.get("relatorio", {})
    if ex.get("resultado") == "falhou":
        return "bad"
    cores = [_cor_tema(t) for t in rel.get("temas", [])]
    if rel.get("previsao", {}).get("estado") == "falhou":
        cores.append("warn")
    if "bad" in cores or "warn" in cores or rel.get("ocorrencias"):
        return "warn"
    return "ok"


def _execucao(ex: dict, aberto: bool) -> str:
    rel = ex.get("relatorio", {})
    cor = _cor_execucao(ex)
    resultado = {"publicado": "episódio publicado", "falhou": "FALHOU",
                 "teste_pagina": "TESTE da página (sem Gemini e sem voz)"}.get(ex.get("resultado"), ex.get("resultado", ""))
    kv = [("Início", fmt_dt(rel.get("inicio"))), ("Duração da geração", fmt_dur(rel.get("duracao_execucao_s")))]
    if ex.get("resultado") == "publicado":
        kv += [("Áudio", fmt_dur(rel.get("segundos_audio"))),
               ("Roteiro", f"{rel.get('palavras', 0)} palavras (mínimo exigido: {rel.get('palavras_minimo', 0)})")]
    modelos = rel.get("modelos") or {}
    if modelos:
        kv.append(("Modelos do Gemini", ", ".join(f"{m} ({n}x)" for m, n in modelos.items())))
    if ex.get("resultado") != "teste_pagina":
        kv.append(("Chamadas ao Gemini", f"{rel.get('chamadas_gemini', 0)} com sucesso · "
                                         f"{rel.get('congestionado', 0)} recusas por congestionamento ou limite"))
    prev = rel.get("previsao")
    if prev:
        kv.append(("Previsão do tempo", "ok" if prev.get("estado") == "ok" else f"indisponível ({prev.get('erro', '')})"))
    kv_html = "".join(f"<dt>{esc(k)}</dt><dd>{esc(v)}</dd>" for k, v in kv)
    msg = ""
    if ex.get("mensagem") and ex.get("resultado") == "teste_pagina":
        msg = f'<div class="ocor"><b>Teste:</b> {esc(ex["mensagem"])}</div>'
    elif ex.get("mensagem"):
        msg = f'<div class="ocor ruim"><b>Erro:</b> {esc(ex["mensagem"])}</div>'
    temas = []
    for t in rel.get("temas", []):
        c = _cor_tema(t)
        if t.get("estado") == "fora":
            detalhe = "fora do ar hoje (rodízio por dia da semana)"
            feeds_html = ""
        else:
            detalhe = {"ok": f"{t.get('materias', 0)} matérias usadas, ~{t.get('palavras', 0)} palavras",
                       "sem_materias": "nenhuma matéria nova encontrada",
                       "falhou": "o Gemini não conseguiu escrever este tema"}.get(t.get("estado"), "")
            feeds_html = "".join(
                f'<div class="fd">{dot(_cor_feed(f))}{esc(f.get("fonte") or urlsplit(f["url"]).netloc)} '
                f'<small>· {esc(_texto_feed(f))}<br>{esc(f["url"])}</small></div>' for f in t.get("feeds", []))
        temas.append(f'<div class="tm"><h3>{dot(c)}{esc(t["nome"])} <span class="n">· {esc(detalhe)}</span></h3>{feeds_html}</div>')
    ocor = ""
    if rel.get("ocorrencias"):
        ocor = ('<h3 style="margin:14px 0 6px;font-size:.98rem">Avisos e erros registrados</h3>'
                '<ul class="ocor">' + "".join(f"<li>{esc(o)}</li>" for o in rel["ocorrencias"]) + "</ul>")
    return (f'<details class="card exec"{" open" if aberto else ""}><summary>{dot(cor)}'
            f'{esc(fmt_dt(rel.get("inicio")))} · {esc(resultado)}</summary><div class="corpo">'
            f'{msg}<dl class="kv">{kv_html}</dl>{"".join(temas)}{ocor}</div></details>')


def gerar_status(cfg: dict, estado: dict, pasta: Path) -> bool:
    execs = list(reversed(estado.get("execucoes", [])))[:10]
    if not execs:
        return False
    saida = _cabeca(f"Como foi a criação · {cfg['titulo_podcast']}", "Relatório da geração do podcast")
    saida += ("<h1>Como foi a criação do podcast</h1>\n"
              '<p class="sub">Relatório de cada execução: fontes que responderam, temas, modelos e erros.</p>\n'
              '<div class="card legenda">'
              f'<span>{dot("ok")}funcionou</span><span>{dot("warn")}atenção / sem novidades</span>'
              f'<span>{dot("bad")}falhou</span><span>{dot("off")}fora do ar hoje</span></div>\n')
    saida += "\n".join(_execucao(ex, n == 0) for n, ex in enumerate(execs))
    saida += ('\n<footer><p><a href="index.html">Voltar para as notícias</a></p></footer>\n' + RODAPE_FIM)
    (pasta / "status.html").write_text(saida, encoding="utf-8")
    return True


def gerar(cfg: dict, estado: dict, pasta: Path) -> None:
    pasta.mkdir(parents=True, exist_ok=True)
    gerar_index(cfg, estado, pasta)
    gerar_status(cfg, estado, pasta)
