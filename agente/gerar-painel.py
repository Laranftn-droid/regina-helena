# -*- coding: utf-8 -*-
"""Lê historico.md e candidaturas.md e monta o JSON do painel de vagas.

Uso: python agente/gerar-painel.py   -> escreve vagas/painel-dados.json
A rotina diária roda isso depois de atualizar o histórico.
"""
import json
import os
import re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HISTORICO = os.path.join(RAIZ, "vagas", "historico.md")
CANDIDATURAS = os.path.join(RAIZ, "vagas", "candidaturas.md")
SAIDA = os.path.join(RAIZ, "vagas", "painel-dados.json")
TEMPLATE = os.path.join(RAIZ, "agente", "painel-template.html")
PAGINA = os.path.join(RAIZ, "vagas", "painel.html")

TEMAS = [
    ("RevOps / BizOps", r"revenue op|revops|bizops|business op|gtm|revenue data|pré-vendas|crm"),
    ("Automação e IA", r"\bia\b|\bai\b|automa|n8n|inteligência artificial|soluções com ia"),
    ("Cultura e audiovisual", r"museu|cultura|cultsp|cinema|audiovisual|programação|conteúdo|youtube|livemode|globo|rakuten|curta|idg|produtor"),
    ("Meio ambiente", r"imaflora|ambient|florest|conserva|parque|fauna|urbia|cataratas|clima"),
    ("Dados e BI", r"dados|data|analytics|\bbi\b|insights|inteligência de negócios"),
    ("Finanças / FP&A", r"fp&a|financ|orçament|controlad|planejamento financeiro"),
    ("Operações e processos", r"processo|operaç|operations|negócios|parcerias|comercial"),
]

MODALIDADES = [
    ("Remoto", r"100% remot|remoto|remote|home office"),
    ("Híbrido", r"híbrid|hibrid|hybrid"),
    ("Presencial", r"presencial|on-site"),
]

CIDADES = [
    ("São Paulo", r"\bsp\b|são paulo"),
    ("Rio de Janeiro", r"\brj\b|rio de janeiro"),
    ("Barcelona", r"barcelona"),
    ("Espanha", r"espanha|madri"),
    ("Brasil", r"brasil"),
]


def _classificar(texto, tabela, padrao=""):
    t = texto.lower()
    for rotulo, regex in tabela:
        if re.search(regex, t):
            return rotulo
    return padrao


def _linhas_tabela(bloco):
    """Devolve as linhas de dados de uma tabela markdown (ignora cabeçalho e separador)."""
    linhas = []
    for linha in bloco.split("\n"):
        linha = linha.strip()
        if not linha.startswith("|"):
            continue
        celulas = [c.strip() for c in linha.strip("|").split("|")]
        if not celulas or set("".join(celulas)) <= set("-: "):
            continue
        if celulas[0].lower() in ("data", "#", "empresa"):
            continue
        linhas.append(celulas)
    return linhas


def _url(texto):
    m = re.search(r"https?://[^\s|)\"]+", texto)
    return m.group(0).rstrip(".,;") if m else ""


def _lacunas(veredicto):
    """Extrai o trecho de lacunas do texto do veredicto, a partir da palavra 'lacuna'."""
    m = re.search(r"lacunas?\b", veredicto, re.I)
    if not m:
        return ""
    trecho = veredicto[m.start():].strip(" .;)")
    trecho = re.sub(r"\*+", "", trecho)
    return (trecho[:300] + "…") if len(trecho) > 300 else trecho


def _veredicto_curto(texto):
    m = re.search(r"\b(Forte|Viável|Alongado|Descartada)\b", texto)
    if not m:
        return "Sem veredicto"
    # "Viável → reclassificada para Forte" deve valer Forte
    ultimo = re.findall(r"\b(Forte|Viável|Alongado|Descartada)\b", texto)
    return ultimo[-1] if "reclassificada" in texto.lower() else m.group(1)


def sugeridas_e_descartadas():
    txt = open(HISTORICO, encoding="utf-8").read()
    partes = txt.split("### Descartadas")
    bloco_sug = partes[0]
    bloco_desc = partes[1].split("## Setores explorados")[0] if len(partes) > 1 else ""

    sugeridas = []
    for c in _linhas_tabela(bloco_sug):
        if len(c) < 5:
            continue
        data, empresa, titulo, veredicto, url = c[0], c[1], c[2], c[3], c[4]
        if not re.match(r"\d{4}-\d{2}-\d{2}", data):
            continue
        base = titulo + " " + empresa + " " + veredicto
        sugeridas.append({
            "data": data,
            "empresa": empresa,
            "titulo": re.sub(r"\s*—.*$", "", titulo).strip(),
            "detalhe": titulo,
            "veredicto": _veredicto_curto(veredicto),
            "veredicto_completo": veredicto,
            "lacunas": _lacunas(veredicto),
            "tema": _classificar(base, TEMAS, "Outros"),
            "modalidade": _classificar(titulo, MODALIDADES, "A confirmar"),
            "cidade": _classificar(titulo, CIDADES, ""),
            "url": _url(url),
        })

    descartadas = []
    for c in _linhas_tabela(bloco_desc):
        if len(c) < 4:
            continue
        data, empresa, titulo, motivo = c[0], c[1], c[2], c[3]
        if not re.match(r"\d{4}-\d{2}-\d{2}", data):
            continue
        descartadas.append({
            "data": data,
            "empresa": empresa,
            "titulo": titulo,
            "motivo": motivo,
            "tema": _classificar(titulo + " " + empresa + " " + motivo, TEMAS, "Outros"),
            "modalidade": _classificar(titulo + " " + motivo, MODALIDADES, ""),
            "cidade": _classificar(titulo + " " + motivo, CIDADES, ""),
            "url": _url(motivo) or _url(titulo),
        })
    return sugeridas, descartadas


def aplicadas():
    txt = open(CANDIDATURAS, encoding="utf-8").read()
    bloco = txt.split("## Candidaturas enviadas")[1].split("## CVs prontos")[0]
    itens = []
    for c in _linhas_tabela(bloco):
        if len(c) < 8:
            continue
        _, empresa, vaga, canal, data, status, atualizacao, proximo = c[:8]
        cv = re.search(r"`([^`]+\.(?:pdf|docx))`", canal)
        itens.append({
            "empresa": empresa,
            "titulo": re.sub(r"\s*—.*$", "", vaga).strip(),
            "detalhe": vaga,
            "data": data,
            "status": re.sub(r"[*🎯]", "", status).strip(),
            "atualizacao": atualizacao,
            "proximo": proximo,
            "cv": cv.group(1) if cv else "",
            "tema": _classificar(vaga + " " + empresa, TEMAS, "Outros"),
            "modalidade": _classificar(vaga, MODALIDADES, "A confirmar"),
            "cidade": _classificar(vaga, CIDADES, ""),
            "url": _url(canal),
        })
    return itens


def main():
    sug, desc = sugeridas_e_descartadas()
    apl = aplicadas()
    aplicadas_urls = {a["url"] for a in apl if a["url"]}
    aplicadas_empresas = {(a["empresa"], a["titulo"]) for a in apl}
    for s in sug:
        s["aplicada"] = s["url"] in aplicadas_urls or (s["empresa"], s["titulo"]) in aplicadas_empresas
    dados = {
        "gerado_em": __import__("datetime").date.today().isoformat(),
        "sugeridas": sorted(sug, key=lambda x: x["data"], reverse=True),
        "aplicadas": sorted(apl, key=lambda x: x["data"], reverse=True),
        "descartadas": sorted(desc, key=lambda x: x["data"], reverse=True),
    }
    with open(SAIDA, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=1)

    # injeta os dados no template e escreve a página do painel
    template = open(TEMPLATE, encoding="utf-8").read()
    pagina = template.replace("/*__DADOS__*/{}", json.dumps(dados, ensure_ascii=False))
    with open(PAGINA, "w", encoding="utf-8") as f:
        f.write(pagina)

    print(f"{SAIDA}: {len(sug)} sugeridas, {len(apl)} aplicadas, {len(desc)} descartadas")
    print(f"{PAGINA}: painel gerado")


if __name__ == "__main__":
    main()
