# Místní pilot poznámek k rozhraní

Změna se skládá s webem v `web/sestav.py` a hotová HTML stránka vzniká v `build_html.py`. Použij ji v existujícím checkoutu se sestavenými mapovými podklady:

1. V kořeni repozitáře spusť `python build_html.py`. Tím se z aktuálních šablon vytvoří `site/index.html` bez přerenderování dlaždic.
2. Spusť `npm run nahled` a otevři `http://localhost:8000/index.html?review=1`. Bez parametru `?review=1` zůstává vstup do revizního režimu skrytý.
3. Zvol **Připomínky → Vybrat prvek**, klikni na ovládací prvek a ulož poznámku. Otevři dialog znovu, poznámku můžeš vyřešit nebo znovu otevřít. Při výběru ji zruší **Escape** nebo tlačítko **Zrušit výběr**.

Poznámky se ukládají jen do localStorage tohoto prohlížeče a původu; neposílají se do služby. Pilot je zatím neoznačuje verzí návrhu. Před přepnutím na jinou revizi místní poznámky smaž, aby se neslily záznamy z více verzí.
