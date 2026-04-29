from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import Count, Avg, Sum
from django.db.models.functions import TruncMonth
from django.core.paginator import Paginator
from django.http import JsonResponse
import json
from .models import Transfer, Player, Club

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect('transfer:dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('transfer:login')

@login_required
def dashboard_view(request):
    # Line Chart — динамика трансферов по месяцам
    monthly = Transfer.objects \
        .annotate(month=TruncMonth('date')) \
        .values('month') \
        .annotate(total=Sum('fee')) \
        .order_by('month')
    line_labels = [obj['month'].strftime('%m.%Y') for obj in monthly]
    line_data = [round(obj['total'], 2) for obj in monthly]

    # Bar Chart — средняя стоимость по позициям
    bar_data_qs = Transfer.objects.values('player__position').annotate(avg=Avg('fee'))
    position_map = {'GK': 'Вратарь', 'DEF': 'Защитник', 'MID': 'Полузащитник', 'FWD': 'Нападающий'}
    bar_labels = [position_map.get(x['player__position'], x['player__position']) for x in bar_data_qs]
    bar_data = [round(x['avg'], 2) for x in bar_data_qs]

    # Pie Chart — доли по лигам
    pie_data_qs = Transfer.objects.values('club_to__league').annotate(count=Count('id')).order_by('-count')[:5]
    pie_labels = [x['club_to__league'] for x in pie_data_qs]
    pie_data = [x['count'] for x in pie_data_qs]

    # Scatter Plot — возраст vs стоимость
    scatter_raw = Transfer.objects.values('player__age', 'fee')
    scatter_data = [{'x': x['player__age'], 'y': round(x['fee'], 2)} for x in scatter_raw]

    # Histogram — распределение по стоимости
    ranges = [(0,10), (10,30), (30,60), (60,100), (100,200), (200,999)]
    hist_labels = ['0-10', '10-30', '30-60', '60-100', '100-200', '200+']
    hist_data = [Transfer.objects.filter(fee__gte=r[0], fee__lt=r[1]).count() for r in ranges]

    # Виджеты
    total_transfers = Transfer.objects.count()
    total_spent = Transfer.objects.aggregate(s=Sum('fee'))['s'] or 0
    top_player = Transfer.objects.order_by('-fee').first()

    context = {
        'line_labels': json.dumps(line_labels),
        'line_data': json.dumps(line_data),
        'bar_labels': json.dumps(bar_labels),
        'bar_data': json.dumps(bar_data),
        'pie_labels': json.dumps(pie_labels),
        'pie_data': json.dumps(pie_data),
        'scatter_data': json.dumps(scatter_data),
        'hist_labels': json.dumps(hist_labels),
        'hist_data': json.dumps(hist_data),
        'total_transfers': total_transfers,
        'total_spent': round(total_spent, 2),
        'top_player': top_player,
    }
    return render(request, 'dashboard.html', context)

@login_required
def transfer_list_view(request):
    transfers = Transfer.objects.all().order_by('-date')
    position_filter = request.GET.get('position')
    club_filter = request.GET.get('club_id')
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')

    if position_filter:
        transfers = transfers.filter(player__position=position_filter)
    if club_filter:
        transfers = transfers.filter(club_to_id=club_filter)
    if date_from:
        transfers = transfers.filter(date__date__gte=date_from)
    if date_to:
        transfers = transfers.filter(date__date__lte=date_to)

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        data = list(transfers.values(
            'player__name', 'player__age', 'player__position',
            'club_from__name', 'club_to__name', 'fee', 'date',
            'goals', 'assists', 'matches'
        ))
        return JsonResponse({'results': data})

    paginator = Paginator(transfers, 20)
    page = request.GET.get('page')
    transfers = paginator.get_page(page)
    clubs = Club.objects.all()
    context = {
        'transfers': transfers,
        'clubs': clubs,
    }
    return render(request, 'transfer_list.html', context)