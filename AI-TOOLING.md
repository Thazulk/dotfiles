# AI tooling – közös Claude Code, Gemini és Codex munkafolyamat

A hordozható beállításokat a chezmoi kezeli. A telepített verziók forrása a
`dot_config/mise/config.toml.tmpl`; a modelleké a `dot_claude/MODEL-MATRIX.md`.
Az adott gép bejelentkezése és a futó kliensek állapota nem következik a konfigurációból.

## Közös szabályok és routing

- Claude, Gemini és Codex azonos hozzáférést kap, és bármelyikben indulhat munka; az indító
  session ellenőriz és fejezi be a feladatot. A szerepek eltérnek: Claude tervez, review-zik
  és koordinál, Gemini 4 Neon (high, Google AI Ultra) végzi a végrehajtást, Codex az utolsó
  tartalék.
- A lemondott Codex-előfizetés 2027-01-13-ig él; utána az `agent-route` kihagyja, a
  telepítése megmarad. Új előfizetésnél: `CODEX_PLAN_ENDS = None` az `agent-quota`-ban.
- A `.chezmoitemplates/global-agent-policy.md` mindhárom globális utasítás forrása:
  `~/.codex/AGENTS.md`, `~/.claude/CLAUDE.md` és `~/.gemini/GEMINI.md`.
- Széles vagy drága delegálás előtt `agent-quota`, majd `agent-route <class>`.
  Ismeretlen kvóta nem jelent szabad kapacitást. Önmagának nem delegál az agent.
- Explicit kliensválasztás: `agent-route review --agent claude|gemini|codex`.
  A script sessionkörnyezetből is detektál, illetve az `AGENT_ROUTING_AGENT` változóval
  állítható. Kvóta- és költségszűrés után a szerep gazdája az első, bárki kérdez.

| Kategória | Feladat | Első választás | Utána |
|---|---|---|---|
| `cheap` | Apró mechanikus munka, formázás, logtriage | Gemini 4 Neon (high) | Hydrogen, Haiku |
| `code` | Feature, bugfix, refaktor | Gemini 4 Neon (high) | Claude Sonnet 5 |
| `long` | Hosszú implementáció és nagy kontextus | Gemini 4 Neon (high) | Sonnet 5, Opus 5 |
| `plan` | Implementációs terv, tervezési döntés; read-only | Claude Opus 5 | Fable 5.2, Neon |
| `review` | Kód-/PR-review, végső ellenőrzés; read-only | Claude Opus 5 | Neon |
| `hard` | Architektúra, összetett security/debug | Claude Opus 5 | Fable 5.2, Neon |
| `orchestrate` | Agentkoordináció, implementáció/review ciklusok | Claude Opus 5 | Sonnet 5, Neon |

Claude megtartja a sessionben kiválasztott modelljét. GPT-6.1 Terra csak értékelendő
jelölt, nem automatikus route. Az Ollama kikerült a routingból. A pontos fallback
láncokat és korlátokat a modellmátrix írja le.

## Segédparancsok és telepítés

| Parancs | Feladat |
|---|---|
| `bootstrap-ai-toolstack` | Mise-csomagok telepítése, MCP-regisztráció, pluginek, Codex-defaultok és hookok összeolvasztása |
| `update-ai-toolstack` | Codex marketplace-frissítés, minden user-szintű Claude plugin frissítése, deklarált mise-verziók telepítése, bootstrap |
| `check-ai-toolstack` | Parancsok, configok, hookok és MCP-k ellenőrzése; figyelmeztetés PATH-verzióeltérésre |
| `agent-health` | Élő smoke test; modellhívást is végezhet |
| `agent-quota` | Lokális kvóta- és használati bizonyítékok |
| `agent-route` | Feladatosztály szerinti ajánlás, futtatható paranccsal; `--peer` kihagyja a hívó agentet; a magas plan-használatú agent (`AGENT_ROUTE_SPILL`, 85%) a többi mögé kerül |
| `agent-ask-codex` | Claude-ból Codex; alapból read-only, `--write` (első argumentum) szerkesztést enged jóváhagyással |
| `agent-ask-claude` | Codexből Claude; alapból plan mód, `--write` auto módban fut; költségplafon csak explicit `CLAUDE_MAX_BUDGET_USD` esetén |
| `claude-statusline-quota` | Claude statusline; a plan-kihasználtságot cache-eli az `agent-quota`-nak |
| `agent-ask-gemini` | Gemini az Antigravity CLI-vel (`agy`, Google AI Ultra; egyszer kell: `agy login`); alapból read-only, `--write` (első argumentum) szerkesztést enged jóváhagyással; `agy` nélkül API-kulccsal, csak tanács |
| `matrix-evidence` | Offline modellmátrix-frissességi ellenőrzés |
| `configure-agent-defaults`, `configure-agent-hooks` | Codex-beállítások merge-je idegen bejegyzések megtartásával |

A `chezmoi apply` fájlokat telepít, önmagában nem futtatja a bootstrapet.
A `TOOLSTACK_SKIP_MISE=1` kihagyja a csomagtelepítést. A rögzített verziók
emelése a mise-manifest módosításával történik; a `mise install` nem írja át őket
önkényesen a legújabbra. A frissítő hibás részlépés esetén hibakóddal tér vissza;
a kikapcsolt Claude plugineket frissíti, de nem kapcsolja be.

## Kódfelderítés és indexek

| Eszköz | Elsődleges szerep |
|---|---|
| codebase-memory | Szimbólumok, hívási láncok, kódgráf és pontos kódrészletek |
| Repowise | Architektúra, függőségek, hatáselemzés és kód-health; opcionális wiki |
| CodeGraph | Opcionális strukturális kódgráf; meglévő `.codegraph/codegraph.db` kell |
| `rg`, ast-grep, FFF | Literális, szintaxisalapú és fájlkeresés |
| Context7 | Aktuális library/framework/API-dokumentáció |

Minden Claude Code- és Codex-projektfeladat elején létre kell hozni a hiányzó
codebase-memory és Repowise indexet. Pull, branch/worktree-váltás, külső módosítás
és minden összefüggő saját forrásmódosítás után frissíteni kell őket, a nem commitolt
és új fájlokat is beleértve. Frissítés után ellenőrizni kell a befejezést.
Csak az érintett repók indexelhetők, umbrella mappa és idegen repók nem.
A pontos, ellenőrzött parancsokat a közös globális policy tartalmazza.

Az automatikus Repowise-futtatás gyors indexet készít modellhívás nélkül; nem írja
felül az AGENTS.md/CLAUDE.md fájlokat, az editorconfigot vagy a git hookokat.
A codebase-memory alapból a saját cache-ét használja, `persistence=false` mellett.
Az indexek hibája nem akadályozza a hasznos munkát, de a hibát jelezni kell.

A `dot_config/git/ignore` globálisan kizárja a `.repowise/`, `.codebase-memory/`
és `.codegraph/` könyvtárakat. Nem szükséges ezek miatt megváltoztatni a projektek
közös `.gitignore` fájlját. A már követett fájlokat az ignore nem távolítja el Gitből.

## MCP-k és kliensenkénti különbségek

A bootstrap mindhárom agenthez regisztrálja a rendelkezésre álló Context7,
codebase-memory, CodeGraph, Repowise, Playwright, Nx, DDGS és Homebrew MCP-ket.
FFF opcionálisan telepíthető; Clockifyhoz `CLOCKIFY_API_KEY` kell.
A regisztráció, a működő kapcsolat és a sikeres hitelesítés külön ellenőrzés.

Claude a claude.ai connectorokat (Atlassian, Figma, Google) maga hozza, és a tool-sémákat
igény szerint tölti be. Codex minden bekapcsolt szerver sémáját minden körben elküldi,
ezért a bootstrap az Atlassiant és a Figmát Codexbe alapból kikapcsolva veszi fel
(`codex mcp add --url`, OAuth-bejelentkezéssel). Bekapcsolás profillal:
`codex -p jira` (Atlassian), `codex -p ui` (Figma); a profilok a `~/.codex/<név>.config.toml`
fájlok. Eseti bekapcsolás: `codex -c mcp_servers.<név>.enabled=true`. A Google Drive/Docs/
Sheets/Slides MCP nem támogat dinamikus kliensregisztrációt, Codexhez saját Google
OAuth-kliens kellene; ezért ott nincs.

Az `agy` ugyanezeket az MCP-ket és a Claude pluginjeit kapja meg, az RTK hookkal együtt.
Az Atlassian, Figma és Postman egyszeri bejelentkezést kér (`agy`, majd `/mcp` vagy
`/plugin`). A Google Drive/Docs/Sheets/Slides szervereihez saját OAuth-kliens kell:
`GOOGLE_MCP_CLIENT_ID` és `GOOGLE_MCP_CLIENT_SECRET` mellett a bootstrap felveszi őket.
A kliens létrehozása: `~/.claude/agent-routing-toolkit-docs/AGENT-ROUTES.md`.

Claude Desktop nem rendelkezik projekt-cwd-vel, ezért oda nem kerül CodeGraph,
FFF, Nx vagy Repowise. Ha Desktop fut a bootstrap alatt, a memóriából visszaírhatja
régi konfigurációját: be kell zárni, majd újrafuttatni a bootstrapet.
A projekt-MCP-k Claude Code-ban, Codexben és `agy`-ban használhatók.

## Pluginek, skillek és hookok

- Superpowers: közös folyamat-skillek; bootstrap mindkét klienshez telepíti.
- Ponytail: egyszerű implementáció és kis diff; Claude-hoz a bootstrap telepíti,
  Codexhez az update-script biztosítja a konfigurált marketplace-ről.
- Hivatalos `codex@openai-codex`: Claude-ból Codex app-server integráció;
  a CLI fallback az `agent-ask-codex`. A régi `codex mcp-server` nem használható.
- Caveman: tömör kommunikáció; a meglévő Claude plugint a frissítő kezeli.
- CodeRabbit CLI: külső AI-review, külön telepítéssel/hitelesítéssel.
  Kézi review nem nevezhető CodeRabbit-eredménynek.
- `gpt-toolset`, `find-skills`, Playwright- és Rust-skillek: megosztott szakmai útmutatók.
- Dokumentum-, böngésző- és szolgáltatáspluginek kliensfüggők; a listájuk nem
  jelent automatikus telepítést vagy azonos jogosultságokat mindkét kliensben.

A route-gate és route-enforce mindhárom agentben működik:
`route: <solo|codex|claude|gemini> reason=<indok>`. A közös session-emlékeztető
az indexelési policyra is felhívja a figyelmet. Claude-ban a codebase-memory
PreToolUse hook a keresést egészíti ki; Codex hookjait a configure-script merge-eli.
RTK szűri a shellkimenetet, Codeburn mér, Headroom kontextust kezel.
A Claude attribúciós beállítás nem ad automatikus commit-/PR-aláírást vagy sessionlinket.

## Másik gépen és karbantartáskor

```bash
chezmoi apply
bootstrap-ai-toolstack
check-ai-toolstack
python3 ~/.local/share/chezmoi/tests/check_agent_setup.py
python3 ~/.local/share/chezmoi/tests/check_toolstack_update.py
```

Csak konfigurációfrissítéshez: `TOOLSTACK_SKIP_MISE=1 bootstrap-ai-toolstack`.
Pluginek és csomagok karbantartásához: `update-ai-toolstack`.
Frissítés után a futó klienseket újra kell tölteni vagy indítani.
A Postman és más OAuth-szolgáltatások hitelesítését az új gépen külön kell elvégezni.

Nem kerül a repóba: API-kulcs, `.env`, authadat, session-/route-log, cache és
indexadatbázis. Az opcionális eszközök, accountállapotok és futó szolgáltatások
gépenként eltérhetnek.
