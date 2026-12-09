# Místní pilot poznámek k rozhraní

Změna se skládá s webem v `web/sestav.py` a hotová HTML stránka vzniká v `build_html.py`. Použij ji v existujícím checkoutu se sestavenými mapovými podklady:

1. V kořeni repozitáře spusť `python build_html.py`. Tím se z aktuálních šablon vytvoří `site/index.html` bez přerenderování dlaždic.
2. Spusť `npm run nahled` a otevři `http://localhost:8000/index.html?review=1`. Bez parametru `?review=1` zůstává vstup do revizního režimu skrytý.
3. Zvol **Připomínky → Vybrat prvek**, klikni na ovládací prvek a ulož poznámku. Otevři dialog znovu, poznámku můžeš vyřešit nebo znovu otevřít. Při výběru ji zruší **Escape** nebo tlačítko **Zrušit výběr**.

Pro oddělení revizí můžeš přidat nepovinné `reviewVersion`. V kořeni Gitu spusť `git rev-parse --short HEAD` a jeho výstup připoj k místní adrese, například `http://localhost:8000/index.html?review=1&reviewVersion=9a099e8`. Poznámky s různými hodnotami se ukládají do oddělených místních seznamů na stejném originu. Bez tohoto parametru funguje jednorevizní pilot. Aplikace sama neověřuje, zda označení odpovídá zdrojům ani živému nasazení.

Poznámky se ukládají jen do localStorage tohoto prohlížeče a původu; neposílají se do služby. Nejsou sdílené s účtem ani synchronizované mezi zařízeními.
