# Izomapa Komárova – přehled změn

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
