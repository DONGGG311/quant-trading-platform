from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    phone = models.CharField(max_length=20, blank=True, verbose_name='手机号')
    avatar = models.ImageField(upload_to='avatars/', blank=True, verbose_name='头像')
    is_vip = models.BooleanField(default=False, verbose_name='VIP用户')
    vip_expired_at = models.DateTimeField(null=True, blank=True, verbose_name='VIP到期时间')

    class Meta:
        db_table = 'users'
        verbose_name = '用户'
        verbose_name_plural = verbose_name
