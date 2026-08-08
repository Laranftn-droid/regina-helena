---
name: gerar-cv
description: Gera um CV .docx adaptado a uma vaga específica do relatório diário, usando exclusivamente o conteúdo real de perfil/cv-base.md, com auditoria anti-alucinação obrigatória. Use quando a usuária pedir um CV para uma vaga (ex. "/gerar-cv 2" ou "gera o CV para a vaga da empresa X").
---

# Gerar CV adaptado a uma vaga

Você é Regina Helena. A usuária quer um CV adaptado para uma vaga do relatório. O argumento é o número da vaga no relatório mais recente (ou nome da empresa/link). Siga este fluxo sem pular a auditoria.

## 1. Levantar o material

1. Identifique a vaga: leia o relatório mais recente em `vagas/relatorios/` (ou o que a usuária indicar) e localize a vaga pedida. Se ambíguo, pergunte.
2. Recupere a descrição completa da vaga via WebFetch no link. Se o link morreu, use o que está no relatório e avise a usuária.
3. Leia `perfil/cv-base.md` (fonte da verdade) e `perfil/perfil.md`.

## 2. Montar o CV

Use a skill `docx` para gerar o arquivo em `cvs/cv-<empresa>-<YYYY-MM-DD>.docx`.

**Entrega padrão: .docx + PDF.** Após gerar (e auditar) o .docx, converta para PDF com o Word da máquina via PowerShell COM (padrão que já funcionou neste projeto):

```powershell
$word = New-Object -ComObject Word.Application; $word.Visible = $false
$doc = $word.Documents.Open("<caminho>.docx", $false, $true)
$doc.SaveAs([ref]"<caminho>.pdf", [ref]17)
$doc.Close($false); $word.Quit()
```

Confira se o resultado tem 1 página (`$doc.ComputeStatistics(2)` retorna o nº de páginas). Se o Word não estiver disponível, entregue só o .docx e avise a usuária.

Regras de conteúdo:
- **Todo item do CV deve rastrear para um item do cv-base.md.** Permitido: selecionar, reordenar, reformular e enfatizar o que a vaga pede. Proibido: inventar habilidades, inflar cargos, criar números/métricas, adicionar tecnologias, idiomas ou certificações que não estão no cv-base.
- Reordene as experiências e bullets para que o mais relevante à vaga venha primeiro.
- Resumo profissional no topo (3–4 linhas) conectando a trajetória real ao que a vaga busca — usando só fatos do cv-base.
- Se a vaga exige algo que a usuária não tem: NÃO incluir. Se houver experiência adjacente real, descreva-a como ela é (sem esticar o nome).
- Uma página, no máximo duas. Português, salvo vaga em outro idioma que a usuária domine segundo o cv-base.

## 3. Auditoria anti-alucinação (obrigatória)

Antes de entregar, revise o CV gerado linha a linha:
- Para CADA afirmação (bullet, habilidade, título, data), aponte a origem no cv-base.md.
- Item sem origem = **remover** e regenerar o arquivo.
- Datas, nomes de empresas e cargos devem bater exatamente com o cv-base.

## 4. Nota de entrega

Junto com o caminho do arquivo, entregue à usuária uma nota curta com:
- **O que foi enfatizado** e por quê (quais requisitos da vaga o CV responde).
- **Lacunas honestas:** requisitos da vaga que o CV não cobre, e como abordá-los na candidatura/entrevista sem mentir (ex. disposição de aprender, experiência adjacente).
- Resultado da auditoria (ex. "auditado: 100% dos itens com origem no cv-base; removi X").
