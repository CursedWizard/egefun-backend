from django.db import models

DEFAULT_IMAGE = "https://icegem.ru/media/images/anonym.png"

# Create your models here.
class User(models.Model):
    id = models.BigAutoField(primary_key=True)
    auth_code = models.CharField(max_length=50)
    client_ip = models.CharField(max_length=50, default="", blank=True)
    is_banned = models.BooleanField(default=False, blank=True)
    add_to_favourite_rewarded = models.BooleanField(default=False, blank=True)
    visited_app_times = models.IntegerField(default=0)

    heart_gifted_time = models.IntegerField(null=True, blank=True)

    watch_ad_record_time = models.IntegerField(null=True, blank=True)
    last_time_watched_ad = models.IntegerField(null=True, blank=True)

    last_time_visited_app = models.IntegerField(null=True, blank=True)

    experience = models.FloatField(default=0)
    total_experience = models.FloatField(default=0)
    gems = models.FloatField(default=0)
    level = models.IntegerField(default=1)
    hearts = models.IntegerField(default=5)

    subscription_price = models.IntegerField(default=0)
    is_subscriber = models.BooleanField(default=False, blank=True)
    exempt_from_ads = models.BooleanField(default=False, blank=True)
    is_admin = models.BooleanField(default=False, blank=True)
    infinite_hearts = models.BooleanField(default=False, blank=True)

    vk_id = models.CharField(max_length=100, unique=True)
    first_name = models.CharField(max_length=100, default="Аноним", blank=True)
    last_name = models.CharField(max_length=100, default="", blank=True)
    photo_100 = models.CharField(max_length=200, default=DEFAULT_IMAGE, blank=True)
    photo_200 = models.CharField(max_length=200, default=DEFAULT_IMAGE, blank=True)

    is_vk_registered = models.BooleanField(default=True, blank=True)
    friends = models.ManyToManyField('self', blank=True)
    opponents = models.ManyToManyField('self', blank=True)

    def is_friend(self, user):
        return self.friends.filter(id=user.pk).exists()

    def add_friend(self, user):
        self.friends.add(user)
        user.friends.add(self)

    def is_eligible_to_start_duel(self):
        return self.hearts > 0 or self.has_infinite_hearts()

    def has_infinite_hearts(self):
        return self.is_admin or self.infinite_hearts or self.is_subscriber

    def dec_hearts(self):
        self.hearts -= 1
        self.save()

    def is_valid_user(self, vk_id: str, auth_code: str):
        return self.vk_id == vk_id and self.auth_code == auth_code

    def __str__(self):
        if self.first_name == "unknown":
            return self.first_name
        else:
            return f"{self.first_name} {self.last_name}"
