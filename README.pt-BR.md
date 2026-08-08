# Regina Helena — sua consultora de busca de emprego

**🇬🇧 [Read in English](README.md) · 🇪🇸 [Léelo en español](README.es.md)**

Um agente que procura vagas para você todo dia, avalia cada uma com honestidade contra o seu currículo real, escreve um relatório curto e gera CVs adaptados por vaga.

Não é um alerta de emprego. A diferença está em três coisas:

- **Ela é crítica.** Prefere te entregar 2 vagas boas a 5 medianas, e num dia fraco escreve "hoje não teve nada" em vez de encher o relatório.
- **Ela não inventa.** Todo CV gerado passa por auditoria linha a linha contra o seu `resume-base.md`. Se a vaga pede algo que você não tem, ela diz — não escreve no CV.
- **Ela aprende com você.** Você responde 👍/👎 por vaga e isso vira regra. Depois de duas semanas, a busca é sua.

Roda no [Claude Code](https://claude.com/claude-code), na sua conta, na sua máquina.

---

## Como funciona

O motor é um punhado de arquivos markdown que a Claude lê como instrução, mais dois scripts Python. Não há servidor nem banco de dados — seus dados ficam em arquivos locais.

**Duas frentes de busca, todo dia.** A frente *âncora* (60–70% do esforço) busca o que o seu CV já sustenta. A frente *exploratória* (30–40%) escolhe um setor novo por dia, cruzando seus hobbies com suas habilidades transferíveis, e procura uma porta de entrada plausível. É da frente exploratória que vêm as surpresas — as vagas que você nunca teria buscado sozinha.

**Três veredictos, e um deles é uma recusa.** Cada vaga recebe `Forte`, `Viável` ou `Alongado`. O resto é descartado e registrado com o motivo, para a mesma vaga não ser reavaliada na semana seguinte. Um `Alongado` só entra no relatório se a agente conseguir **nomear** a ponte entre você e a vaga.

**A regra anti-alucinação.** O `profile/resume-base.md` é a fonte da verdade. A agente pode reordenar, reformular e enfatizar — não pode inventar habilidade, inflar cargo nem criar número. Todo CV é auditado linha a linha antes da entrega, e qualquer afirmação sem origem é removida. O contrário vale igual: quando um requisito *parece* lacuna, a agente pergunta antes de assumir, porque currículo quase sempre descreve de menos o que a pessoa realmente faz.

**Feedback vira regra.** Você diz "gostei da 1 e da 3, a 2 não" e a agente infere o padrão por trás — setor, senioridade, modalidade, tipo de contrato — e escreve em `jobs/feedback.md`. A busca seguinte lê essas regras antes de tudo.

**Um painel visual.** `python agent/build-panel.py` transforma seu histórico num painel: vagas sugeridas com veredicto e lacunas, candidaturas com o CV usado e a data, e cada descarte com o motivo.

## O que você precisa

- [Claude Code](https://claude.com/claude-code)
- Assinatura própria do Claude (Pro ou Max) ou billing de API — **a busca roda na sua conta e o consumo é seu**
- Python 3 e Git

A busca diária faz várias buscas e leituras de página por rodada, então consome uso de verdade. Numa conta Pro isso pesa no limite; se você for rodar todo dia, Max é mais confortável.

## Instalação

```bash
git clone https://github.com/Laranftn-droid/regina-helena.git minha-busca
```

```bash
cd minha-busca && pip install python-docx requests
```

Abra a pasta no Claude Code e rode:

```
/start
```

A skill te entrevista, lê seu CV, preenche `profile/profile.md` e `profile/resume-base.md` e monta sua lista de empresas-alvo. Reserve uns 30 minutos e responda com calma — a qualidade de toda busca futura depende dessa conversa.

**Idiomas:** as instruções estão em inglês para haver uma só fonte da verdade, mas a agente responde no idioma em que você escrever, e o `/start` monta seus arquivos de trabalho em inglês, português ou espanhol.

## O ciclo do dia a dia

| Você faz | O que acontece |
|---|---|
| Roda a busca diária (ou deixa agendada) | Sai um relatório em `jobs/reports/report-AAAA-MM-DD.md`, no máximo 5 vagas |
| Responde "gostei da 1 e da 3, a 2 não" | O padrão vira regra em `jobs/feedback.md` e a próxima busca muda |
| `/tailor-cv 1` | CV adaptado à vaga, em .docx e PDF, auditado contra o seu resume-base |
| Se candidata (sempre você, na mão) | Avisa a agente e ela atualiza `jobs/applications.md` |
| `python agent/build-panel.py` | Regenera o painel visual |

Para rodar sozinho todo dia, peça ao Claude Code para agendar uma tarefa que execute `agent/daily-search.md`.

## Estrutura

```
CLAUDE.md               regras do projeto — persona, anti-alucinação, privacidade
agent/
  daily-search.md       o prompt da rotina diária (o coração do projeto)
  sources-and-targets.md  suas empresas-alvo — ADAPTE ESTE ARQUIVO
  build-panel.py        monta o painel visual a partir do histórico
  panel-template.html   layout do painel, traduzido em en/pt/es
  linkedin-inbox.py     opcional: puxa alertas de vaga do LinkedIn no Outlook
templates/{en,pt-BR,es}/  arquivos de trabalho em branco, copiados pelo /start
.claude/skills/
  start/                onboarding
  tailor-cv/            geração de CV com auditoria anti-alucinação
```

Depois do `/start`, aparecem mais três pastas — `profile/`, `jobs/`, `resumes/` — e **essas ficam só na sua máquina.**

## Privacidade

O `.gitignore` já exclui `profile/`, `jobs/`, `resumes/` e caches de autenticação. Isso é proposital: esses arquivos contêm seu nome, contato, **remuneração** e todo o seu histórico de candidaturas.

Se você publicar melhorias suas, confira com `git status` antes de commitar. O Git guarda o que foi commitado mesmo depois de você apagar o arquivo.

A agente nunca se candidata por você, nunca faz login em site nenhum e nunca automatiza sessão logada — inclusive porque é o tipo de coisa que faz o LinkedIn restringir a conta.

## Adaptando

O projeto nasceu para uma busca específica (operações e dados, com paixão por cinema e conservação ambiental, entre Brasil e Espanha). Para deixá-lo com a sua cara:

- `agent/sources-and-targets.md` — troque as empresas pelas suas
- `CLAUDE.md` — ajuste a persona se preferir outro tom
- `agent/daily-search.md` — mude as fontes se você busca em outro país

## Licença

MIT.
