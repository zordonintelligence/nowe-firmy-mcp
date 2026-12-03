# nowe-firmy-mcp

[English](README.md) · **Polski**

**Serwer MCP do bazy CEIDG.** Przeszukuj **5,81 mln** jednoosobowych działalności — w tym firmy
zarejestrowane dziś i te, które **jeszcze nie rozpoczęły działalności** — z Claude, Cursora i
każdego innego klienta MCP.

- Pełne odświeżenie codziennie o **07:00 (Europe/Warsaw)**
- Wyszukiwanie po nazwie, NIP, miejscowości, kodzie **PKD**, branży, województwie i statusie CEIDG
- Filtr dostępności kontaktu (telefon / e-mail / strona WWW)
- Dossier firmy po NIP lub REGON, z pełnym opisem PKD
- Mini-CRM: zapis leadów na listy, etapy lejka i notatki (plany płatne)

```
Endpoint   https://nowe-firmy.pl/api/mcp
Transport  bezstanowy Streamable HTTP, JSON-RPC 2.0
Auth       Authorization: Bearer <klucz>   albo   x-api-key: <klucz>
```

---

## Czym jest CEIDG?

**CEIDG** (Centralna Ewidencja i Informacja o Działalności Gospodarczej) to państwowy rejestr
**jednoosobowych działalności gospodarczych** — JDG. To **nie** rejestr spółek: spółki z o.o.,
spółki akcyjne i osobowe są w **KRS**. Jeśli sprzedajesz do małych polskich firm, CEIDG jest
rejestrem, który ma znaczenie — i publikuje wpisy **w dniu rejestracji**, często z datą rozpoczęcia
działalności kilka dni lub tygodni w przyszłości.

Oficjalna hurtownia danych CEIDG ([dokumentacja API](https://akademia.biznes.gov.pl/portal/004856), v3) jest darmowa i zwraca
pojedynczy rekord. Ten serwer to codziennie odświeżane lustro całego rejestru (5 811 942 wpisy na
2026-12-03) wystawione jako **narzędzia MCP** dla agentów AI, plus filtry, których oficjalne API
nie ma.

## Czym się różnimy

| Potrzeba | Co dostajesz tutaj |
|---|---|
| „Kto zarejestrował się w mojej branży w tym tygodniu?” | `datePreset: "last7"` + filtry PKD / branży / województwa |
| „Kto dopiero otwiera działalność?” | `datePreset: "upcoming"` — firmy z datą startu od dziś do +30 dni |
| „Tylko firmy, do których naprawdę można zadzwonić” | filtry `hasPhone` / `hasEmail` / `hasWebsite` |
| „Daj to agentowi, nie CSV” | 10 narzędzi MCP, zasoby i prompty; Claude, Cursor, n8n |
| „Zapisz leady, które wybiorę” | listy Mini-CRM, etapy lejka, notatki (plany płatne) |
| „Świeżość” | pełne odświeżenie codziennie o **07:00 (Europe/Warsaw)** |

---

## Sponsorzy

Prace open-source nad tym serwerem finansują nasze produkty:

<p align="center">
  <a href="https://bazafirm.online/?utm_source=github&utm_medium=repo&utm_campaign=nowe-firmy-mcp"><img src="assets/sponsors/bazafirm-online.png" alt="BazaFirm.online — baza firm B2B" height="56"></a>
  &nbsp;&nbsp;
  <a href="https://fabrykaleadow.pl/?utm_source=github&utm_medium=repo&utm_campaign=nowe-firmy-mcp"><img src="assets/sponsors/fabryka-leadow.png" alt="Fabryka Leadów — gotowe bazy firm B2B do eksportu" height="56"></a>
  &nbsp;&nbsp;
  <a href="https://prospekting.pl/?utm_source=github&utm_medium=repo&utm_campaign=nowe-firmy-mcp"><img src="assets/sponsors/prospekting.png" alt="Prospekting.pl — feed nowych firm z CEIDG do Google Sheets" height="56"></a>
</p>

---

## Test w 60 sekund

Klucz tworzysz w panelu (**API i MCP**), potem wywołujesz serwer `curl`-em:

```bash
export NF_KEY="nf_live_twoj_klucz"

curl -sS https://nowe-firmy.pl/api/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H "Authorization: Bearer $NF_KEY" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
```

Darmowy klucz zwraca **pięć** narzędzi (`firms:read`). Płatny zwraca dziesięć, z Mini-CRM.

Wyszukaj firmy z branży IT, które rozpoczęły działalność w ostatnich 7 dniach i podały telefon:

```bash
curl -sS https://nowe-firmy.pl/api/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H "Authorization: Bearer $NF_KEY" \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{
        "name":"search_new_companies",
        "arguments":{"pkdSections":["62"],"datePreset":"last7","hasPhone":true,"limit":5}}}'
```

Wynik jest w `result.structuredContent.companies[]`, razem z `count` i `hasMore`
(oraz `nextCursor` do kolejnej strony).

---

## Podłączenie klienta

### Claude Desktop

`~/Library/Application Support/Claude/claude_desktop_config.json` (macOS):

```json
{
  "mcpServers": {
    "nowe-firmy": {
      "type": "http",
      "url": "https://nowe-firmy.pl/api/mcp",
      "headers": { "Authorization": "Bearer nf_live_twoj_klucz" }
    }
  }
}
```

Zrestartuj Claude Desktop. W menu narzędzi powinny być narzędzia firmowe
(`search_new_companies`, `get_company_dossier`, `resolve_industry_pkd`, `get_market_facets`).

### Cursor

`.cursor/mcp.json` w katalogu projektu:

```json
{
  "mcpServers": {
    "nowe-firmy": {
      "url": "https://nowe-firmy.pl/api/mcp",
      "headers": { "Authorization": "Bearer nf_live_twoj_klucz" }
    }
  }
}
```

### n8n (bez klienta MCP)

Wystarczy node **HTTP Request** — serwer to czysty JSON-RPC:

```
POST https://nowe-firmy.pl/api/mcp
Content-Type: application/json
Authorization: Bearer <klucz>

{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{
  "name":"search_new_companies",
  "arguments":{"pkdSections":["62"],"hasEmail":true,"limit":5}}}
```

Gotowy workflow: [`examples/n8n/workflow.json`](examples/n8n/workflow.json).

Więcej klientów (Python, TypeScript) w [`examples/`](examples/).

---

## Przykładowe polecenia

Wklej do Claude, Cursora lub innego klienta MCP po podłączeniu serwera:

- „Znajdź firmy IT (`PKD 62`), które rozpoczęły działalność na Mazowszu w ostatnich 7 dniach i podały telefon.”
- „Pokaż firmy w mojej branży, które są zarejestrowane, ale **jeszcze nie rozpoczęły działalności** (najbliższe 30 dni).”
- „Otwórz dossier firmy o NIP `<nip>` i streść profil PKD.”
- „Zapisz 10 najlepszych trafień na listę Mini-CRM `Q1 outbound` i ustaw etap `TO_CONTACT`.”
- „Które województwa mają najwięcej nowych rejestracji w moim PKD w tym miesiącu?”

---

## Narzędzia

| Narzędzie | Scope | Co robi |
|---|---|---|
| `search_new_companies` | `firms:read` | Wyszukiwanie widocznych firm: fraza, PKD, branża, województwo, status, preset daty, dostępność kontaktu, paginacja kursorem |
| `get_company_dossier` | `firms:read` | Pełne dossier po `companyId`, NIP lub REGON, z opisem PKD i stanem CRM |
| `resolve_industry_pkd` | `firms:read` | Zamienia „biuro rachunkowe” albo „programista” na kody PKD i slugi branż |
| `get_market_facets` | `firms:read` | Statystyki bazy: łączna liczba, 16 województw, statusy CEIDG, działy PKD |
| `get_account_quota` | `firms:read` | Plan, dzienny limit, pozostałe wywołania i scope'y klucza |
| `list_crm_lists` | `crm:read` | Listy Mini-CRM, limity planu i zapisane widoki |
| `get_crm_list_companies` | `crm:read` | Firmy na liście z etapem, kolorem wiersza i notatką |
| `save_companies_to_crm_list` | `crm:write` | Dodaje do 50 firm (po ID lub NIP) do listy albo tworzy listę |
| `update_company_crm_lead` | `crm:write` | Ustawia etap lejka, kolor wiersza i notatkę (max 500 znaków) |
| `remove_companies_from_crm_list` | `crm:write` | Usuwa do 50 firm z listy |

Pełna referencja argumentów: [`docs/tools.md`](docs/tools.md).

**Zasoby MCP:** `nowefirmy://taxonomy/filters` (województwa, PKD, branże, statusy),
`nowefirmy://account/quota` (plan i limity).
**Prompty:** `daily_b2b_prospecting`, `prepare_cold_outreach`, `regional_market_snapshot`.

---

## Limity

| Plan | Wywołania narzędzi / dobę | Rekordów w odpowiedzi | Mini-CRM | Scope'y klucza |
|---|---|---|---|---|
| Darmowy | 50 | 5 | — | `firms:read` |
| Miesięczny | 500 | 50 | tak | `firms:read`, `crm:read`, `crm:write` |
| Roczny / Lifetime | 1 500 | 50 | tak | `firms:read`, `crm:read`, `crm:write` |

- Limit wywołań narzędzi: **25 na minutę** (i 60 żądań na minutę ogółem, razem z narzędziami).
- Nagłówki przy `tools/call`: `X-Quota-Daily-Limit`, `X-Quota-Daily-Remaining`;
  przy każdym żądaniu: `X-RateLimit-Limit`, `X-RateLimit-Remaining`.
- Przekroczenie kwoty dobowej zwraca błąd JSON-RPC `-32029`.
- Błąd narzędzia (`isError: true`) **zwraca** jednostkę kwoty — nie płacisz za błąd walidacji.
- Klucze API: 1 w planie darmowym, 5 w płatnych.

Szczegóły: [`docs/limits-and-plans.md`](docs/limits-and-plans.md).

---

## Dane: co to jest, a co nie

- **5 811 942** widocznych wpisów CEIDG (pomiar 2026-12-03), odświeżane codziennie o 7:00.
- **200–500** nowych rejestracji w typowy dzień roboczy (weekendy mniej).
- Serwer zwraca wyłącznie wpisy oznaczone jako widoczne w naszej procedurze RODO.
- **Dane kontaktowe są deklarowane przez przedsiębiorcę w CEIDG. Nie weryfikujemy ich.**
  Około **21%** wpisów deklaruje telefon lub e-mail — filtry pozwalają szukać tylko takich.
- Plan darmowy służy do **oceny**: 5 rekordów na wywołanie, nie do produkcyjnych procesów
  leadowych. Plany płatne zwracają do 50 rekordów i narzędzia Mini-CRM.
- Dostęp do pól jest egzekwowany po stronie serwera i różni się między planami.
- **`datePreset: "upcoming"`** zwraca firmy z datą rozpoczęcia między dziś a dziś + 30 dni —
  zarejestrowane, jeszcze nieotwarte. Okno jest ograniczone, żeby odciąć błędne daty z CEIDG
  (literówki typu 2923 albo 2040).

Model danych, statusy i RODO: [`docs/data-model.md`](docs/data-model.md).

---

## Najczęstsze pytania

**Czy jest oficjalne API CEIDG?**
Tak — `dane.biznes.gov.pl` (v3), darmowe, prowadzone przez państwo. Zwraca rekordy po NIP/REGON i
ograniczone wyszukiwanie. Ten serwer dokłada codziennie odświeżane lustro, filtry PKD / branży /
lokalizacji, firmy „upcoming” i transport MCP.

**Czy potrzebny jest klucz API?**
Tak. Darmowy klucz tworzysz w panelu (**API i MCP**): 50 wywołań narzędzi na dobę, 5 rekordów
w odpowiedzi.

**Czy działa z Claude Desktop i Cursorem?**
Tak — konfiguracja do wklejenia jest wyżej, a przykłady w Pythonie, TypeScripcie i n8n leżą
w [`examples/`](examples/).

**Czy znajdę firmy, które jeszcze nie rozpoczęły działalności?**
Tak, w oknie 30 dni: `datePreset: "upcoming"` zwraca firmy z datą startu od dziś do dziś + 30 dni.
To pole, którego większość baz leadowych nie wystawia.

**Czy telefony i e-maile są zweryfikowane?**
Nie. Są deklarowane przez przedsiębiorcę w CEIDG. Około 21% wpisów podaje telefon lub e-mail;
filtry pozwalają szukać tylko takich. Dane kontaktowe traktuj jako niezweryfikowane, dopóki nie
porozmawiasz z człowiekiem.

**To KRS czy CEIDG?**
Tylko CEIDG — jednoosobowe działalności. Spółki z KRS (sp. z o.o., S.A., osobowe) są poza
zakresem tego serwera.

**Jakie są limity?**
25 wywołań narzędzi na minutę i 60 żądań na minutę, plus dzienna kwota: 50 (darmowy), 500
(miesięczny), 1 500 (roczny/lifetime). Przekroczenie kwoty zwraca `-32029`; błędy walidacji nie
kosztują.

**Czy mogę używać danych komercyjnie?**
Dane opisują realne firmy, w wielu przypadkach osoby fizyczne. Używaj ich z podstawą prawną, nie
odsprzedawaj i nie kopiuj całego rejestru, respektuj opt-outy. Szczegóły:
[model danych i RODO](docs/data-model.md).

---

## Błędy

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| `401` | Brak, zły lub wygasły klucz | Utwórz klucz w **Panel → API i MCP** |
| `403` | Zablokowana organizacja albo niedozwolone `Origin` | Sprawdź status organizacji; klienci przeglądarkowi tylko z `nowe-firmy.pl` |
| Puste `tools/list` | Klucz nie ma ważnych scope'ów (stare klucze) | Utwórz nowy klucz — nowe dostają `firms:read` domyślnie |
| `-32029` | Wyczerpana kwota dobowa albo burst 25/min | Sprawdź `X-Quota-Daily-Remaining`; przy 0 poczekaj do kolejnej doby |
| `-32002` (HTTP 200) | Klucz nie ma scope'a narzędzia | Użyj klucza z `crm:read` / `crm:write` |
| `-32602` | Złe argumenty lub nazwa narzędzia | Sprawdź [`docs/tools.md`](docs/tools.md) |

Pełna lista: [`docs/errors.md`](docs/errors.md).

---

## Dokumentacja

- [Szybki start](docs/quickstart.md) — od zera do pierwszego wyniku
- [Referencja narzędzi](docs/tools.md) — każdy argument i kształt odpowiedzi
- [Model danych](docs/data-model.md) — pola CEIDG, statusy, maskowanie, RODO
- [Limity i plany](docs/limits-and-plans.md) — kwoty, nagłówki, klucze
- [Błędy](docs/errors.md) — kody JSON-RPC i zasady ponawiania

Dokumentacja techniczna (`docs/`) jest po angielsku — jeden język źródłowy, żeby wersje się nie
rozjeżdżały. Ten plik jest pełnym tłumaczeniem README.

## Wsparcie

Zgłoszenia i pytania o integrację: [issues](https://github.com/zordonintelligence/nowe-firmy-mcp/issues).
Bezpieczeństwo: [SECURITY.md](SECURITY.md) — nie otwieraj publicznego issue dla podatności.

## Licencja

Kod i przykłady: **MIT**. Dokumentacja: **CC BY 4.0**.
Wydawca: Zordon Intelligence sp. z o.o. (KRS 0001190915, NIP 7252358503).
