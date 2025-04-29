from django.contrib.sitemaps import Sitemap #referencement de google
from django.shortcuts import reverse

class StaticViewsSitemap(Sitemap):
    def items(self):
        return ['','contact','connexion','inscription','acceuil','deconnexion','info','modifierinfo','verifier_OTP','mot_de_passe_oublie','recevoir_OTP']
    
    def location(self, item):
        return reverse(item)