# Pilot poznámek k rozhraní Izomapy

Lokální review pomůcka se zapíná parametrem `?review=1`. Otevře panel, dovolí vybrat prvek a uložit poznámku v prohlížeči. Pomůcka nepřenáší data automaticky, nepoužívá účet ani síť.

## Spuštění na skutečné lokální sestavě

V úplném checkoutu otevřeném v Git Bash spusťte `sh ./setup.sh` (Python 3.9+, Node 18+; skript vytvoří `.venv`, nainstaluje uvedené Python/Node balíčky a Playwright Chromium). Pak `sh ./postav.sh` provede běžnou úplnou stavbu z `mesto.json` a potřebných dat; u již připravených dat lze `sh ./postav.sh render` použít jen pro scény, vykreslení a web. Pro dokončení jsou nutné také vstupy a meziprodukty města, včetně `assets/`, `data_all/`, `build/` a dlaždic; úplná stavba část dat stahuje z externích zdrojů. Poté spusťte `npm run nahled` a otevřete lokální adresu s `?review=1&reviewVersion=$(git rev-parse --short HEAD)`. Samostatné `python build_html.py` pouze sestaví stránku z již existujících vstupů a není náhradou za chybějící mapová data. Štítek revize jen odděluje lokální sady poznámek; automaticky neověřuje shodu s produkcí.

Pro reprodukovatelnou kontrolu přenosu spusťte `node tests/ui-review-transfer-smoke.cjs` (Node 20+ a lokální Chrome; nastavte `CHROME_BIN` a `SD_ISOLATED_CHROME=1` v izolovaném prostředí). Test používá skutečný HTML dialog a JS této větve na malé lokální testovací scéně, ale nestahuje ani nesestavuje mapové dlaždice.

## Přenos mezi profily

1. V obou profilech otevřete stejnou obrazovku s `?review=1&reviewVersion=<zkrácený git SHA>`. Použijte stejnou hodnotu revize.
2. V prvním profilu otevřete poznámky a zvolte **Exportovat soubor**.
3. Předejte stažený JSON příjemci přes soukromý kanál.
4. Ve druhém profilu zvolte **Importovat soubor**. Import se odmítne, pokud štítek revize nesouhlasí nebo je soubor neplatný.
5. Po vyřešení poznámky proveďte nový export a vraťte soubor původnímu profilu; ten importem obdrží novější stav.

Každá změna stavu poznámky zvýší její revizi. Opakovaný import stejné revize je bezpečný. Starší záznamy se přes novější nepřepíšou; shodné číslo revize s odlišným obsahem se zachová jako lokální kolize a oznámí se. Poznámky ke zmizelým kotvám zůstávají v seznamu jako **Kotva chybí**. Chybný nebo nesprávně označený soubor nic nemění.

Bez `reviewVersion` funguje místní jednorevizní pilot, ale export/import je vypnutý. Soubor může obsahovat interní poznámky; předávejte ho pouze přes soukromý kanál. Neimportujte neověřené soubory.
