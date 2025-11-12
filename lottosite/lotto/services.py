import random
from .models import LottoTicket, LottoRound, Winning

PRIZE_MONEY = {
    1: 1000000000,
    2: 50000000,
    3: 1500000,
    4: 50000,
    5: 5000,
}

def generate_lotto_numbers():
    numbers = random.sample(range(1,46), 6)
    numbers.sort()
    return numbers

def generate_winning_numbers():
    numbers = random.sample(range(1,46), 7)
    main_numbers = sorted(numbers[:6])
    bonus_number = numbers[6]

    return main_numbers + [bonus_number]

def create_lotto_ticket(user, lotto_round_id, numbers, is_auto = False):
    try:
        active_round = LottoRound.objects.get(id=lotto_round_id, is_drawing_complete=False)

        ticket = LottoTicket.objects.create(
            user = user,
            lotto_round = active_round,
            selected_numbers = numbers,
            is_auto = is_auto 
        )
        return ticket
    except LottoRound.DoesNotExist:
        return None


def check_winnings_for_round(lotto_round):
    if not lotto_round.is_drawing_complete or not lotto_round.winning_numbers:
        return
    
    winning_main_numbers = set(lotto_round.winning_numbers[:6])
    bonus_number = lotto_round.winning_numbers[6]

    tickets_to_check = LottoTicket.objects.filter(lotto_round=lotto_round)

    winners_created_count = 0

    for ticket in tickets_to_check:
        user_numbers = set(ticket.selected_numbers)

        match_count = len(winning_main_numbers.intersection(user_numbers))
        is_bonus_match = bonus_number in user_numbers

        rank = None

        if match_count == 6:
            rank = 1
        elif match_count == 5 and is_bonus_match:
            rank = 2
        elif match_count == 5:
            rank = 3
        elif match_count == 4:
            rank = 4
        elif match_count == 3:
            rank = 5

        if rank is not None:
            if not Winning.objects.filter(ticket=ticket).exists():
                Winning.objects.create(
                    ticket=ticket,
                    rank=rank,
                    prize_money=PRIZE_MONEY.get(rank, 0)
                )
                winners_created_count += 1
    return winners_created_count