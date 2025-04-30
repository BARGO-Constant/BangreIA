"""
URL configuration for IA1 project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from discussions.views import home,inscription,connexion,acceuil,deconnexion,info,modifierinfo,activate,contact,verifier_OTP,mot_de_passe_oublie,recevoir_OTP,captcha_image


#verification et ajout a google console
from django.views.generic import TemplateView

#google
from django.contrib import sitemaps
from django.contrib.sitemaps.views import sitemap
from ..sitemaps import StaticViewsSitemap #remonter pour chercher le fichier a l'aide de ..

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
