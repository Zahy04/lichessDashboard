"""
Modul pro generování textových hodnocení a souhrnů pro dashboard.
Obsahuje funkce, které interpretují číselné statistiky do lidsky čitelné podoby.
@generated: [partially] Gemini 2025-12-12: prompt:
vytvoř seznam šachových hodnocení podle techto metrik
"""


def rate_opening_overall(score):
    """gives word evaluation on opening"""
    score = round(score, 2)
    if score > 0.5:
        return (
            "✅ Skvělá práce! Po úvodní fázi máte v<br>"
            f"průměru {score} bodu náskok před soupeřem<br><br>"
        )
    if score > -0.5:
        return (
            "⚖️Není to špatné. Z úvodní fáze obvykle<br>"
            "vycházíte zhruba stejně <br>"
            f"jako soupeř ( {score} bodu).<br><br>"
        )
    return (
        "🚨 Musíme zapracovat na tvých úvodních tazích!<br>"
        f"Po úvodní fázi míváš ztrátu {score} bodu na soupeře.<br><br>"
    )


def rate_opening(opening, color):
    """word evaluation of the opening"""
    val = round(opening[1]["eval"], 2)
    opening_name = opening[0]

    if val > 1:
        return (
            f"✅ <i>{opening_name} ({color})</i><br>"
            "Tohle je pro vás silný začátek. Před střední fází hry<br>"
            f"máte obvykle solidní výhodu ({val} bodu), kterou <br>"
            "dokážete proměnit v nadprůměrné procento výher.<br><br>"
        )

    if val > 0.5:
        return (
            f"✅ <i>{opening_name} ({color})</i><br>"
            "Skvělá práce! Podařilo se vám získat solidní<br>"
            f"úvodní výhodu před střední hrou (vedou {val} bodu).<br><br>"
        )

    if val > -0.5:
        return ""

    if val > -1:
        return (
            f"🚨 <i>{opening_name} ({color})</i><br>"
            "Tohle zahájení by mohlo vyžadovat trochu práce!<br>"
            "Do 15. tahu máte tendenci se dostávat do špatné pozice<br>"
            f"a kvůli tomu prohráváte hry.({val} bodu)<br><br>"
        )

    return (
        f"🚨 <i>{opening_name} ({color})</i><br>"
        "Je čas se učit! V průměru jste před střední<br>"
        f"hrou v horší pozici než váš soupeř ({val} bodu)<br><br>"
    )


def opening_summary(evals, white_df, black_df):
    """generates opening summary"""
    intro = "<b>Interpretace:</b><br><br>"
    all_games = (
        "<b>Tvoje průměrné skóre po 15 tazích hry:</b><br><br>"
        + rate_opening_overall(evals["all_eval"])
    )
    white_games = "<b>S bílými figurami:</b><br><br>" + rate_opening_overall(
        evals["white_eval"]
    )
    black_games = "<b>S černými figurami:</b><br><br>" + rate_opening_overall(
        evals["black_eval"]
    )
    openings = "<b>Vaše oblíbená zahájení:</b><br><br>"
    for opening in white_df.iterrows():
        openings = openings + rate_opening(opening, "bílý")
    for opening in black_df.iterrows():
        openings = openings + rate_opening(opening, "černý")

    return intro + all_games + white_games + black_games + openings


def capitalization_summary(num_of_games, won_games, benchmark):
    """generates summary for capitalizaion"""
    percentage = round(won_games / num_of_games * 100) if num_of_games != 0 else 0
    dif = percentage - benchmark
    intro = (
        "<b>Interpretace:</b><br><br>"
        "Kapitalizace výhod vyjadřuje, <br>"
        "jak dobře proměňujete výhody, které <br> "
        "získáte na začátku hry, ve výhry.<br><br>"
        f"Z {num_of_games} her, kde jste měli významnou výhodu,<br>"
        f"jste vyhráli {won_games} z nich ({percentage}%).<br>"
        "S postupným zlepšováním byste se měli snažit<br>"
        "proměnit všechny své poziční výhody ve výhry.<br><br>"
    )

    if dif > 5:
        val = (
            "✅ Jste v proměňování výhodných pozic ve<br>"
            "výhry lepší než většina hráčů ve vašem ratingovém<br>"
            "rozmezí."
        )
    elif dif > -5:
        val = (
            "⚠️ <b>Solidní standard</b><br>"
            "Vaše schopnost dotahovat partie odpovídá<br>"
            "vašemu aktuálnímu ratingu. Neděláte zbytečné<br>"
            "hrubky, ale je zde prostor pro zpřesnění techniky<br>"
            "koncovek, abyste vyhrávali častěji."
        )
    else:
        val = (
            "🚨 <b>Pozor na ztrátu koncentrace</b><br>"
            "Často 'pouštíš soupeře z lopaty'. Vaše úspěšnost<br>"
            "je nižší než průměr ve vašem ratingovém rozmezí.<br>"
            "Když máte vyhráno, zpomalte a hrajte na jistotu.<br>"
            "Nedejte soupeři šanci na taktický zvrat"
        )

    return intro + val


def resourcefulness_summary(num_of_games, unbeaten_games, benchmark):
    """generates resourcefulness summary"""
    percentage = round(unbeaten_games / num_of_games * 100) if num_of_games != 0 else 0
    dif = percentage - benchmark
    intro = (
        "<b>Interpretace:</b><br><br>"
        "Vynalézavost odráží vaši schopnost vyhrávat<br>"
        "nebo remizovat hry v situacích, kdy se<br>"
        "nacházíte v nevýhodě<br><br>"
        f"Z {num_of_games} kde byl váš soupeř v určitém<br>"
        "okamkžiku ve výhodě jste dokázali vyhrát nebo<br>"
        f"remizovat {unbeaten_games} ({percentage}%) her,<br>"
        "kde měl váš soupeř v určitém okamžiku výhodu.<br><br>"
    )
    if dif > 5:
        val = (
            "✅ Často jste schopni najít skryté zdroje a<br>"
            "protihru, abyste vyhráli nebo remizovali hry i<br>"
            "přes svou horší pozici.<br>"
        )
    elif dif > -5:
        val = (
            "⚠️ <b>Standardní výkon</b><br>"
            "Vaše schopnost bránit horší pozice odpovídá<br>"
            "vaší úrovni. Občas se vám podaří zázračná záchrana,<br>"
            "ale většinou výhoda soupeře rozhodne.<br>"
            "Soustřeďte se na hledání patových motivů."
        )
    else:
        val = (
            "🚨 <b>Prostor pro zlepšení</b><br>"
            "Máte tendenci partie vzdávat příliš brzy nebo<br>"
            "pod tlakem děláte rychlé chyby.<br>"
            "Zkuste hledat komplikace a nevzdávat se,<br>"
            "dokud soupeř opravdu nedá mat."
        )

    return intro + val


def endgame_summary(stats):
    """genearates endgame summary"""
    if not stats:
        return "Žádná data pro koncovky."

    total = stats.get("total_count", 0)
    win_pos = stats.get("winning_count", 0)

    total_wr = stats.get("total_win_rate", 0)
    winning_wr = stats.get("winning_win_rate", 0)
    losing_wr = stats.get("losing_win_rate", 0)

    dominance_rate = round(win_pos / total * 100) if total > 0 else 0

    intro = (
        "<b>Interpretace:</b><br><br>"
        "Analýza sleduje vaši techniku v<br>"
        "závěru hry a schopnost udržet<br>"
        "výhodu získanou ve střední hře.<br><br>"
        f"Celková úspěšnost: <b>{total_wr}%</b><br>"
        f"Dominance: v <b>{dominance_rate}%</b> her jdete<br>"
        "do koncovky v lepším postavení.<br><br>"
    )

    lines = []

    if dominance_rate > 50:
        if winning_wr < 60:
            lines.append(
                "❌ <b>Promarněná převaha</b><br>"
                f"Ačkoliv v {dominance_rate}% případů máte<br>"
                "v koncovce navrch, nedaří se vám<br>"
                "tyto partie vyhrávat. Soupeř vás<br>"
                "v technické fázi často přehraje.<br>"
            )
        else:
            lines.append(
                "✅ <b>Herní dominance</b><br>"
                f"Skvělé! V {dominance_rate}% her si nesete<br>"
                "výhodu do koncovky a většinou ji<br>"
                "dokážete proměnit ve vítězství.<br>"
            )
    else:
        lines.append(
            "⚠️ <b>Těžké začátky</b><br>"
            f"Pouze v {dominance_rate}% her jdete do<br>"
            "koncovky s výhodou. Často musíte<br>"
            "dohánět manko ze střední hry.<br>"
        )

    lines.append("<br>")

    if winning_wr >= 75:
        lines.append(
            "✅ <b>Přesné zakončení</b><br>"
            f"V {winning_wr}% případů s výhodou už<br>"
            "nedáte soupeři šanci. Vaše práce<br>"
            "s pěšci a králem je precizní.<br>"
        )
    elif winning_wr < 50:
        lines.append(
            "❌ <b>Technické chyby</b><br>"
            f"Úspěšnost {winning_wr}% ve vyhraných<br>"
            "stavech značí, že pouštíte výhru<br>"
            "zbytečnými paty nebo hrubkami.<br>"
        )
    else:
        lines.append(
            "⚠️ <b>Standardní technika</b><br>"
            f"Vyhráváte {winning_wr}% lepších pozic.<br>"
            "Zkuste více studovat teoretické<br>"
            "koncovky pro vyšší jistotu.<br>"
        )

    lines.append("<br>")

    if losing_wr > 20:
        lines.append(
            "✅ <b>Houževnatý obránce</b><br>"
            f"Dokážete zachránit {losing_wr}% her,<br>"
            "kde jste už prohrávali. Skvělý cit pro<br>"
            "hledání patů a skrytých zdrojů.<br>"
        )
    else:
        lines.append(
            "❌ <b>Rychlý konec</b><br>"
            f"V nevýhodě zachráníte jen {losing_wr}%.<br>"
            "Zkuste bojovat déle a hledat<br>"
            "komplikace i v horší pozici.<br>"
        )

    return intro + "".join(lines)


def winrate_summary(win_rates):
    """Generates winrate summary"""
    all_wr = win_rates["all_win_rate"] * 100
    white_wr = win_rates["white_win_rate"] * 100
    black_wr = win_rates["black_win_rate"] * 100

    def get_status(wr):
        if wr > 55:
            return "✅"
        if wr >= 45:
            return "⚠️"
        return "❌"

    lines = []

    status_all = get_status(all_wr)
    lines.append(f"<b>{status_all} Celková bilance: {all_wr:.1f}%</b><br>")

    if status_all == "✅":
        lines.append(
            "Tvé výsledky ukazují na vysokou úroveň herní<br>"
            "dominance. Dokážeš efektivně trestat chyby<br>"
            "soupeřů a udržet si psychickou výhodu napříč<br>"
            "různými fázemi partie. Tvůj herní styl je<br>"
            "pravděpodobně velmi nepříjemný pro hráče stejné<br>"
            "úrovně.<br>"
        )
    elif status_all == "⚠️":
        lines.append(
            "Nacházíš se ve vyrovnané zóně. Většina tvých partií<br>"
            "končí v ostrých soubojích, kde rozhodují maličkosti.<br>"
            "Máš solidní základy, ale pro další růst bude potřeba<br>"
            "eliminovat drobné nepřesnosti, které tě dělí od stabilně<br>"
            "kladné bilance.<br>"
        )
    else:
        lines.append(
            "Aktuální čísla signalizují krizové období. Pravděpodobně<br>"
            "se potýkáš s únavou nebo ti nesedí současný repertoár <br>"
            "zahájení."
        )

    lines.append("<br><br>")

    status_white = get_status(white_wr)
    lines.append(f"<b>{status_white} Strategie za bílé: {white_wr:.1f}%</b><br>")

    if status_white == "✅":
        lines.append(
            "Jako bílý jsi vysoce efektivní agresor. Dokážeš diktovat<br>"
            "tempo hry hned od prvních tahů a tvůj přechod do střední<br>"
            "hry bývá plynulý. Soupeři pod tvým tlakem často chybují<br>"
            "dříve, než stačí dokončit vývin.<br>"
        )
    elif status_white == "⚠️":
        lines.append(
            "Tvá hra bílými je korektní, ale možná až příliš opatrná.<br>"
            "První tah ti dává právo útočit, ale ty se často spokojíš<br>"
            "s udržením rovnováhy. Zkus experimentovat s o něco<br>"
            "odvážnějšími variantami, které více prověří soupeřovu<br>"
            "přípravu.<br>"
        )
    else:
        lines.append(
            "Ztrácíš výhodu prvního tahu neobvykle rychle. Pravděpodobně<br>"
            "se dostáváš do pozic, které ti nejsou blízké, nebo tvá <br>"
            "zahájení nejsou dostatečně propracovaná. Soupeř tě jako <br>"
            "černý přehrává dříve než se stihneš zorientovat.<br>"
        )

    lines.append("<br><br>")

    status_black = get_status(black_wr)
    lines.append(f"<b>{status_black} Defenziva za černé: {black_wr:.1f}% </b><br>")

    if status_black == "✅":
        lines.append(
            "Hra za černé je tvou tajnou zbraní. Máš skvělý cit<br>"
            "pro protiútok a dokážeš zneutralizovat výhodu bílého<br>"
            "s obdivuhodným klidem. Tvá schopnost vyhrávat z<br>"
            "papírově horších pozic svědčí o silné houževnatosti.<br>"
        )
    elif status_black == "⚠️":
        lines.append(
            "Jako černý bojuješ statečně. Dokážeš přečkat úvodní<br>"
            "nápor soupeře a dostat hru do vyrovnané koncovky. Pro<br>"
            "zvýšení win-rate by to chtělo najít v repertoáru více<br>"
            "variant, které ti dovolí hrát na výhru, nejen na remízu.<br>"
        )
    else:
        lines.append(
            "Obrana černými figurami je momentálně tvou největší slabinou. <br>"
            "Často se ocitáš ve stísněných pozicích bez jasného plánu, což <br>"
            "vede k postupnému materiálnímu nebo pozičnímu úpadku. Zaměř se <br>"
            "na studium základních obranných schémat.<br>"
        )

    return "".join(lines)


def tactics_summary(tactics, benchmarks, group_name):
    """Generates tactics summarry."""
    if not tactics or not benchmarks:
        return "Žádná data pro taktiku."

    u_blund = tactics.get("user_avg_blunder", 0)
    o_blund = tactics.get("opp_avg_blunder", 0)
    b_blund = benchmarks[2]
    intro = (
        "<b>Interpretace:</b><br><br>"
        "Srovnání vaší taktické přesnosti<br>"
        "oproti soupeřům i benchmarku<br>"
        f"skupiny ({group_name}).<br><br>"
        f"Vy: <b>{u_blund:.1f}</b> | Soupeři: <b>{o_blund:.1f}</b><br>"
        f"Benchmark: <b>{b_blund:.1f}</b> (hrubek/hru)<br><br>"
    )

    lines = []

    if u_blund <= b_blund:
        lines.append(
            "✅ <b>Oproti benchmarku</b><br>"
            "Vedete si lépe než průměrný<br>"
            "hráč vaší úrovně. Vaše hra<br>"
            "je čistší a bezpečnější.<br>"
        )
    else:
        lines.append(
            "❌ <b>Oproti benchmarku</b><br>"
            "Děláte více chyb, než je<br>"
            "v této skupině běžné.<br>"
            "Zde zbytečně ztrácíte body.<br>"
        )

    lines.append("<br>")

    diff = o_blund - u_blund

    if diff > 0.2:
        lines.append(
            "✅ <b>Vy vs. Soupeři</b><br>"
            "Hrajete přesněji než vaši soupeři.<br>"
            "Svou aktivitou vytváříte tlak<br>"
            "a <b>nutíte soupeře k chybám</b>,<br>"
            "které pak nekompromisně trestáte."
        )
    elif diff < -0.2:
        lines.append(
            "❌ <b>Vy vs. Soupeři</b><br>"
            "Soupeři hrají bezpečněji.<br>"
            "Často se porážíte sami<br>"
            "vlastními přehlédnutími.<br>"
            "Soupeř jen čeká na chybu."
        )
    else:
        lines.append(
            "⚖️ <b>Vy vs. Soupeři</b><br>"
            "Taktické souboje jsou velmi<br>"
            "vyrovnané. O výsledku často<br>"
            "rozhoduje až jediná chyba<br>"
            "v pozdní fázi hry."
        )

    return intro + "".join(lines)


def _get_time_winrate(total, time_stat):
    if total > 0:
        return round((time_stat.get("wins", 0) / total) * 100)
    return 0


def time_summary(time_stats):
    """Generates time summary"""
    if not time_stats:
        return "Žádná data pro čas."

    ahead = time_stats.get("ahead", {})
    behind = time_stats.get("behind", {})
    balanced = time_stats.get("balanced", {})

    total_games = (
        ahead.get("total", 0) + behind.get("total", 0) + balanced.get("total", 0)
    )
    if total_games == 0:
        return "Nedostatek dat pro analýzu času."

    ahead_ratio = round(ahead.get("total", 0) / total_games * 100)
    behind_ratio = round(behind.get("total", 0) / total_games * 100)

    ahead_total = ahead.get("total", 0)
    ahead_wr = _get_time_winrate(ahead_total, ahead)
    behind_total = behind.get("total", 0)
    behind_wr = _get_time_winrate(behind_total, behind)

    if ahead_ratio > 45:
        player_type = "⚡ <b>Typ: Rychlík</b>"
        type_desc = (
            "Většinu času hrajete rychleji než<br>soupeř. Vyvíjíte tlak na hodiny."
        )
    elif behind_ratio > 45:
        player_type = "🧠 <b>Typ: Myslitel</b>"
        type_desc = (
            "Partie často hluboce promýšlíte.<br>Spotřebujete více času než soupeř."
        )
    else:
        player_type = "⚖️ <b>Typ: Tempo hráč</b>"
        type_desc = "Držíte se soupeřem krok. Vaše<br>práce s časem je velmi vyrovnaná."

    intro = (
        "<b>Interpretace:</b><br><br>"
        f"{player_type}<br>"
        f"{type_desc}<br><br>"
        f"Časová výhoda: <b>{ahead_ratio}%</b> her<br>"
        f"Časové manko: <b>{behind_ratio}%</b> her<br><br>"
    )

    lines = []

    if ahead_wr > 60:
        lines.append(
            "✅ <b>Efektivní náskok</b><br>"
            f"Při výhodě na hodinách vyhráváte<br>"
            f"<b>{ahead_wr}%</b> her. Dokážete náskok skvěle<br>"
            "využít k preciznímu dohrání."
        )
    else:
        lines.append(
            "⚠️ <b>Zbrklá výhoda</b><br>"
            f"I když máte víc času ({ahead_wr}% výher),<br>"
            "přesto často chybujete. Zkuste<br>"
            "náskok využít k delšímu výpočtu."
        )

    lines.append("<br><br>")

    if behind_wr > 45:
        lines.append(
            "✅ <b>Ledový klid</b><br>"
            f"Pod tlakem vítězíte v <b>{behind_wr}%</b> her.<br>"
            "I s málo vteřinami hrajete dál<br>"
            "velmi nebezpečně a přesně."
        )
    elif behind_wr >= 30:
        lines.append(
            "⚠️ <b>Bojovník v tísni</b><br>"
            f"Úspěšnost <b>{behind_wr}%</b> v tísni je solidní.<br>"
            "Snažíte se držet, ale stres občas<br>"
            "ovlivní váš herní úsudek."
        )
    else:
        lines.append(
            "❌ <b>Časová panika</b><br>"
            f"V tísni vyhráváte jen <b>{behind_wr}%</b> her.<br>"
            "Při tikajících hodinách ztrácíte<br>"
            "hlavu i jasně vyhrané pozice."
        )

    return intro + "".join(lines)


def radar_summary(values, categories):
    """Vygeneruje textové shrnutí pro radarový graf."""
    if not values:
        return ""
    max_idx = values.index(max(values))
    min_idx = values.index(min(values))

    icons = ["📚", "⚔️", "👑", "⚡", "🎯", "🛡️"]
    types = ["Teoretik", "Taktik", "Koncovkář", "Rychlík", "Kat", "Obránce"]

    descriptions = [
        # Teoretik
        "Máš skvěle načtená zahájení V úvodu partie tě málokdo<br>"
        "překvapí a často získáváš pozici, kterou už znáš.<br>"
        "To ti dává psychický náskok.<br>",
        # Taktik
        "Tvou zbraní jsou kombinace. Vidíš údery, které soupeř<br>"
        "často přehlédne. Hraješ ostře a nebojíš se jít do<br>"
        "taktických komplikací.<br>",
        # Koncovkář
        "Jsi mistrem technické hry. Dokážeš trpělivě vylepšovat<br>"
        "svou pozici a dohrávat i minimální výhody. Koncovka<br>"
        "je tvoje nejjistější fáze.<br>",
        # Rychlík
        "Jsi nebezpečný pod tlakem.Tvůj instinkt funguje nejlépe,<br>"
        "když tikají hodiny. Rychlá<br>rozhodnutí jsou tvou silou,<bR>"
        "která soupeře často zlomí.<br>",
        # Kat
        "Jakmile získáš výhodu, jsi naprosto neúprosný. Soupeři<br>"
        "už nedáš šanci na zvrat. Tvá schopnost zakončovat<br>"
        "partie je tvojí elitní zbraní.<br>",
        # Obránce
        "Jsi mistrem záchrany pozic.<br>Máš skvělý cit pro obranu<br>"
        "a dokážeš najít proti hru i tam, kde to jiní vzdávají.<br>"
        "Jsi velmi houževnatý hráč.<br>",
    ]

    intro = (
        "<b>Interpretace:</b><br><br>"
        "Radarový graf shrnuje vaši herní<br>"
        "identitu napříč šesti klíčovými<br>"
        "šachovými disciplínami najednou.<br><br>"
    )

    val = (
        f"{icons[max_idx]} <b>Archetyp: {types[max_idx]}</b><br>"
        f"{descriptions[max_idx]}<br><br>"
        f"✅ <b>Nejsilnější zbraň:</b><br>"
        f"Momentálně je to <b>{categories[max_idx]}</b>.<br><br>"
        f"❌ <b>Slabé místo:</b><br>"
        f"Nejvíce vás brzdí <b>{categories[min_idx]}</b>.<br>"
        "Zde máte největší prostor pro váš<br>"
        "další růst herního ratingu."
    )

    return intro + val
