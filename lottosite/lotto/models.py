from django.db import models
from django.conf import settings

class LottoRound(models.Model):
    round_number = models.PositiveIntegerField(unique=True, verbose_name="회차")
    draw_date = models.DateTimeField(verbose_name="추첨 일시")
    winning_numbers = models.JSONField(null=True, blank=True, verbose_name="당첨 번호(보너스 번호 포함)")
    is_drawing_complete = models.BooleanField(default=False, verbose_name="추첨 완료 여부")

    def __str__(self):
        return f"{self.round_number}회차"

    class Meta:
        verbose_name = "로또 회차"
        verbose_name_plural = "로또 회차 목록"
        ordering = ['-round_number']

class LottoTicket(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name="구매자")
    lotto_round = models.ForeignKey(LottoRound, on_delete=models.PROTECT, verbose_name="대상 회차")
    selected_numbers = models.JSONField(verbose_name="선택 번호 (6개)")
    is_auto = models.BooleanField(default=False, verbose_name="자동 구매 여부")
    purchase_date = models.DateTimeField(auto_now_add=True, verbose_name="구매 일시")

    def __str__(self):
        return f"{self.user.username} - {self.lotto_round.round_number}회차 ({'자동' if self.is_auto else '수동'})"
    class Meta:
        verbose_name = "티켓"
        verbose_name_plural = "티켓 목록"


class Winning(models.Model):
    ticket = models.OneToOneField(LottoTicket, on_delete=models.CASCADE, verbose_name="당첨 티켓")
    rank = models.PositiveIntegerField(verbose_name="등수")
    prize_money = models.PositiveBigIntegerField(verbose_name="당청금")

    def __str__(self):
        return f"{self.ticket} - {self.rank}등 당첨"

    class Meta:
        verbose_name = "당첨 내역"
        verbose_name_plural = "당첨 내역 목록"

