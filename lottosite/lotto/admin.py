from django.contrib import admin, messages
from .models import LottoRound, LottoTicket, Winning
from . import services

# 0730
@admin.register(LottoRound)
class LottoRoundAdmin(admin.ModelAdmin):
    list_display = ('round_number', 'draw_date', 'is_drawing_complete', 'winning_numbers')
    list_filter = ('is_drawing_complete',)
    actions = ['conduct_drawing_and_check_winnings']

    @admin.action(description="선택한 회차 추첨 및 당첨 확인")
    def conduct_drawing_and_check_winnings(self, request, queryset):
        for lotto_round in queryset:
            if lotto_round.is_drawing_complete:
                self.message_user(request, f"{lotto_round.round_number}회차는 이미 추첨이 완료되었음.", messages.WARNING)
                continue
            
            winning_numbers = services.generate_winning_numbers()
            lotto_round.winning_numbers = winning_numbers

            lotto_round.is_drawing_complete = True
            lotto_round.save()

            winners_count = services.check_winnings_for_round(lotto_round)

            self.message_user(request,
                f"{lotto_round.round_number}회차 추첨 완료, 당첨 번호: {winning_numbers}. 총 {winners_count}개의 당첨 티켓 생성",
                messages.SUCCESS)

@admin.register(LottoTicket)
class LottoTicketAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'lotto_round', 'purchase_date', 'is_auto', 'selected_numbers')
    list_filter = ('lotto_round', 'is_auto', 'purchase_date')
    search_fields = ('user__username',)

@admin.register(Winning)
class WinningAdmin(admin.ModelAdmin):
    list_display = ('ticket', 'rank', 'prize_money')
    list_filter = ('rank', 'ticket__lotto_round')
    search_fields = ('ticket__user__username',)
