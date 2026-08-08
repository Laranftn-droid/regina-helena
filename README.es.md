# Regina Helena — tu consultora de búsqueda de empleo

**🇬🇧 [Read in English](README.md) · 🇧🇷 [Leia em português](README.pt-BR.md)**

Un agente que busca ofertas para ti cada día, evalúa cada una con honestidad frente a tu CV real, escribe un informe breve y genera CV adaptados a cada oferta.

No es una alerta de empleo. La diferencia está en tres cosas:

- **Es crítica.** Prefiere darte 2 ofertas buenas a 5 mediocres, y en un día flojo escribe "hoy no hubo nada" en vez de rellenar el informe.
- **No se inventa nada.** Cada CV generado pasa una auditoría línea por línea contra tu `resume-base.md`. Si una oferta pide algo que no tienes, lo dice — no lo escribe en el CV.
- **Aprende de ti.** Respondes 👍/👎 por oferta y eso se convierte en regla. Después de dos semanas, la búsqueda es tuya.

Funciona con [Claude Code](https://claude.com/claude-code), en tu propia cuenta y en tu máquina.

---

## Cómo funciona

El motor son unos cuantos archivos markdown que Claude lee como instrucciones, más dos scripts de Python. No hay servidor ni base de datos — tus datos viven en archivos locales.

**Dos frentes de búsqueda, cada día.** El frente *ancla* (60–70% del esfuerzo) busca lo que tu CV ya sostiene. El frente *exploratorio* (30–40%) elige un sector nuevo cada día, cruzando tus aficiones con tus competencias transferibles, y busca una puerta de entrada plausible. Del frente exploratorio salen las sorpresas: las ofertas que nunca habrías buscado por tu cuenta.

**Tres veredictos, y uno de ellos es un rechazo.** Cada oferta recibe `Fuerte`, `Viable` o `Ampliado`. El resto se descarta y se registra con el motivo, para no volver a evaluar la misma oferta la semana siguiente. Un `Ampliado` solo entra en el informe si la agente puede **nombrar** el puente entre tú y la oferta.

**La regla anti-alucinación.** `profile/resume-base.md` es la fuente de la verdad. La agente puede reordenar, reformular y enfatizar — no puede inventar una competencia, inflar un cargo ni crear una cifra. Cada CV se audita línea por línea antes de entregarlo, y toda afirmación sin origen se elimina. Lo contrario importa igual: cuando un requisito *parece* una carencia, la agente pregunta antes de asumirlo, porque un CV casi siempre describe de menos lo que la persona hace de verdad.

**El feedback se convierte en reglas.** Dices "me gustó la 1 y la 3, la 2 no" y la agente deduce el patrón detrás — sector, nivel, modalidad, tipo de contrato — y lo escribe en `jobs/feedback.md`. La siguiente búsqueda lee esas reglas antes que nada.

**Un panel visual.** `python agent/build-panel.py` convierte tu histórico en un panel: ofertas sugeridas con veredicto y carencias, candidaturas con el CV usado y la fecha, y cada descarte con su motivo.

## Qué necesitas

- [Claude Code](https://claude.com/claude-code)
- Tu propia suscripción a Claude (Pro o Max) o facturación de API — **la búsqueda se ejecuta en tu cuenta y el consumo es tuyo**
- Python 3 y Git

La búsqueda diaria hace varias búsquedas y lecturas de página por ronda, así que consume uso real. En un plan Pro eso pesa en el límite; si vas a ejecutarla a diario, Max es más cómodo.

## Instalación

```bash
git clone https://github.com/Laranftn-droid/regina-helena.git mi-busqueda
```

```bash
cd mi-busqueda && pip install python-docx requests
```

Abre la carpeta en Claude Code y ejecuta:

```
/start
```

Te entrevista, lee tu CV, rellena `profile/profile.md` y `profile/resume-base.md` y construye tu lista de empresas objetivo. Reserva unos 30 minutos y responde con calma — la calidad de todas las búsquedas futuras depende de esa conversación.

**Idiomas:** las instrucciones están en inglés para que haya una sola fuente de la verdad, pero la agente responde en el idioma en que le escribas, y `/start` prepara tus archivos de trabajo en inglés, portugués o español.

## El ciclo diario

| Tú haces | Qué ocurre |
|---|---|
| Ejecutas la búsqueda diaria (o la dejas programada) | Aparece un informe en `jobs/reports/report-AAAA-MM-DD.md`, 5 ofertas como máximo |
| Respondes "me gustó la 1 y la 3, la 2 no" | El patrón se convierte en regla en `jobs/feedback.md` y la siguiente búsqueda cambia |
| `/tailor-cv 1` | CV adaptado a esa oferta, en .docx y PDF, auditado contra tu resume-base |
| Te inscribes (siempre tú, a mano) | Se lo dices a la agente y actualiza `jobs/applications.md` |
| `python agent/build-panel.py` | Regenera el panel visual |

Para que se ejecute sola cada día, pide a Claude Code que programe una tarea que ejecute `agent/daily-search.md`.

## Estructura

```
CLAUDE.md               reglas del proyecto — persona, anti-alucinación, privacidad
agent/
  daily-search.md       el prompt de la rutina diaria (el corazón del proyecto)
  sources-and-targets.md  tus empresas objetivo — ADAPTA ESTE ARCHIVO
  build-panel.py        construye el panel visual a partir del histórico
  panel-template.html   diseño del panel, traducido a en/pt/es
  linkedin-inbox.py     opcional: recoge alertas de empleo de LinkedIn en Outlook
templates/{en,pt-BR,es}/  archivos de trabajo en blanco, copiados por /start
.claude/skills/
  start/                onboarding
  tailor-cv/            generación de CV con auditoría anti-alucinación
```

Después de `/start` aparecen tres carpetas más — `profile/`, `jobs/`, `resumes/` — y **esas se quedan solo en tu máquina.**

## Privacidad

El `.gitignore` ya excluye `profile/`, `jobs/`, `resumes/` y las cachés de autenticación. Es deliberado: esos archivos contienen tu nombre, tus datos de contacto, **tu salario** y todo tu histórico de candidaturas.

Si publicas mejoras propias, revisa `git status` antes de hacer commit. Git conserva lo que se ha commiteado aunque después borres el archivo.

La agente nunca se inscribe por ti, nunca inicia sesión en ningún sitio y nunca automatiza una sesión iniciada — entre otras cosas porque es lo que hace que LinkedIn restrinja cuentas.

## Adaptándolo

El proyecto nació para una búsqueda concreta (operaciones y datos, con pasión por el cine y la conservación de fauna, entre Brasil y España). Para ajustarlo a ti:

- `agent/sources-and-targets.md` — cambia las empresas por las tuyas
- `CLAUDE.md` — ajusta la persona si prefieres otro tono
- `agent/daily-search.md` — cambia las fuentes si buscas en otro país

## Licencia

MIT.
