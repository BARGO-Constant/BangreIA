

import os
import sys
from django.contrib import admin
from django.urls import path
from discussions.views import home,inscription,connexion,acceuil,deconnexion,info,modifierinfo,activate,contact,verifier_OTP,mot_de_passe_oublie,recevoir_OTP,captcha_image


#verification et ajout a google console
from django.views.generic import TemplateView

#google
from django.contrib import sitemaps
from django.contrib.sitemaps.views import sitemap

# Ajouter le répertoire parent au chemin de recherche
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from sitemaps import StaticViewsSitemap #remonter pour chercher le fichier a l'aide de ..



sitemaps_dict={
    'static':StaticViewsSitemap
}


urlpatterns = [
    path('admin/', admin.site.urls),
    path('',home,name='home'),
    path('inscription',inscription,name='inscription'),
    path('connexion',connexion,name='connexion'),
    path('acceuil',acceuil,name='acceuil'),
    path('deconnexion',deconnexion,name='deconnexion'),
    path('info',info,name='info'),
    path('modifierinfo',modifierinfo,name='modifierinfo'),
    path('activate/<uidb64>/<token>',activate,name='activate'),
 
    path('contact',contact,name='contact'),
    path('verifier_OTP',verifier_OTP,name='verifier_OTP'),
    path('mot_de_passe_oublie',mot_de_passe_oublie,name='mot_de_passe_oublie'),
    path('recevoir_OTP',recevoir_OTP,name='recevoir_OTP'),
    path('captcha_image',captcha_image,name='captcha_image'),
    path('google26f4c70f56fe391b.html',TemplateView.as_view(template_name="google26f4c70f56fe391b.html")),
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps_dict}, name='sitemap'),
    ]
