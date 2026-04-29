from django.db import models

class Player(models.Model):
    POSITION_CHOICES = [
        ('GK', 'Вратарь'),
        ('DEF', 'Защитник'),
        ('MID', 'Полузащитник'),
        ('FWD', 'Нападающий'),
    ]
    name = models.CharField(max_length=255, verbose_name='Имя')
    age = models.IntegerField(verbose_name='Возраст')
    position = models.CharField(max_length=3, choices=POSITION_CHOICES, verbose_name='Позиция')
    nationality = models.CharField(max_length=100, verbose_name='Национальность')

    def __str__(self):
        return f"{self.name} ({self.get_position_display()}, {self.age} лет)"

class Club(models.Model):
    name = models.CharField(max_length=255, verbose_name='Название')
    league = models.CharField(max_length=255, verbose_name='Лига')
    country = models.CharField(max_length=100, verbose_name='Страна')

    def __str__(self):
        return f"{self.name} ({self.league})"

class Transfer(models.Model):
    player = models.ForeignKey(Player, on_delete=models.CASCADE, verbose_name='Игрок')
    club_from = models.ForeignKey(Club, on_delete=models.CASCADE, related_name='transfers_out', verbose_name='Откуда')
    club_to = models.ForeignKey(Club, on_delete=models.CASCADE, related_name='transfers_in', verbose_name='Куда')
    fee = models.FloatField(verbose_name='Сумма (млн €)')
    date = models.DateTimeField(verbose_name='Дата трансфера')
    goals = models.IntegerField(default=0, verbose_name='Голы')
    assists = models.IntegerField(default=0, verbose_name='Ассисты')
    matches = models.IntegerField(default=0, verbose_name='Матчи')

    def __str__(self):
        return f"{self.player.name} → {self.club_to.name} ({self.fee} млн €)"