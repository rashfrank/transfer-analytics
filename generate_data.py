import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from faker import Faker
from transfer.models import Player, Club, Transfer
import random
from datetime import datetime

fake = Faker('ru_RU')

# Чистим старые данные
Transfer.objects.all().delete()
Player.objects.all().delete()
Club.objects.all().delete()

# Реальные клубы и лиги
clubs_data = [
    ('Реал Мадрид', 'Ла Лига', 'Испания'),
    ('Барселона', 'Ла Лига', 'Испания'),
    ('Атлетико Мадрид', 'Ла Лига', 'Испания'),
    ('Манчестер Сити', 'Премьер-лига', 'Англия'),
    ('Манчестер Юнайтед', 'Премьер-лига', 'Англия'),
    ('Ливерпуль', 'Премьер-лига', 'Англия'),
    ('Челси', 'Премьер-лига', 'Англия'),
    ('Арсенал', 'Премьер-лига', 'Англия'),
    ('ПСЖ', 'Лига 1', 'Франция'),
    ('Марсель', 'Лига 1', 'Франция'),
    ('Бавария', 'Бундеслига', 'Германия'),
    ('Боруссия Дортмунд', 'Бундеслига', 'Германия'),
    ('Ювентус', 'Серия А', 'Италия'),
    ('Милан', 'Серия А', 'Италия'),
    ('Интер', 'Серия А', 'Италия'),
    ('Порту', 'Примейра-лига', 'Португалия'),
    ('Бенфика', 'Примейра-лига', 'Португалия'),
    ('Аякс', 'Эредивизи', 'Нидерланды'),
]

clubs = []
for name, league, country in clubs_data:
    club = Club.objects.create(name=name, league=league, country=country)
    clubs.append(club)

# Национальности
nationalities = [
    'Бразилия', 'Аргентина', 'Франция', 'Испания', 'Германия',
    'Португалия', 'Англия', 'Италия', 'Нидерланды', 'Бельгия',
    'Хорватия', 'Уругвай', 'Колумбия', 'Сенегал', 'Нигерия',
]

positions = ['GK', 'DEF', 'MID', 'FWD']

# Стоимость по позициям (реалистично)
fee_ranges = {
    'GK':  (5, 80),
    'DEF': (10, 100),
    'MID': (15, 180),
    'FWD': (20, 250),
}

print('Генерируем данные...')

for i in range(500):
    position = random.choice(positions)
    age = random.randint(17, 36)

    # Молодые игроки дороже потенциально
    if age < 23:
        fee_max = fee_ranges[position][1]
    elif age > 30:
        fee_max = fee_ranges[position][1] * 0.4
    else:
        fee_max = fee_ranges[position][1] * 0.8

    fee = round(random.uniform(fee_ranges[position][0], max(fee_ranges[position][0]+1, fee_max)), 2)

    player = Player.objects.create(
        name=fake.name(),
        age=age,
        position=position,
        nationality=random.choice(nationalities),
    )

    club_from, club_to = random.sample(clubs, 2)

    # Статистика реалистичная по позиции
    if position == 'FWD':
        goals = random.randint(5, 35)
        assists = random.randint(2, 15)
    elif position == 'MID':
        goals = random.randint(2, 15)
        assists = random.randint(5, 20)
    elif position == 'DEF':
        goals = random.randint(0, 5)
        assists = random.randint(0, 8)
    else:
        goals = 0
        assists = 0

    Transfer.objects.create(
        player=player,
        club_from=club_from,
        club_to=club_to,
        fee=fee,
        date=fake.date_time_between(start_date='-2y', end_date='now'),
        goals=goals,
        assists=assists,
        matches=random.randint(10, 50),
    )

print(f'Готово! Создано 500 трансферов.')