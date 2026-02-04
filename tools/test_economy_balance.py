"""
Script per analizzare e bilanciare l'economia di CONVIVIO.

Simula 30 giorni di gioco per ogni livello e verifica sostenibilità economica.
"""

from dataclasses import dataclass

from models.meta import LEVELS

# Build protagonist test data from canonical `LEVELS` definitions
PROTAGONISTS = [
    {
        "level": lvl.level_num,
        "name": lvl.protagonist.name,
        "money": getattr(lvl.protagonist, "initial_money", 0.0),
        "job": getattr(lvl.protagonist, "job", ""),
    }
    for lvl in LEVELS
]

# Prezzi medi (da data_food.py)
PRICES = {
    "delivery_cheap": 6.0,  # Kebab
    "delivery_mid": 10.0,  # Pizza/Offerta
    "delivery_expensive": 14.0,  # Sushi
    "delivery_fee_avg": 4.0,  # Media commissione (2.5-5.5€)
    "spesa_week": 35.0,  # Spesa settimanale media
    "lottery_ticket": 5.0,  # Giocata lotteria
}

# Affitti stimati (NON presenti in models.py, li ricaviamo)
# Assumiamo affitti realistici Milano basati su difficulty_multiplier
DIFFICULTY_MULTIPLIERS = [0.8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0, 2.2, 1.5, 2.5]
BASE_RENT = 600.0  # Affitto base mensile (aumentato da 500 per rendere più sfidante)

RENTS = [BASE_RENT * mult for mult in DIFFICULTY_MULTIPLIERS]

# Aggiungiamo stipendi mensili REALI (non dedotti da initial_money)
# Initial_money è solo il capitale iniziale, non lo stipendio
MONTHLY_SALARIES = [
    1200.0,  # Liv 1: Sviluppatore Junior (precario)
    800.0,  # Liv 2: Studentessa (part-time + aiuto famiglia)
    1800.0,  # Liv 3: Consulente Marketing
    1600.0,  # Liv 4: Freelancer (irregolare)
    2200.0,  # Liv 5: Insegnante
    3500.0,  # Liv 6: Imprenditore Tech
    4500.0,  # Liv 7: Avvocato
    2800.0,  # Liv 8: Agente Immobiliare
    1500.0,  # Liv 9: Pensionato
    8000.0,  # Liv 10: Influencer VIP
]


@dataclass
class SimulationResult:
    """Risultato simulazione economica per un livello."""

    level: int
    name: str
    initial_money: float
    final_money: float
    total_income: float
    total_expenses: float
    rent_paid: int
    days_survived: int
    sustainable: bool
    notes: list[str]


def simulate_30_days(
    level: int, initial_money: float, monthly_rent: float, monthly_salary: float
) -> SimulationResult:
    """Simula 30 giorni di economia per un livello."""
    money = initial_money
    total_income = 0.0
    total_expenses = 0.0
    rent_paid = 0
    notes = []

    # Usa lo stipendio mensile realistico
    # daily_income = monthly_salary / 30.0  # UNUSED

    # Spese quotidiane stimate
    daily_delivery = 1.5  # 1.5 delivery al giorno in media
    daily_delivery_cost = (PRICES["delivery_mid"] + PRICES["delivery_fee_avg"]) * daily_delivery

    weekly_spesa = PRICES["spesa_week"]
    daily_spesa_cost = weekly_spesa / 7.0

    weekly_lottery = 2  # 2 giocate a settimana
    daily_lottery_cost = (PRICES["lottery_ticket"] * weekly_lottery) / 7.0

    # Spese impreviste (farmacia, uscite, palestra, etc.)
    weekly_misc = 20.0  # 20€/settimana di spese varie
    daily_misc_cost = weekly_misc / 7.0

    daily_total_cost = daily_delivery_cost + daily_spesa_cost + daily_lottery_cost + daily_misc_cost

    # Simula 30 giorni
    for day in range(1, 31):
        # Entrate (stipendio distribuito nel mese - pagamento settimanale)
        if day % 7 == 0:  # Paga settimanale
            weekly_pay = monthly_salary / 4.0
            money += weekly_pay
            total_income += weekly_pay

        # Uscite quotidiane
        money -= daily_total_cost
        total_expenses += daily_total_cost

        # Affitto (giorno 30)
        if day == 30:
            money -= monthly_rent
            total_expenses += monthly_rent
            rent_paid += 1

        # Verifica bancarotta
        if money < 0:
            notes.append(f"💥 Bancarotta al giorno {day}")
            return SimulationResult(
                level=level,
                name=str(PROTAGONISTS[level - 1]["name"]),
                initial_money=initial_money,
                final_money=money,
                total_income=total_income,
                total_expenses=total_expenses,
                rent_paid=rent_paid,
                days_survived=day,
                sustainable=False,
                notes=notes,
            )

    # Valuta sostenibilità
    monthly_net = monthly_salary - (daily_total_cost * 30 + monthly_rent)
    sustainable = money > 0 and monthly_net > 0

    if not sustainable:
        notes.append(f"⚠️ Deficit mensile: {monthly_net:.2f}€ - insostenibile")
    elif money > initial_money * 2.0:
        notes.append("💰 Troppo facile - accumulo eccessivo di capitale")
    elif money > initial_money * 0.8:
        notes.append("✅ Bilanciato - sostenibile con gestione attenta")
    else:
        notes.append("⚠️ Capitale eroso - margine molto stretto")

    return SimulationResult(
        level=level,
        name=str(PROTAGONISTS[level - 1]["name"]),
        initial_money=initial_money,
        final_money=money,
        total_income=total_income,
        total_expenses=total_expenses,
        rent_paid=rent_paid,
        days_survived=30,
        sustainable=sustainable,
        notes=notes,
    )


def print_result(result: SimulationResult):
    """Stampa risultati simulazione."""
    print(f"\n{'=' * 70}")
    print(f"LIVELLO {result.level}: {result.name}")
    print(f"{'=' * 70}")
    print(f"💰 Soldi iniziali: {result.initial_money:>10.2f}€")
    print(f"💵 Soldi finali:   {result.final_money:>10.2f}€")
    print(f"📈 Entrate totali: {result.total_income:>10.2f}€")
    print(f"📉 Uscite totali:  {result.total_expenses:>10.2f}€")
    print(f"💳 Bilancio netto: {result.total_income - result.total_expenses:>10.2f}€")
    print(f"🏠 Affitti pagati: {result.rent_paid}")
    print(f"📅 Giorni sopravvissuti: {result.days_survived}/30")
    print(f"✅ Sostenibile: {'SÌ' if result.sustainable else 'NO'}")

    if result.notes:
        print("\n📝 Note:")
        for note in result.notes:
            print(f"   {note}")


def main():
    """Esegue simulazioni per tutti i livelli."""
    print("=" * 70)
    print("ANALISI ECONOMICA CONVIVIO - Simulazione 30 Giorni")
    print("=" * 70)

    results = []

    for i, protag in enumerate(PROTAGONISTS):
        level = protag["level"]
        initial_money = protag["money"]
        monthly_rent = RENTS[i]
        monthly_salary = MONTHLY_SALARIES[i]

        result = simulate_30_days(level, initial_money, monthly_rent, monthly_salary)
        results.append(result)
        print_result(result)

    # Riepilogo finale
    print(f"\n\n{'=' * 70}")
    print("RIEPILOGO FINALE")
    print(f"{'=' * 70}")

    sustainable_count = sum(1 for r in results if r.sustainable)
    print(f"Livelli sostenibili: {sustainable_count}/10")

    too_easy = [r for r in results if r.final_money > r.initial_money * 1.5]
    too_hard = [r for r in results if not r.sustainable]

    if too_easy:
        print(f"\n⚠️ Troppo facili ({len(too_easy)}):")
        for r in too_easy:
            print(f"   - Livello {r.level} ({r.name})")

    if too_hard:
        print(f"\n⚠️ Troppo difficili ({len(too_hard)}):")
        for r in too_hard:
            print(f"   - Livello {r.level} ({r.name})")

    # Suggerimenti aggiustamenti
    print(f"\n\n{'=' * 70}")
    print("SUGGERIMENTI BILANCIAMENTO")
    print(f"{'=' * 70}")

    for result in results:
        if not result.sustainable:
            # Calcola quanto manca per la sostenibilità
            deficit = result.total_expenses - result.total_income
            print(
                f"\nLivello {result.level}: Aumentare entrate di {deficit:.0f}€/mese "
                f"({deficit/30:.2f}€/giorno)"
            )
        elif result.final_money > result.initial_money * 1.5:
            surplus = result.final_money - result.initial_money
            print(
                f"\nLivello {result.level}: Ridurre entrate o aumentare costi di "
                f"{surplus/2:.0f}€/mese ({surplus/60:.2f}€/giorno)"
            )


if __name__ == "__main__":
    main()
