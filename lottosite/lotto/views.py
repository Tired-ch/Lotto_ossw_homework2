from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import LottoRound, LottoTicket
from . import services

def signup_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('main')
    else:
        form = UserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})

def main_page(request):
    active_round = LottoRound.objects.filter(is_drawing_complete=False).order_by('-round_number').first()

    if request.method == 'POST':
        if not active_round:
            messages.error(request, "현재 구매 가능한 회차가 없음")
            return redirect('main')

        purchase_type = request.POST.get('purchase_type')

        if purchase_type == 'auto':
            numbers = services.generate_lotto_numbers()
            services.create_lotto_ticket(
                user=request.user,
                lotto_round_id = active_round.id,
                numbers=numbers,
                is_auto=True
            )
            messages.success(request, f"자동 구매 완료. 번호: {numbers}")
        
        elif purchase_type == 'manual':
            try:
                numbers = [int(request.POST.get(f'num{i}')) for i in range(1, 7)]

                if len(set(numbers)) != 6:
                    raise ValueError("중복된 번호가 있음.")
                if not all(1 <= n <= 45 for n in numbers):
                    raise ValueError("1~45 사이의 숫자만 입력")

                numbers.sort()
                services.create_lotto_ticket(
                    user=request.user,
                    lotto_round_id=active_round.id,
                    numbers=numbers,
                    is_auto=False
                )
                messages.success(request, f"수동 구매 완료. 번호: {numbers}")
            except (ValueError, TypeError):
                messages.error(request, "수동 번호 입력이 잘못되었음. 1~45 사이의 중복이 없는 숫자 6개 입력")

        return redirect('main')
    
    context = {
        'active_round': active_round
    }
    return render(request, 'lotto/main_page.html', context)

@login_required
def my_page(request):
    user_tickets = LottoTicket.objects.filter(user=request.user).select_related(
        'lotto_round'
    ).prefetch_related(
        'winning'
    ).order_by('-purchase_date')

    context ={
        'user_tickets': user_tickets
    }
    return render(request, 'lotto/my_page.html', context)