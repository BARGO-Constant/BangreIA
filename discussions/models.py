from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone #date
from django.utils.timezone import now #temps
from datetime import timedelta #temps
import os
from django.conf import settings


#conversation
class Conversation(models.Model):
    my_user=models.ForeignKey(User,on_delete=models.CASCADE,default=1) #un utilisateur peut avoir plusieurs conversations mais une conversation appartient a un seul utilisateur
    titre=models.CharField(max_length=20,null=True,blank=True,default="Nouvelle Discussions")
    date_conversation=models.DateTimeField(default=timezone.now)
    mise_a_jour=models.DateTimeField(auto_now=True) 
    
    class Meta:
        verbose_name=('Conversation')
        verbose_name_plural=('Conversation')
    
    def __str__(self):
        return self.titre


 #discussions   
class Discussions(models.Model):
   
    questions=models.TextField(max_length=100,null=True,blank=True)
    reponses=models.TextField(max_length=100,null=True,blank=True)
    image=models.ImageField(upload_to='static/images',null=True,blank=True)
    
    conversation=models.ForeignKey(Conversation,on_delete=models.CASCADE)#une Conversation peut avoir plusieurs discussions mais une discussion appartient a une seule conversation
    date_discussions=models.DateTimeField(default=timezone.now)
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)  # Sauvegarde la discussion
        self.conversation.mise_a_jour = timezone.now()  # Met à jour la conversation
        self.conversation.save()  # Sauvegarde la conversation
    
    def get_image_url(self):
        if self.image:
            return os.path.join(settings.STATIC_URL, str(self.image))
        return ""
    
    class Meta:
        verbose_name=('Discussions')
        verbose_name_plural=('Discussions')
        
    def __str__(self): 
        return "la question "+ self.questions
    

#OTP
class OTP(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    otp=models.CharField(max_length=6)
    date_otp=models.DateTimeField(default=timezone.now)
    
     
    def est_valid(self):
         return now()<self.date_otp+timedelta(minutes=5) #date de creation plus 5 minutes de validité
     
    def __str__(self):
        return f"OTP de {self.user.username} :{self.otp}"