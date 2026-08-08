# Regina Helena — sua consultora de busca de emprego

Um agente pessoal que procura vagas para você todo dia, avalia cada uma com honestidade contra o seu currículo real, escreve um relatório curto e gera CVs adaptados por vaga.

Não é um alerta de emprego. A diferença está em três coisas:

- **Ela é crítica.** Prefere te entregar 2 vagas boas a 5 medianas, e num dia fraco escreve "hoje não teve nada" em vez de encher o relatório.
- **Ela não inventa.** Todo CV gerado passa por auditoria linha a linha contra o seu `cv-base.md`. Se a vaga pede algo que você não tem, ela diz — não escreve no CV.
- **Ela aprende com você.** Você responde 👍/👎 por vaga e isso vira regra. Depois de duas semanas, a busca é sua.

---

## O que você precisa

- [Claude Code](https://claude.com/claude-code) instalado
- Uma assinatura própria do Claude (Pro ou Max) ou billing de API — **a busca roda na sua conta e o consumo é seu**
- Python 3 (para o painel visual e o CV em .docx)
- Git

A busca diária faz várias buscas e leituras de página por rodada, então consome uso de verdade. Numa conta Pro isso pesa no limite; se você for rodar todo dia, Max é mais confortável.

## Instalação

```bash
git clone <url-do-repositorio> minha-busca
```

```bash
cd minha-busca && pip install python-docx requests
```

Abra a pasta no Claude Code e rode:

```
/comecar
```

A skill te entrevista, lê seu CV, preenche `perfil/perfil.md` e `perfil/cv-base.md` e monta sua lista de empresas-alvo. Reserve uns 30 minutos e responda com calma — a qualidade da busca inteira depende dessa conversa.

## O ciclo do dia a dia

| Você faz | O que acontece |
|---|---|
| Roda a busca diária (ou deixa agendada) | Sai um relatório em `vagas/relatorios/relatorio-AAAA-MM-DD.md` com no máximo 5 vagas |
| Responde "gostei da 1 e da 3, a 2 não" | O padrão vira regra em `vagas/feedback.md` e a próxima busca já muda |
| `/gerar-cv 1` | CV adaptado à vaga, em .docx e PDF, auditado contra o seu cv-base |
| Se candidata (sempre você, na mão) | Avisa o agente e ele atualiza `vagas/candidaturas.md` |
| `python agente/gerar-painel.py` | Regenera o painel visual com sugeridas, candidaturas e descartadas |

Para rodar sozinho todo dia, peça ao Claude Code para agendar uma tarefa que execute `agente/busca-diaria.md`.

## Estrutura

```
CLAUDE.md               regras do projeto — persona, anti-alucinação, privacidade
agente/
  busca-diaria.md       o prompt da rotina diária (o coração do projeto)
  fontes-e-alvos.md     suas empresas-alvo — ADAPTE ESTE ARQUIVO
  gerar-painel.py       monta o painel visual a partir do histórico
  painel-template.html  layout do painel
  outlook-linkedin.py   opcional: puxa alertas de vaga do LinkedIn no Outlook
modelos/                modelos em branco, copiados pelo /comecar
.claude/skills/
  comecar/              onboarding
  gerar-cv/             geração de CV com auditoria anti-alucinação
```

Depois do `/comecar`, aparecem `perfil/`, `vagas/` e `cvs/` — **esses ficam só na sua máquina.**

## Privacidade

O `.gitignore` já exclui `perfil/`, `vagas/`, `cvs/` e caches de autenticação. Isso é proposital: esses arquivos contêm seu nome, contato, **remuneração** e todo o seu histórico de candidaturas.

Se você for publicar melhorias suas, confira com `git status` antes de commitar. O histórico do Git guarda o que foi commitado mesmo depois de você apagar o arquivo.

O agente nunca se candidata por você, nunca faz login em site nenhum e nunca automatiza sessão logada — inclusive porque é o tipo de coisa que faz o LinkedIn restringir sua conta.

## Adaptando

O projeto nasceu para uma busca específica (operações e dados, com paixão por cinema e conservação ambiental, entre Brasil e Espanha). Para deixá-lo com a sua cara:

- `agente/fontes-e-alvos.md` — troque as empresas pelas suas
- `CLAUDE.md` — ajuste a persona se preferir outro tom
- `agente/busca-diaria.md` — mude as fontes se você busca em outro país

## Licença

MIT. Faça o que quiser, sem garantia.
