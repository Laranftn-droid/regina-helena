# Fontes e empresas-alvo — consulta prioritária da busca diária

> **Este arquivo é para você adaptar.** O que vem aqui é a estrutura e alguns exemplos reais; a lista de empresas tem que refletir os *seus* setores de interesse. A busca diária consulta estes quadros **diretamente** (via WebFetch/WebSearch) antes de recorrer à busca genérica no Google. Motivo: pegar a vaga no dia em que abre, não uma semana depois, já encerrada.
>
> Tudo aqui é **busca pública** — sem login, sem scraping em massa.

## Como montar a sua lista

1. Liste 15–25 empresas onde você gostaria de trabalhar, cruzando os setores do seu `perfil.md`.
2. Para cada uma, ache o **quadro de vagas oficial** (não o LinkedIn): normalmente é um ATS. No Brasil, os mais comuns são Gupy (`empresa.gupy.io`), InHire (`empresa.inhire.app`), Greenhouse (`job-boards.greenhouse.io/empresa`), Lever, Workday e Factorial.
3. Anote na tabela abaixo, com uma observação sobre o que a empresa costuma publicar.
4. Marque como **ALVO** as 2 ou 3 mais importantes — essas se checa toda rodada.

| Empresa | Quadro de vagas (fetchar) | Observação |
|---------|---------------------------|------------|
| (exemplo) Globo | https://globo.gupy.io | Publica vagas remotas de negócios/dados com frequência |
| | | |

## Agregadores por área

Preencha conforme seus setores. Exemplos de agregadores especializados:

| Área | Fonte | Observação |
|------|-------|------------|
| Cultura e museus (BR) | trabalhenacultura.substack.com/archive, clickmuseus.com.br | **Sempre confirmar prazo na fonte oficial** — o agregador atrasa |
| Remoto internacional | remotive.com/api/remote-jobs, remoteok.com/api, weworkremotely.com | Feeds JSON abertos |
| Concursos públicos (BR) | pciconcursos.com.br, concursosnobrasil.com | Checagem semanal |
| Geral (BR) | gupy.io, vagas.com.br, infojobs.com.br, indeed.com.br | Busca genérica |

## Truques que funcionam quando o quadro bloqueia leitura

Vários ATS são SPAs que devolvem 403 ao WebFetch. Antes de desistir, procure a rota pública que eles próprios usam:

**Workday** — a página bloqueia, mas a API responde a POST. O padrão é `https://{tenant}.wd{N}.myworkdayjobs.com/wday/cxs/{tenant}/{siteId}/jobs`, com `tenant` e `siteId` saindo da URL pública:

```bash
curl -s -X POST "https://{tenant}.wd1.myworkdayjobs.com/wday/cxs/{tenant}/{siteId}/jobs" \
  -H "Content-Type: application/json" \
  -d '{"appliedFacets":{},"limit":20,"offset":0,"searchText":""}'
```

**InHire** — a rota pública de embed responde sem login e traz modalidade e tipo de contrato **confirmados na fonte**, o que resolve o teste de "é mesmo 100% remoto?":

```bash
curl -s -H "X-Tenant: {tenant}" "https://api.inhire.app/job-posts/public/pages"
curl -s -H "X-Tenant: {tenant}" "https://api.inhire.app/job-posts/public/pages/{jobId}"
```

**LinkedIn** — o feed de recomendações é logado e não é acessível. Mas a **vaga individual é pública pelo ID**: `https://www.linkedin.com/jobs/view/{ID}` é fetchável sem login. Ler uma a uma, nunca em rajada.

## Vagas encerradas a monitorar

Vagas com fit alto que fecharam antes da candidatura. Checar recorrência a cada rodada; se reabrirem, reapresentar.

| Empresa | Vaga | Fechou em | Observação |
|---------|------|-----------|------------|
| | | | |

## Regras que continuam valendo

- Sem login em nenhum site; sem automação de sessão logada; sem scraping em massa.
- WebFetch público, um por vez, é permitido.
- Confirmar prazo/status na página oficial da instituição antes de apresentar.
- Nunca repetir vaga já em `vagas/historico.md`.
