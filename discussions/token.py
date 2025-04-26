from django.contrib.auth.tokens import PasswordResetTokenGenerator

#str #outil de conversion en chaine de caracteres

#generation de tokens avec user.pk=id unique du user ,timestamp egale a l'heure actuelle en seconndes,user.is_active=lien confirmé ou non
class generation_token(PasswordResetTokenGenerator):
    def _make_hash_value(self, user, timestamp):
        return str(user.pk)+str(timestamp)
    

instance_token=generation_token()

 