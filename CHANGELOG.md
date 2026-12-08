# Izomapa Komárova – přehled změn

## 8. 12. 2026 – načítání doplňků, Rallye a rozcestníky KČT

- Převzata původní izomapa [5eec31a](https://github.com/adamklatovsky/izomapa/commit/5eec31ab479f648c23607750efd56e372e275c3e). Volitelné doplňky mohou začít stahovat skripty až po kliknutí, při přiblížení, v určeném období nebo při otevření odkazu. Nadále lze zvolit načtení hned při otevření mapy.
- Ve zdrojích přibyl doplněk Rallye se sdílením virtuálních tratí, jízdou proti záznamu soupeře a vlivem povrchu i počasí na přilnavost. Doplněk Turistické trasy umí zobrazit rozcestníky KČT a kontroluje jejich zakrytí jednou za dvě sekundy. Komárov může obě možnosti využít po konfiguraci a ověření místních podkladů.
- Vykreslování vozidel rozlišuje, zda výhled zakrývá strom, budova nebo mostovka. Automatické počasí pro Komárov, vánoční výzdoba, sdílení a místní mapové vrstvy prošly kontrolami.
- Shodné jsou obě zdrojové scény, všech 1 020 dlaždic, ruční mosty a modely, popisky, místní vrstvy i vstupy MHD. V prohlížeči prošly místní karty, dvorek, doprava, počasí a mobilní sdílení. Ověřovací doplněk se načetl jednou po kliknutí.
- Prošlo 156 testů Pythonu a 16 sad JavaScriptu včetně testů Rallye. Osm volitelných testů závislých na Unixu, PHP nebo datech ukázkového města bylo přeskočeno. Dříve blokované testy stahování mapových podkladů se podařilo dokončit v běžném testovacím prostředí.

## 4. 12. 2026 – nástroje pro železniční mosty a volitelné doplňky

- Převzata původní izomapa [df4f8d9](https://github.com/adamklatovsky/izomapa/commit/df4f8d99f28a8be4dc1361778eda2bb59e38745f). Vykreslovací nástroj umí na železničních mostovkách kreslit pražce a kolejnice stejně jako na trati v terénu. Pro nové zobrazení je potřeba překreslit příslušné dlaždice. Toto vydání používá ověřené dlaždice s místními ručními mosty.
- Výpočet autobusových tras po silničním grafu lépe vybírá napojenou silnici směrem k zastávce mimo mapu. Testy pokrývají obousměrný průjezd i oddělené části sítě. Komárov dál používá své existující trasy z OpenStreetMap pro IDS JMK.
- Přibyly volitelné doplňky Ptáci a Rybáři včetně podkladů pro výběr rybníků a hledání rákosí. Kempům, lodím, nehodám a turistickým trasám lze podklady načítat po čtvercích podle pohledu. V mapě Komárova se tyto doplňky aktivují až po výběru a kontrole místních podkladů.
- Porovnáno všech 1 020 dlaždic, obě zdrojové scény, ruční modely, střechy, mosty, popisky, místní vrstvy a vstupy MHD. Z běžných souborů zveřejněné mapy se při sestavení změnily jen údaje o vydání. Prošlo 153 testů Pythonu a 15 sad JavaScriptu. Osm volitelných testů závislých na Unixu, PHP nebo datech ukázkového města bylo přeskočeno.
- V prohlížeči ověřeny místní karty a vrstvy, dvorek, sdílení, mobilní ovládání, sníh na zemi a doprava. Samostatná zkouška potvrdila, že se 5. prosince podle pražského času zapne vánoční vrstva a fungují její podzimní i zimní dlaždice.

## 2. 12. 2026 – sníh podle počasí v Komárově

- Panel Počasí, vítr a tříhodinový výhled srážek používají referenční bod přímo v Komárově (49,1754° s. š., 16,6230° v. d.). Při kontrole [Open-Meteo](https://open-meteo.com/en/docs) hlásilo pro dřívější technický střed mapy 0 cm a pro Komárov 1 cm. Odkaz na podrobnosti a stránka Data uvádějí stejnou polohu.
- Volba „Podle skutečného počasí“ použije zimní dlaždice obou čtverců i v okamžiku, kdy už nesněží. Mapa zobrazuje modelové údaje pro referenční bod. Ruční výběr období a sdílení nastaveného pohledu fungují dál.
- Převzata původní izomapa [0a7db95](https://github.com/adamklatovsky/izomapa/commit/0a7db9525a79c2742c52757bcbbb86504abc830a). Obsahuje přípravu štěrkového lože, pražců a kolejnic železnice, modely fotbalových branek a tenisových sítí, filtrování stromů na loukách podle výškopisu a volitelný doplněk s hráči. Tyto prvky vyžadují zvláštní přípravu místních podkladů a překreslení dlaždic nebo zapnutí doplňku.
- Shodné jsou obě zdrojové scény, všech 1 020 dlaždic i ruční modely, mosty, střechy, místní popisky, vrstvy a vstupy IDS JMK. Prošlo 143 testů Pythonu a 15 sad JavaScriptu. Osm volitelných testů závislých na Unixu, PHP nebo datech ukázkového města bylo přeskočeno. Kontrola počasí pokryla rozdíl mezi sousedními body modelu, sníh bez sněžení, odtání a ruční volby na počítači i mobilu.

## 1. 12. 2026 – přednost ručních výšek a přehled památek

- Převzata původní izomapa [a9c2ec7](https://github.com/adamklatovsky/izomapa/commit/a9c2ec757f19dd930a6ddf8aa40b330aa2fc63ac). Při přípravě scény má ručně zadaná výška v upřesnění budov přednost před automatickým měřením. Komín nebo stožár z OSM lze v ručních podkladech skrýt. Neplatné obrysy polí se před spojením opravují.
- Místní karta budovy odkazuje na nový přehled památek, který spravuje modely, frontu a snímky před a po úpravě. Fronta se spouští ručně. Na Windows přehled zvládne nedostupný nebo nespustitelný příkaz modeláře a zůstane funkční. Ovládání fronty bylo ověřeno na testovacích datech.
- Ve zdrojích jsou volitelné doplňky pro větrné elektrárny a ilustrační zobrazení dopravních nehod, souhrnná statistika a aktualizace nástroje pro hlášení. Nasazení Komárova používá dosavadní konfiguraci bez těchto doplňků a bez sběru statistiky.
- Vydání používá obě dosavadní ověřené scény a všech 1 020 dlaždic. Porovnány byly i ruční modely, střešní obrysy, mosty, popisky, tematické vrstvy a vstupy IDS JMK. Zůstaly zachované zdroje příběhů a sdílení míst.
- Prošlo 139 testů Pythonu a 14 sad JavaScriptu. Osm volitelných testů závislých na Unixu, PHP nebo datech ukázkového města bylo přeskočeno. V prohlížeči ověřeny místní odkazy u budov, vypnutá statistika, sníh na zemi, karty, vrstvy, sdílení a doprava.

## 30. 11. 2026 – nové podklady pro měření výšek a střech

- Převzata původní izomapa [62e768b](https://github.com/adamklatovsky/izomapa/commit/62e768b3db0ecea0d2aa2cf45f4d536b57ce83b2). Nástroje pro nové měření kombinují model povrchu DMP OK odvozený z leteckých snímků s modelem terénu DMR 5G. Starší laser DMP 1G slouží jako doplněk, například při kontrole staveb pod korunami stromů. [Technická zpráva ČÚZK](https://geoportal.cuzk.gov.cz/Dokumenty/TECHNICKA_ZPRAVA_K_DMP_OK.pdf)
- Měřicí nástroje umí vyrovnat rozdíl mezi povrchem a terénem podle silnic a použít rastr k odvození tvarů střech. Stahování na Windows rozbaluje listy do dočasné složky a ukládá hotový rastr až s jeho georeferenčním souborem. Zachováno místní omezení počtu paralelních úloh a kompatibilita s uloženými tabulkami.
- Vydání používá dosavadní ověřené podklady Komárova. Nový výškopis se použije až při samostatném přeměření a kontrole vybraných budov. Ruční půdorysy, výšky a tvary střech mají v přípravě přednost.
- Porovnány obě scény, všech 1 020 dlaždic, ruční podklady, popisky, tematické vrstvy a vstupy IDS JMK. Prošlo 130 testů Pythonu a devět sad JavaScriptu. Osm testů podmíněných Unixem, PHP nebo daty ukázkového města bylo přeskočeno. V prohlížeči prošly místní karty a vrstvy, sníh na zemi, sdílení, mobilní ovládání a doprava.

## 29. 11. 2026 – spolehlivější start mapy, hledání a MHD

- Převzata původní izomapa [8c2851e](https://github.com/adamklatovsky/izomapa/commit/8c2851ee9d987dfb5ceb33ef33679c9bc159c13e). Pokud nedorazí základní mapová data, místo nekonečného načítání se ukáže vysvětlení a tlačítko „Zkusit znovu“. Hledání adres i jízdní řády mohou po výpadku stáhnout data znovu. Po načtení adres se doplní výsledky pro rozepsaný dotaz.
- Noční spoje před půlnocí a po ní se vybírají podle platnosti jízdního řádu pro den odjezdu. Výjimka při posouvání mapy nezastaví další vykreslování. Kresby stromů u cest mají verzi v adrese a velké plochy doplňků při vykreslování využívají oddělené plátno.
- Veřejné rozhraní sypačů si krátce pamatuje i výpadek zdroje ŘSD, aby další dotaz nemusel čekat na nový pokus. Původní izomapa přidala podobné chování ke svému rozhraní letadel. Komárov dál používá vlastní rozhraní s časem poslední polohy letadla.
- Do zdrojů přibyly nástroje pro měření tvaru střech, stromy z ortofota, skály, tenisová hřiště a závory. Nové doplňky pro kempy, turistické trasy, lodě, pole a vláček jsou ve zdrojích. Vydání využívá ověřené podklady Komárova a tyto doplňky neaktivuje. Ruční půdorysy, tvary střech a nasměrování hřebenů mají před laserovým odhadem přednost.
- Porovnány obě zdrojové scény, všech 1 020 dlaždic, ruční modely, popisky, tematické vrstvy, vánoční podklady a data IDS JMK. Ověřeny také sníh na zemi, mobilní celá obrazovka, karta radnice a výběr či sdílení míst.
- Prošlo 120 testů Pythonu a devět sad JavaScriptu. Pět volitelných testů přeskočilo podmínky závislé na Unixu, PHP nebo zvláštních vstupních datech ukázkového města. Prohlížečové zkoušky potvrdily nápravu po simulovaném výpadku, jízdní řády, místní vrstvy a dosavadní chování mapy.

## 28. 11. 2026 – plynulejší vykreslování a spolehlivější načítání

- Převzata původní izomapa [469884e](https://github.com/adamklatovsky/izomapa/commit/469884ef627ff97102ae3eb338cc20324953e1c1). Při animaci vozidel a chodců se stromy a mostovky vyhledávají podle číselných klíčů. Trasy sypačů se promítnou do mapy při načtení a v dalších snímcích se používají hotové souřadnice.
- Po výpadku stahování dat čtverce se je mapa může pokusit načíst znovu. Chyba v jednotlivém snímku nezastaví animace. Na minimapě se správně ukončí přetahování i při přerušení dotyku.
- Výpočet jízdního řádu pro včerejšek a zítřek pracuje s pražským datem i na přelomu měsíce nebo roku. S velkým jízdním řádem pracuje bez rozbalení celého seznamu délek cest. Cestující na nástupištích dostávají údaje o spojích i při skryté vrstvě Doprava.
- Nástroje pro budoucí sestavování lépe zpracují prázdné čtverce, dílčí ruční podklady, české kódování a chyby stahování. Přibyla podpora doplňkových zdrojů v patičce a návody v původním projektu. Komárov dál uvádí místní zdroje na stránce Data.
- Při sloučení zůstaly zachované ruční půdorysy a doplněné stavby Komárova i přehled akcí v kartě radnice. Porovnány obě zdrojové scény, všech 1 020 dlaždic, místní modely, popisky, tematické vrstvy a vstupy IDS JMK. Vydání používá stávající ověřené mapové podklady.
- Prošlo 43 testů Pythonu a pět sad JavaScriptu. V prohlížeči ověřeny opakované načtení po chybě HTTP 503, karta bez souřadnic, MHD při skryté dopravě a trasy sypačů. Prošly také místní vrstvy, karta radnice, sdílení, mobilní ovládání, sníh na zemi, vánoční vrstva a čas poslední polohy letadla.

## 27. 11. 2026 – sníh na zemi podle skutečného počasí

- Při zapnuté volbě „Podle skutečného počasí“ mapa použije zimní dlaždice, pokud model pro střed Komárova hlásí kladnou výšku sněhu na zemi. Padající sníh se dál zobrazuje podle právě probíhajících srážek. Po odtání nebo vypnutí automatického režimu se vrátí vybrané období.
- V panelu Počasí je nově modelová výška sněhu v centimetrech. Pokud chybí, zobrazí se pomlčka. U volby automatického počasí je vidět, kdy sníh přebírá vzhled mapy. Zdroj je doplněný na stránce Data. [Dokumentace Open-Meteo](https://open-meteo.com/en/docs)
- Porovnány obě scény, všech 1 020 dlaždic, ruční úpravy, tematické vrstvy a vstupy MHD. Prošlo 34 testů Pythonu a čtyři sady JavaScriptu. V prohlížeči ověřeny sníh na zemi bez sněžení, návrat po odtání, ruční volby, sdílení a místní vrstvy. Vydání vychází z původní izomapy [4399075](https://github.com/adamklatovsky/izomapa/commit/439907531596e76f8530c050b597103f88b07c59).

## 27. 11. 2026 – oprava zobrazení skutečného počasí

- Při zapnuté volbě „Podle skutečného počasí“ mapa vykresluje polojasno a zataženo odlišně. Při oddálení se mění mraky, při přiblížení zůstává vidět změna osvětlení.
- Přepnutí ročního období už automatický režim nevypíná. Pokud Open-Meteo uvádí sněžení a nenulové srážky, sněží i při zobrazení jarních nebo letních dlaždic. Výslovná volba automatického režimu se pamatuje po obnovení stránky. Ruční volby počasí a výhled srážek na tři hodiny zůstávají dostupné. [Dokumentace Open-Meteo](https://open-meteo.com/en/docs)
- Porovnány obě zdrojové scény, všech 1 020 dlaždic, ruční úpravy, tematické vrstvy a vstupy MHD. Prošlo 34 testů Pythonu a čtyři sady JavaScriptu. V prohlížeči ověřeny vykreslení oblačnosti, déšť, sněžení, mlha, zapamatování režimu, místní vrstvy, sdílení a panel sledovaného letadla. Vydání vychází z původní izomapy [4399075](https://github.com/adamklatovsky/izomapa/commit/439907531596e76f8530c050b597103f88b07c59).

## 27. 11. 2026 – čas poslední polohy sledovaného letadla

- Po výběru letu panel ukazuje čas poslední hlášené polohy v českém čase a průběžně aktualizované stáří údaje. Veřejný server předává referenční čas odpovědi [adsb.lol](https://adsb.lol/) a mapa od něj odečítá stáří polohy z hlášení.
- Opakovaná odpověď, starší poloha ani dočasná nedostupnost zdroje údaj neomladí. Pokud u letu zatím žádný ověřitelný čas nepřišel, panel zobrazí „Čas polohy není k dispozici“.
- Na mobilu se panel vejde vedle tlačítek přiblížení a nad lištu ročních období. Ověřeno od šířky 320 px v prohlížeči.
- Porovnány obě zdrojové scény, všech 1 020 dlaždic, ruční úpravy, tematické vrstvy a vstupy MHD. Prošlo 34 testů Pythonu, čtyři sady JavaScriptu a zkoušky sledování letadla, sdílení a místních funkcí v prohlížeči. Vydání vychází z původní izomapy [4399075](https://github.com/adamklatovsky/izomapa/commit/439907531596e76f8530c050b597103f88b07c59).

## 26. 11. 2026 – živá letadla a vykreslování dopravy

- Převzata původní izomapa [4399075](https://github.com/adamklatovsky/izomapa/commit/439907531596e76f8530c050b597103f88b07c59). Po výběru letu se zobrazuje název typu podle [ICAO Doc 8643](https://www.icao.int/operational-safety/doc-8643-aircraft-type-designators/search), pokud zdroj dodá odpovídající kód. Typ se doplní i v okamžiku, kdy přijde v dalším hlášení.
- Svislá linka a kroužek na terénu ukazují, nad kterým místem letadlo právě je. Poziční světla reagují na směr letu a výstražný maják a strobo blikají i ve dne.
- Čísla linek a názvy čtvrtí se při animaci používají z mezipaměti. Chodce může při vykreslování skrýt i velké vozidlo. Převzaté přichycení autobusů k silnici slouží jízdním řádům s vlastními tvary tras. Komárov používá ověřené místní trasy IDS JMK z OSM.
- Porovnány obě zdrojové scény, všech 1 020 dlaždic, ruční úpravy, tematické vrstvy a vstupy MHD. Na stránce Data přibyl odkaz na zdroj ICAO.
- Prošlo 34 testů Pythonu a čtyři sady JavaScriptu. V prohlížeči ověřeny typ z pozdějšího hlášení, značka na terénu, denní i noční světla a výběr letadla kliknutím i dotykem. Prošly také názvy ulic, sdílení míst, mobilní ovládání, doprava a místní vrstvy.

## 24. 11. 2026 – názvy ulic a úpravy MHD

- Převzata původní izomapa [508b2a9](https://github.com/adamklatovsky/izomapa/commit/508b2a90b280741e91b9c79e5ae47b7b5dad09ca). Po přiblížení se názvy vykreslují podél ulic. Při výběru místa pro text mají přednost hlavní ulice a popisky se vyhýbají ovládání i značkám místních vrstev. Zapíná je stávající volba **Popisky**. Podklady doplněny pro 162 úseků v severním a 51 úseků v jižním čtverci.
- Vyhledávací pole má tlačítko pro vymazání dotazu a výsledků. Funguje klávesnicí i dotykem a po vymazání vrátí kurzor do pole.
- Autobus na konečné čeká v mapě poslední tři minuty před odjezdem a na stanovišti se před odjezdem ukáže nejvýš jeden autobus. Směr vozidla lépe odpovídá vozovce u krátkých odbočení k zastávkám. Chodci a světla vozidel se ořezávají podle siluety stromů.
- Dlaždice mají vlastní verzi podle čtverce a ročního období. Po dílčím překreslení lze dál využít mezipaměť ostatních čtverců. Při přepnutí plánovaného Dornychu se správně kombinují základní a plánované dlaždice. Podpora cedulí směrem k sousedním mapám je součástí upstreamu. V Komárově je zatím bez nakonfigurovaných sousedů.
- Obě zdrojové scény, všech 1 020 dlaždic, ruční úpravy, tematické vrstvy a vstupy MHD jsou shodné. Prošlo 30 testů Pythonu a čtyři sady JavaScriptu. V prohlížeči ověřeny názvy ulic, hledání, chování MHD, použití správných verzí dlaždic, sdílení míst a stávající mobilní ovládání, počasí a vrstvy.

## 23. 11. 2026 – pole, potoky a kruhové objezdy

- Převzata původní izomapa [66a51d6](https://github.com/adamklatovsky/izomapa/commit/66a51d60fd93f0042e290de691b5964ed6f44f55). Při výjezdu z kruhového objezdu už auta nečekají na přednost určenou pro vjezd.
- Podle cest a ortofota ČÚZK se původních 40 bloků orné půdy rozdělilo na 64 polí. U 37 polí pomáhá snímek odhadnout barvu porostu. Stejná barva i směr řádků teď pokračují přes šev mapových čtverců.
- Čtyři úseky podzemních toků se kreslí přerušovaně a nezobrazují animovanou vodu. Oprava souřadnic popisků je součástí sestavování. Popisky v Komárově už byly ve správné poloze.
- Při další přípravě lze vyřadit duplicitní budovy, přičemž zůstávají v platnosti seznam i ruční půdorysy Komárova. Mezipaměť ortofota rozlišuje snímky podle polohy a rozměrů.
- Porovnáno všech 1 020 dlaždic. Aktualizováno 324 dlaždic terénu a náhledy pro všechna roční období. Obě zdrojové scény, ruční budovy a střechy, mosty, vánoční dlaždice, popisky, místní vrstvy a vstupy MHD i vlaků byly ověřeny proti předchozímu vydání.
- Prošlo 30 testů Pythonu a čtyři sady JavaScriptu. V prohlížeči ověřeny přednost na kruhovém objezdu, sdílení míst, mobilní ovládání, počasí, plánovaný Dornych, cestující na nástupištích, dvorek a sypače.

## 20. 11. 2026 – cestující na nástupištích, kolony a zimní údržba

- Původní izomapa [01ddc30](https://github.com/adamklatovsky/izomapa/commit/01ddc303b4603ca5008cf1ea92f695b3c3d266d8) přidává cestující u vlaků, plynulejší kolony před semafory a přejezdy a živé sypače ŘSD.
- Cestující jsou součástí vrstvy **Lidé** a při přiblížení se objevují v čase zastavení vlaku podle jízdního řádu. V Komárově používají potvrzené zastávky z místních dat CIS JŘ. Při průjezdu nebo na oříznutém konci trasy se cestující nevykreslí.
- Přepínač **Sypače ŘSD (živě)** kreslí dostupná vozidla a trasy zimní údržby za posledních 12 hodin uvnitř území mapy. Oranžová je zásah a šedá pojezd. Vrstva vychází z [mapy ŘSD](https://udrzba.rsd.cz/) pro dálnice a silnice I. třídy. Může být prázdná, pokud zdroj v oblasti nehlásí vozidla nebo trasy. Zdroj a legenda jsou také na stránce Data.
- Obě scény, všech 1 020 dlaždic, ruční modely, mosty, místní popisky, vrstvy a jízdní řády MHD i vlaků byly porovnány s předchozím vydáním. Beze změny zůstala i data pro sdílení vybraného místa.
- Prošlo 30 testů Pythonu a čtyři sady JavaScriptu. V Chromu ověřeny skutečné zastávky v jízdním řádu, chování kolony na hranici úseků, přepínač sypačů s testovacími daty a dosavadní vrstvy, počasí, mobilní ovládání a sdílení. Postup zveřejnění kontroluje i odpověď živého zdroje ŘSD.

## 20. 11. 2026 – sdílení vybraného výřezu

- Tlačítko Sdílet na telefonu i počítači vytvoří odkaz na appflow.art/komarov se středem výřezu, přiblížením, ročním obdobím a denní dobou. Pokud je otevřená karta místa, odkaz ji po otevření obnoví. U aktivního plánovaného Dornychu zachová také jeho podobu.
- Veřejná stránka předá údaje odkazu do vložené mapy i po změně fragmentu v otevřené kartě prohlížeče. Zápis nastavení Frameru je v souboru web/framer-sdileni.js. Starší souřadnicové odkazy zůstávají funkční.
- V čistých oknech Chromu ověřeny karty Hrnčku, plánovaného Dornychu a budovy na Hněvkovského 587 se shodnou polohou a přiblížením. Ověřeny mobilní nabídka sdílení, kopírování při její nedostupnosti a sdílení bez otevřené karty. Prošlo 30 testů Pythonu a tři sady JavaScriptu.
- Porovnání potvrdilo shodu obou zdrojových scén, všech 1 020 dlaždic, místních popisků, vrstev a MHD. Vydání vychází z původní izomapy [16201ae](https://github.com/adamklatovsky/izomapa/commit/16201ae0c3c8a20c11f171d0959eacc7b20f392b).

## 19. 11. 2026 – samostatná mapa a celá obrazovka

- Veřejná stránka /komarov ve Frameru používá celý dostupný výřez pro mapu. Hlavička a patička z portfoliové šablony byly odpojeny od této stránky.
- Tlačítko Celá obrazovka na telefonu přepíná nativní režim v obou směrech. Kde jej prohlížeč neposkytuje, tlačítko otevře návod k přidání mapy na plochu a nabídne samostatný odkaz z vložené stránky.
- Vlastní favicon, ikony pro plochu a náhled odkazu vycházejí z motivu mapové značky nad řekou a letního výřezu Komárova. Veřejný odkaz má český název Izometrický Komárov a popis místní mapy.
- Ověřeno v Chromu na počítači a v emulaci telefonu včetně nativního fullscreen režimu, návratu, návodu při nedostupném fullscreen API a dosavadních vrstev a karet. Prošlo 30 testů Pythonu a tři sady JavaScriptu.
- Porovnání potvrdilo shodu obou zdrojových scén a všech 1 020 dlaždic i dat MHD a místních popisků a vrstev. Vydání vychází z původní izomapy [16201ae](https://github.com/adamklatovsky/izomapa/commit/16201ae0c3c8a20c11f171d0959eacc7b20f392b).

## 19. 11. 2026 – mapa na mobilu

- Ve Frameru používá veřejná stránka na užších displejích pružnou šířku a přizpůsobuje výšku mapy prostoru pod navigací. V emulaci iPhonu se tak zobrazuje v měřítku 1:1 místo zmenšeného rozložení o šířce 1 200 px.
- Mapa má větší dotykové prvky pro vyhledávání, vrstvy a počasí. Na telefonu lze klepnutím mapu přiblížit i oddálit. Spodní lišta je čitelná i při šířce 320 px a mobilní ovládání funguje na podporovaných telefonech otočených na šířku.
- Ověřeno v prohlížeči při emulaci iPhonu, Androidu, šířky 320 px a orientace na šířku, také na počítači. Kontrola zahrnula vyhledávání Hrnčku, kartu místa, přepínače, předpověď srážek, obě podoby Dornychu a Jižanský dvorek. Prošlo 30 testů Pythonu a tři sady JavaScriptu.
- Porovnání potvrdilo shodu obou zdrojových scén, všech 1 020 dlaždic, místních vrstev, popisků a podkladů MHD. Vydání vychází ze stejné revize původní izomapy [16201ae](https://github.com/adamklatovsky/izomapa/commit/16201ae0c3c8a20c11f171d0959eacc7b20f392b).

## 18. 11. 2026 – údržba webu

- Převzata revize původní izomapy [16201ae](https://github.com/adamklatovsky/izomapa/commit/16201ae0c3c8a20c11f171d0959eacc7b20f392b). Web se při sestavení skládá z hlavní šablony, pěti souborů CSS a osmnácti souborů JavaScriptu. Výsledná stránka se shoduje s předchozím vydáním Komárova, takže zůstává stejné ovládání i vzhled.
- Porovnání souborů potvrdilo shodu obou scén, všech 1 020 dlaždic včetně vánoční výzdoby a plánovaného Dornychu, místních podkladů, popisků, vrstev a dat MHD.
- Prošlo 30 testů v Pythonu, tři sady v JavaScriptu a kontroly v Chromu na počítači i v mobilním zobrazení. Ověřeny byly mimo jiné místní karty, dvorek, počasí, obě podoby Dornychu, vánoční výzdoba, deštníky a chování aut v simulaci.

## 17. 11. 2026 – automatické zveřejňování mapy

- Denní kontrola ve 20:30 může zveřejnit nové vydání na [appflow.art/komarov](https://appflow.art/komarov) po ověření místní mapy a potvrzení zdrojů v soukromém Gitu.
- Wrangler nahraje sestavení do zkušebního nasazení Cloudflare Pages. Na produkci přejde po kontrole vykreslení, přepínačů vrstev, počasí, stránky Data, zdrojového archivu a rozhraní pro aktuality a letadla.
- Zkušební nasazení 936 souborů vydání 2026-11-17-fa6c57e prošlo kontrolou. Ověřena byla také stávající produkční mapa a přeskočení již zveřejněné verze. Služba poloh letadel při části kontrol dočasně vrátila prázdný seznam.

## 17. 11. 2026 – deštníky a přesnější parkování

- Původní izomapa přešla z revize `5ec15a3` na [b93ca4d](https://github.com/adamklatovsky/izomapa/commit/b93ca4d2ed96ac3020505766aa2ee1e3a4181bad).
- Při dešti má část chodců barevné deštníky. Jejich kresba se přepíná společně s počasím.
- Generátor přebírá z podkladů OSM typ a orientaci parkoviště. Podél ulic kreslí podélná, kolmá nebo šikmá stání podle dostupných údajů. U podzemních, střešních a patrových parkovišť vynechává auta na zemi. Počet zaparkovaných aut se v severním čtverci změnil z 3 075 na 2 601, v jižním z 2 426 na 2 416.
- Přibyly volitelné doplňky **Letiště** a **Najdi to**. Jejich místní zapojení vyžaduje konfiguraci. Styl hangárů v generátoru má jiné hodnoty než vlastní fasády Komárova.
- Obě zdrojové scény se mimo parkování shodují s předchozím vydáním. Zachovány jsou ruční fasády, budovy, střechy, mosty, popisky a místní vrstvy. Shodují se také data MHD a všech 160 vánočních dlaždic. Porovnání všech 1 020 dlaždic našlo 393 shodných a 627 změněných po překreslení. Sestavení vyžadovalo zpracování textur a zmenšených dlaždic po pruzích kvůli paměti.
- Prošlo 30 testů v Pythonu a tři sady v JavaScriptu. V Chromu prošla kontrola místních funkcí na počítači i mobilu včetně deště s deštníky, variant Dornychu, vánoční výzdoby a simulace dopravy.

## 16. 11. 2026 – vánoční trhy na Mariánském náměstí a cyklisté

- Na Mariánském náměstí přibyl vánoční strom a dva dřevěné stánky s občerstvením. Vrstva **Vánoční výzdoba** se v podzimním nebo zimním pohledu automaticky zapíná od 5. do 23. prosince 2026 podle času v Praze. Lze ji zapnout ručně i před začátkem trhů. Přesné rozmístění modelů na náměstí je orientační. Hodinu rozsvícení a datum odstranění stromu zatím zdroj neuvádí. Akce je ve vrstvě **Chystané akce** i v kartě radnice. [Zápis Rady MČ Brno-jih, bod 16](https://jih.brno.cz/documents/9763073/13818785/Zapis-z-jednani-Rady-GDPR-verze-34_2026_11_04.pdf/d807d912-6d40-2797-9869-e49366025169#page=10)
- Převzata původní izomapa [5ec15a3](https://github.com/adamklatovsky/izomapa/commit/5ec15a36b867bbabaaf5bbac0e00a4b5ffb88138). Chodci už nechodí po vnitřním prstenci kruhových objezdů. Cyklisté přibyli na cyklostezkách a vybraných cestách z dostupných dat Overture. Dodatečné značené trasy se při tomto vydání z Overpassu nepodařilo stáhnout.
- Upstream přidal volitelné doplňky, nástroje pro přípravu a schvalování 3D modelů památek a nastavení rozlišení. Komárov používá dosavadní rozlišení a vlastní modely. Při sloučení zůstaly ruční výšky, obrysy střech a režim plánované podoby Dornychu.
- Shoduje se všech 860 původních dlaždic, geometrie obou scén mimo vánoční modely, vyhledávání a data MHD. Přibylo 160 průhledných dlaždic výzdoby. Po paměťovém limitu běžného převodu byly vytvořeny po jednotlivých dlaždicích. Prošlo 26 testů v Pythonu, tři sady v JavaScriptu a kontroly v Chromu včetně obou sezónních variant a přechodu přes datum zahájení v pražském časovém pásmu.

## 15. 11. 2026 – podpora vánoční výzdoby

- Původní izomapa přešla z revize `a053a43` na [0c0faa9](https://github.com/adamklatovsky/izomapa/commit/0c0faa916b425b3871aa32c4137c503e5a97ae1f). Přidala samostatnou vánoční vrstvu pro stromy, stánky a kluziště. Umí podzimní a zimní vzhled, automatické zapnutí v nastaveném období i ruční vypnutí.
- Přepínání vánočních dlaždic je zapojené do místního řízení ročních období a verzování dlaždic. Komárov zatím nemá zadané polohy výzdoby, proto se přepínač v běžném vydání skryje a zkušební kulisy zůstávají pouze v testovací kopii.
- Upstream převzal opravu zastavování na semaforech. Zachovali jsme místní opravu z předchozího vydání a ověřili zastavení i rozjezd auta v simulaci.
- Obě nově sestavené geometrické scény se shodují s předchozím vydáním. Generátor do nich navíc zapisuje tři prázdné seznamy pro výzdobu. U jižního čtverce proběhla kontrola geometrie bez opakovaného sestavení textur kvůli dostupné paměti. Všech 860 vydaných dlaždic, obě podoby Dornychu, data MHD, popisky a místní vrstvy se shodují podle kontrolních součtů.
- Prošlo 20 testů v Pythonu, dvě sady v JavaScriptu a kontrola Komárova v Chromu na počítači i mobilu. V oddělené kopii jsme vykreslili zkušební výzdobu, porovnali vzorky podkladové kresby a ověřili automatické zapnutí v listopadu a lednu, vypnutí v červenci a ruční přepínání.

## 14. 11. 2026 – chodci, semafory a hřiště

- Původní izomapa přešla z revize `d37658b` na [a053a43](https://github.com/adamklatovsky/izomapa/commit/a053a434336dbcfbf1b4f9580118b154cff6dfd6).
- Při přiblížení se po chodnících, pěších zónách, schodech, parkových cestách a náměstích pohybují ilustrační postavy. V obou čtvercích je dohromady 1 172 pěších úseků z dat Overture Maps a 13 pěších ploch. Další chodníky se odvozují z uliční sítě.
- Auta v simulaci zastavují před červenou. Podklad obsahuje 56 bodů sdružených do 27 skupin křižovatek a přechodů. Výstražníky u přejezdu přes sousední koleje se ovládají společně. Zobrazené cykly semaforů jsou simulované.
- Hřiště mají 3D houpačky, prolézačky, skluzavky a workoutové vybavení. Výřez OpenStreetMap obsahuje 30 dětských a 7 workoutových hřišť a 7 samostatně evidovaných prvků. Chybějící vybavení se rozmísťuje podle velikosti a tvaru plochy, takže poloha a typ některých prvků jsou orientační. [OpenStreetMap](https://www.openstreetmap.org/copyright)
- Odkazy na sousední izomapy už po přechodu nezvýrazňují střed cílové obce. Komárov v tomto vydání nemá nastavené sousední mapy. Generátor rozlišuje velikost popisků obcí a místních částí tam, kde vychází z adres ČÚZK. Podklady Komárova dál obsahují tři názvy čtvrtí z Overture. Při opakovaném sestavení lze přeskočit nezměněné čtverce. Sestavení předtím obnoví úplnou kresbu Dornychu, aby šly znovu připravit obě podoby i s již vykresleným okolím. Zpracování ortofota zvládá i neúplné dlaždice na okraji.
- Porovnali jsme obě scény, dlaždice všech ročních období i obou podob Dornychu, 4 653 karet staveb, 3 253 položek vyhledávání a místní vrstvy, zvířata a podklady IDS JMK. V obou scénách přibyly pouze modely hřišť. Z 860 dlaždic se kontrolním součtem shoduje 236 a po překreslení se změnilo 624. Prošlo 20 testů v Pythonu a dvě sady v JavaScriptu. V Chromu jsme ověřili zastavení a rozjezd auta u semaforu, ovládání chodců a místní funkce na počítači i v mobilním zobrazení.

## 12. 11. 2026 večer – denní doba a přesnější adresy

- Aktualizována původní izomapa z revize `34b7b03` na [d37658b](https://github.com/adamklatovsky/izomapa/commit/d37658b1c5205771e485e821cf28058c08268435).
- Režim **Podle skutečného času** počítá polohu Slunce ze souřadnic Komárova. Ruční změna denní doby na mobilu vypne skutečný čas. Sdílené odkazy zachovávají soumrak i noc.
- U 210 staveb doplněna část obce do adres bez názvu ulice podle ČÚZK. Změna je v kartě budovy i ve vyhledávání. Zobrazení názvů čtvrtí se v Komárově řídí stávajícími daty Overture, nová záloha z ČÚZK platí pro mapy, kde tyto čtvrti chybí.
- Tři kaple se zobrazují pod vlastním názvem. Název **Kaple Vzkříšení** u kostela sv. Jiljí je místní oprava podle [Památkového katalogu NPÚ](https://iispp.npu.cz/mis_public/documentDetail.htm?id=1616733).
- Generátor nově umisťuje střešní nástavbu jen na vybraný díl dominanty a ošetřuje samostatné dominanty bez věží i čtverce bez obytných ulic.
- Starý a nový generátor sestavily obě geometrické scény shodně s vydanou mapou. Při této kontrole jsme vynechali přepočet textur a světelných map, který na tomto počítači narazil na dostupnou paměť. Všech 860 vydaných dlaždic se shoduje podle kontrolního součtu. Zachovány ruční modely, střechy, mosty, místní karty, vrstvy, data MHD i zvířata. Prošlo 20 testů v Pythonu, dvě sady testů v JavaScriptu a kontrola mapy v Chromu na počítači i v mobilním zobrazení.

## 12. 11. 2026 – ikony vrstev a ovládání

- Hrnček se na mapě zobrazuje po zapnutí vrstvy **Jídlo a pití**. Karta kavárny a její dohledání podle názvu zůstávají dostupné.
- Podniky rozlišují příbor, šálek, půllitr a sklenka. Další značky znázorňují památku, sochu, událost, stavbu nebo vyhlídku. Legenda používá stejné symboly u bodových vrstev.
- Tlačítka **Datové vrstvy** a **Počasí** mají kromě textu ikonu vrstev a slunce.
- Ověřena veřejná služba GIS Brna pro bodové záznamy NDIC. Vrací aktuální i plánované události, termíny a typ omezení. Odkaz je na stránce Data a zdroje. Pro použití v samostatné veřejné mapě je potřeba ověřit podmínky převzetí. [Katalog GIS Brna](https://gis.brno.cz/ost/edas/public/3c5ff253-35f3-4ac0-86ab-db9e06586552)
- Původní izomapa je stále na revizi [34b7b03](https://github.com/adamklatovsky/izomapa/commit/34b7b03ffd69e544e0f2ce7a9bcf93985d8da773). Porovnáno všech 860 dlaždic, obě zdrojové scény, dopravní data a místní podklady. Ověřeno v prohlížeči na počítači a mobilu.

## 11. 11. 2026 večer – přednost na kruhových objezdech

- Aktualizována původní izomapa z revize 3ffc9ab na [34b7b03](https://github.com/adamklatovsky/izomapa/commit/34b7b03ffd69e544e0f2ce7a9bcf93985d8da773).
- Auta dávají při vjezdu na kruhový objezd přednost vozům na okruhu. Z původní silniční sítě byly rozpoznány čtyři objezdy, jejich 20 úseků na okruhu a 20 napojení. Geometrie silnic zůstává stejná.
- Nový prohlížeč podporuje značky sousedních izomap, které mohou přenést přiblížení a roční období. V Komárově zatím nejsou přidané konkrétní sousední mapy. Původní projekt také upravil kredit a odkaz na dobrovolný příspěvek autorovi.
- Porovnali jsme všech 860 dlaždic, obě zdrojové scény, místní příběhy, vrstvy, zvířata a data MHD. V prohlížeči prošla kontrola kruhového objezdu, odkazu na zkušební sousední mapu i dosavadních místních funkcí na počítači a mobilu.

## 11. 11. 2026 – vyhlídky, srážky a kavárny

- **Jižanský dvorek** má pět značek u laviček, tabulí a přístřešku mimo oplocené výběhy. Karty popisují výhled a odkazují na polohu v OpenStreetMap. Ve vyhledávání je dvorek i jednotlivá místa. Pohyb 31 figurek zůstává součástí mapy. [Jižanský dvorek](https://biotopbrno.cz/jizansky-dvorek.php)
- **Počasí** ukazuje tři hodinové úhrny srážek od nejbližší celé čtvrthodiny. Úhrny se počítají z modelových patnáctiminutových dat. Pokud pro hodinu chybí část dat, panel zobrazí pomlčku. [Open-Meteo](https://open-meteo.com/en/docs)
- **Hrnček** má trvalou značku s názvem při přiblížení u konečné tramvaje 12. Karta doplňuje nabídku vlastní pražírny, české prvenství v hlasování European Coffee Trip Awards 2026 a odkazy na Instagram a program na smsticket. K vydání se nepodařilo veřejně ověřit žádný nadcházející termín. [Pražírna Hrnček](https://www.liskafe.cz/) · [Výsledky hlasování](https://europeancoffeetrip.com/awards2026-results/) · [Program](https://www.smsticket.cz/mista/6998-hrncek-brno)
- **Jídlo a pití** doplňuje Rebio Ponávka na Svatopetrské a Bistro Od Vedle v sousední Trnité. Vinotéka Roučí má úplnou adresu a odkaz na profil. Vinotéka Na Hasičce je dál dohledatelná ve stejné vrstvě. [Rebio Ponávka](https://rebio.cz/ponavka/) · [Bistro Od Vedle](https://www.bistroodvedle.cz/) · [Vinotéka Na Hasičce](https://vinotekanahasicce.cz/)
- **Kontrola vydání** porovnala všech 860 dlaždic, obě zdrojové scény, figurky, ostatní vrstvy, místní karty a data MHD. Značky, hodinové úhrny a dřívější funkce prošly kontrolou v prohlížeči na počítači i na mobilu.

## 11. 11. 2026 – pohyb zvířat, počasí a ovládání mapy

- **Datové vrstvy** jsou pod tlačítkem vedle vyhledávání. Panel je po otevření mapy sbalený. Zapnuté vrstvy při sbalení zůstávají zobrazené. V panelu je legenda a odkaz na zdroje.
- **Počasí** má vlastní tlačítko. Přehled ukazuje modelovou teplotu, pocitovou teplotu, vítr a jeho směr, srážky, vlhkost a čas údaje. Odkaz otevírá podrobnosti pro souřadnice mapy. Ruční volby počasí pro vzhled mapy jsou dostupné pod názvem Vzhled počasí. [Open-Meteo](https://open-meteo.com/en/docs)
- **Jižanský dvorek** je součástí běžného pohledu při přiblížení. Devět skupin zastupuje 31 figurek, které se pomalu pohybují ve vymezené části dvorku. Kliknutím se otevře karta druhu. Při zapnutém omezení pohybu v prohlížeči jsou figurky statické. Počet a polohy jsou ilustrační. [Jižanský dvorek](https://biotopbrno.cz/jizansky-dvorek.php)
- **Původní izomapa** byla sloučena po revizi [3ffc9ab](https://github.com/adamklatovsky/izomapa/commit/3ffc9aba2feaeed37a4b706f6bedc84001c7277f). Přibylo přidání mapy na plochu z nabídky nápovědy, plynulejší posun vozidel a jejich popisky nad vozidly, úspornější noční kreslení, vylepšené mobilní ovládání a rychlejší tvorba dlaždic s kontrolou nedokončeného renderu.
- **Kontrola vydání** porovnala všech 860 dlaždic, obě zdrojové scény, vyhledávání, MHD a původní místní popisky. V prohlížeči prošly nové panely na počítači i mobilu, zvířata, karty míst a přepínání denní a noční podoby Dornychu.

Při další aktualizaci se vychází z větve `komarov-lokalni`. Nová revize původní izomapy se slučuje s touto větví. Před přepnutím vydání se porovnají zdrojové scény, dlaždice a místní data s posledním vydáním a ověří se mapa v prohlížeči. Změny se zapisují sem a ukládají do soukromého repozitáře.

## 11. 11. 2026 – stavby, památky a místní život

Vydání navazuje na místní revizi `5415776` a původní izomapu [98c4421](https://github.com/adamklatovsky/izomapa/commit/98c4421fd2fad0ae5ed2d53d63afb244c1592d7a).

### Co přibylo v mapě

- **Stavby v realizaci.** Všech 26 ploch se šrafuje oranžově a v místě je symbol jeřábu. Kliknutí do plochy nebo na symbol otevře kartu. Jeřáb značí projekt v realizaci, jeho poloha je ilustrační. [Brno Brzo](https://data.brno.cz/datasets/87078374aef145fa8492c76dfd335201)
- **Plánované stavby.** Nové barvy oddělují 16 veřejných či městských záměrů, 25 soukromých záměrů a jeden z participativního rozpočtu. Pod stejným přepínačem zůstává ruční model Dornychu jako 26. soukromá značka. Ostatní projekty mají evidovanou plochu a odkaz na dostupné podklady. [Co bude, Brno?](https://cobude.brno.cz/)
- **Památky.** Z 36 karet má 27 oficiální plochu ochrany a 19 navíc zlatý obrys u okapů spárovaných budov. U kostela sv. Jiljí se nadále otevírá původní příběh. Karty odkazují na podrobnosti a případné fotografie v Památkovém katalogu. [Mapa památkové péče](https://gis.brno.cz/mapa/pamatkova-pece/)
- **Počasí.** V horní části panelu je modelová teplota, stav počasí, vítr a čas údaje. Obnova každých 15 minut, při výpadku se poslední údaj označí. Ruční režimy počasí zůstávají dostupné. Výpočet denního osvětlení používá souřadnice Brna. [Open-Meteo](https://open-meteo.com/en/docs)
- **Chystané akce.** Vlastní přepínač, značky podle místa a chronologický seznam. Místní pozvánky doplňuje výřez kalendáře TIC BRNO pro příštích 60 dní. Při vydání je v přehledu 20 akcí. Při výpadku je k dispozici snímek dat a ukončené akce se skryjí. [Akce TIC BRNO](https://data.brno.cz/datasets/mestobrno::akce-events)
- **Radnice Brno-jih.** Karta budovy a vyhledání podle názvu otevřou údaje úřadu, akce radnice, rozbalitelné aktuality, úřední desku a kontakty. Aktuální titulky se načítají z webu městské části, u místních oznámení jsou doplněna stručná shrnutí a odkazy. [MČ Brno-jih](https://jih.brno.cz/)
- **Jídlo a pití.** 23 karet z Komárova a blízkého okolí. Místa lze hledat názvem a nabídka odkazuje na web nebo veřejný lístek, pokud je dohledatelný. Soupis vychází z mapových bodů a místních zdrojů. U některých provozů byla dohledatelná jen základní nabídka či typ provozu. Body se zastaralou adresou, nesouvisejícím webem nebo nepotvrzeným provozem nejsou vydávané za ověřené podniky.
- **Jižanský dvorek.** Při přiblížení se zobrazí devět vlastních pixelových figurek. Každá má kartu s informací o zvířeti. Výběh je odvozený z mapy a rozmístění figurek přibližné. [Jižanský dvorek](https://biotopbrno.cz/jizansky-dvorek.php)
- **Data a zdroje.** Doplněny zdroje nových vrstev i přehled možností pro další rozšíření. [Brno 2000 – Data](https://brno2000.cz/data)

### Zachované úpravy a ověření

- Beze změny jsou obě zdrojové scény, 860 dlaždic včetně varianty Dornychu, 23 místopisných karet, ručně upravené stavby, střechy, mosty a data MHD. Nové vrstvy se kreslí nad izomapou.
- Ověřeno v prohlížeči na aktuálním vydání. Kontrola pokrývá zobrazení počasí, legendu a karty staveb, památkový obrys a příběh kostela, vyhledání radnice a podniku, rozbalení úřední aktuality, seznam akcí, figurky ve výběhu a stránku Data.
- Místní popisky jsou v `assets/komarov-mistni.json`. Snímek akcí a úředních titulků lze obnovit příkazem `python -m nastroje.komarov_mistni`. Při obnově dat památek použij `python -m nastroje.komarov_vrstvy --scenes <složka build>`, následně `python build_html.py`.

## 10. 11. 2026 – památky, drobná architektura a stavební projekty

Vydání navazuje na původní izomapu [98c4421](https://github.com/adamklatovsky/izomapa/commit/98c4421fd2fad0ae5ed2d53d63afb244c1592d7a) a místní revizi `6f6deb8`.

### Vrstvy a zdroje

- **Památky** přidávají 31 chráněných objektů ve stávajícím výřezu. Karta uvádí druh ochrany a rejstříkové číslo, u kostela sv. Jiljí je připojený dosavadní příběh. [Mapa památkové péče](https://gis.brno.cz/mapa/pamatkova-pece/)
- **Sochy a drobná architektura** přidávají 109 bodů, například sochy, pamětní desky, kašny a kříže. Karta uvádí dostupné údaje o autorovi, dataci, materiálu a adrese. Záznamy výslovně vedené jako interiérové nebo s poznámkou o odstranění či zániku jsou vynechané. [Objekty drobné architektury](https://data.brno.cz/datasets/0df6fffba75c41ea919c480c975cdbf7)
- **Stavby v realizaci** ukazují 26 projektů, **Plánované stavby** dalších 42 a budoucí podobu Dornychu. Obrysy ukazují evidovaný rozsah projektu oříznutý na výřez. Stav odpovídá snímku městských dat z 10. listopadu. [Co bude Brno](https://data.brno.cz/datasets/87078374aef145fa8492c76dfd335201)
- Přepínače mají vlastní symboly a společnou legendu. Kliknutí na symbol otevře kartu s dostupnými údaji a odkazy. Stránka **Data a zdroje** uvádí data podkladů, poskytovatele a odkazy. Vrstvy jsou při otevření vypnuté a načítají se z vydání mapy.

### Dornych a zachování místních úprav

- Přepínač **Plánované stavby** zapíná původní ruční model Dornychu, jeho noční světla a místopisný příběh. Vrstva **Stavby v realizaci** ukazuje rozestavěný projekt jako bod a obrys. Podklad s vypnutým modelem vychází ze stávající mapy staveniště a zachycuje její časový snímek. [Projekt Dornych](https://dornych.cz/)
- Zachovány obě zdrojové scény, ruční stavby, mosty, střechy, všech 23 místopisných karet a podklady MHD. Z 800 původních dlaždic zůstalo 740 v hlavní mapě beze změny a kopie 60 původních dlaždic se používají v plánované variantě. Hlavní varianta těchto 60 dlaždic má v místě Dornychu kresbu bez budoucích budov.

### Ověření a sestavení

- Ověřeno sedm přepínačů, legenda, památková karta, obě karty Dornychu, model v létě, v zimě i v noci a stránka Data. Prošly stávající automatické testy Pythonu i JavaScriptu.
- Při nové stavbě dlaždic `postav.sh` vytvoří obě varianty Dornychu. Při samostatné obnově podkladů spusť `python -m nastroje.komarov_vrstvy` a `python build_html.py`.

## 10. 11. 2026 – hranice katastru, záplavy a hluk

Vydání navazuje na původní izomapu `98c4421` a místní revizi `9f4268b`.

- Přepínač **Hranice katastru Komárova** kreslí zlatou čáru podle městského záznamu katastru 611026. Zobrazuje skutečné úseky hranice v mapovém výřezu.
- Přepínač **Záplavová území** zobrazuje tři modré odstíny pro Q5, Q20 a Q100. Fialová přerušovaná čára vyznačuje hranici aktivní zóny. Podklady města a Povodí Moravy mají datum exportu 9. 11. 2026.
- Přepínač **Hluk 2022** ukazuje osm pásem od 50–54 po 85–89 dB. Jde o strategickou mapu ukazatele Lden (den, večer a noc) za rok 2022.
- Legenda zobrazuje barvy a vysvětlivky právě zapnutých vrstev. Odkaz **Data a zdroje** vede na stránku s původními datovými sadami, daty a licencemi. Nové vrstvy jsou po otevření vypnuté a po zapnutí se čtou z místního vydání.
- Zachované ruční modely, mosty, střechy, popisky a 23 místopisných karet používají původních 800 dlaždic a původní mapové podklady včetně jízdních řádů. V prohlížeči ověřeny přepínače, legenda, přiblížení, návrat ze stránky Data a příběh kostela sv. Jiljí.
- Vrstvy jsou oříznuté na dva stávající výřezy a pro zobrazení zjednodušené. Hluk je dlouhodobý model. Záplavová vrstva ukazuje vymezená území, nikoli aktuální stav vody.
- Oba spouštěče otevírají nové vydání na stálé místní adrese `http://127.0.0.1:8766/`. Původní port 8765 používají starší procesy.
- Pro novou kopii městských dat spusť `python -m nastroje.komarov_vrstvy` a potom `python build_html.py`. Hotová data jsou ve vydání dostupná i bez připojení k městskému katalogu.

## 10. 11. 2026 – oprava spuštění

- Dříve poslaný spouštěč `Spustit-aktualni-mapu.cmd` a spouštěč vedle mapy z 6. listopadu nyní otevírají aktivní vydání z disku G:. Aktivní vydání určuje `aktualni-verze.txt`.
- Opakované spuštění použije už běžící server, pokud obsluhuje stejné vydání.
- Původní místní adresa `http://127.0.0.1:8765/` obsluhuje aktuální vydání. V levém panelu je vidět datum a verze izomapy.

## 10. 11. 2026 – izomapa 98c4421

Převzato z původní izomapy od revize `b9d2d81` po [`98c4421`](https://github.com/adamklatovsky/izomapa/compare/b9d2d81...98c4421).

### Doprava a ovládání

- Ve vyhledávání lze najít zastávky. Po kliknutí se otevře karta s odjezdy a cíli spojů. Export obsahuje 119 zastávek. Doplnily se chybějící časy na mezizastávkách a vozy čekající na konečných.
- Do mapy přibyly vlaky podle celostátního jízdního řádu. Export má 871 průjezdů po železničních trasách v mapě. Soupravy mají navazující vozy a dají se vybrat jako celek.
- Auta respektují jednosměrky, kruhové objezdy, rychlostní limity a intenzitu podle sčítání ŘSD. Na železničních přejezdech čekají také autobusy a tramvaje.
- Přibyly modely dodávek, kamionů s návěsem, popelářských aut a traktorů. Auta na parkovištích se řadí podle uliček.
- Letadla se načítají z ADS-B přes adsb.lol. Mobilní zobrazení používá méně náročnou vrstvu efektů a na šířku uvolňuje prostor skrytím minimapy. Vložený odkaz na mapu může přenést otevřený pohled na příslušné místo.

### Budovy, terén a kresba

- Výchozí barvy střech vycházejí z ortofota a u části budov se dopočítal směr hřebene z laserových dat. Typy budov se zpřesnily podle RÚIAN.
- Ortofoto zpřesňuje hranice zeleně a zpevněných ploch. Přibylo vykreslení potoků, komínů a potrubí.
- Mostovky a nájezdy navazují přes okraje výřezů. Železniční mosty a tunely mají vlastní kresbu. Stromy a budovy přesněji zakrývají projíždějící vozidla.
- V noci se rozsvěcují celá okna a výstražníky přejezdů. Déšť a padající sníh se při volbě skutečného počasí řídí srážkami.

### Zachované místní úpravy

- Porovnáno 74 ručně upravených objektů, 115 střech, 7 mostů a 23 místopisných karet včetně zdrojů. Kresba kostela sv. Jiljí, ruční modely a půdorysy staveb i popisky byly přeneseny z vydání 6. listopadu.
- Zachován rozsah Komárova a okolí ve dvou výřezech i místní napojení MHD IDS JMK na trasy z OpenStreetMap. U jedné střechy je výslovně nastaven sedlový tvar, aby se při novém výpočtu nezměnil.
- Ověřeno otevření mapy v prohlížeči, vyhledání příběhu kostela, zimní zobrazení, karta odjezdů na Zvonařce a úplnost 800 dlaždic.

### Rozsah dat

- MHD a vlaky jsou zobrazené podle plánovaných časů. Na úsecích, kde se zastávky nepodařilo propojit, se vozidla nezobrazují. Podrobnosti jsou v `kontrola-mhd.json`.
- Letadla vyžadují přístup k internetu. Podpora stád je součástí nástroje a vyžaduje místní podklady o pastvinách. Svíčky se v nástroji kreslí na evidovaných hrobech, kterých je v tomto výřezu nula.

## 6. 11. 2026 – druhá etapa místních úprav

- Kostel sv. Jiljí získal vlastní model, popisek, příběh a zdroje. U domů v okolí Lužné, Slunné, Potoční, Pompovy a Lomené se upravily směry hřebenů. Lužná 598 má plochou střechu.
- Zpřesněna radnice Brno-jih, GiTy, koleje bratří Žůrků a bývalý Internát India, Saunička, škola a Sluníčko na Tuháčkově, Ponávka A4 a Domeq.
- Druhá etapa doplnila ruční modely a popisky u Zvonařky, Vaňkovky, Wannieck Gallery, Vlněny, Paláce Trnitá, Triniti, hotelu Clarion, Dorn, projektu Dornych a dalších míst. Zpřesnily se mosty přes Svratku a Svitavu. Úprava Lužné 519 byla na přání odložena.
