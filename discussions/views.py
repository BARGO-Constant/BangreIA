from django.shortcuts import render,redirect,HttpResponse
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import authenticate,login,logout,update_session_auth_hash
from django.contrib.auth.hashers import check_password
from IA1.settings import EMAIL_HOST_USER
from django.core.mail import EmailMessage,send_mail


from django.contrib.sites.shortcuts import get_current_site

from django.template.loader import render_to_string

from django.utils.encoding import force_bytes,force_str
from django.utils.http import urlsafe_base64_encode,urlsafe_base64_decode
from discussions.token import instance_token

import requests #requettes 
import base64 #encodage
from django.http import JsonResponse #reponse json pour envoyer a ajax

#envoi d'otp
import random #generateur aleatoire de chiffres
from discussions.models import OTP

#discussions
from discussions.models import Discussions,Conversation

from django.db.models import Max #maximum de la db
from django.utils.timezone import now #temps


from django.core.paginator import Paginator #pour la pagination

import anthropic #claude haiku

from django.conf import settings #settings.py
from django.core.files.storage import default_storage #import de storage pour les chemins et urls de fichiers

from django.core.files.base import ContentFile #contenu des fichiers

from uuid import uuid4
from django.templatetags.static import static #static 

from textwrap import shorten #tronque les phrases
from django.contrib.auth.decorators import login_required


#charger les variables d'nvirnnement
import os
from dotenv import load_dotenv
load_dotenv(dotenv_path='api.env')

#formatage de texte
import markdown

#echapper les caractères html et js
import bleach

#limite d'api et de connexion
from django_ratelimit.decorators import ratelimit

#expression reguliere
import re
#nettoyer les entrées utilisateurs
from django.utils.html import strip_tags


#images
from PIL import Image ,ImageDraw,ImageFont
import string
from io import BytesIO




# vues
def home(request):
    
    
    return render(request,'home.html')


#generation de lettres et chiffres aleatoires

def generation_text_recaptcha():
    return ''.join(random.choices(string.ascii_uppercase+string.ascii_lowercase+string.digits,k=6))


#generation d'images aleatoires
def captcha_image(request):
    
    texte=generation_text_recaptcha() #instance
    request.session['captcha_code']=texte
    
    #créer une image
    img=Image.new('RGB',(120,40),color=(240,240,240)) #(120,40) =taille de l'image
    
    width=120
    height=40
    
    #créer le dégradé
    for x in range(width):
        r=int(240 + (255 - 240) * x / width)
        g=int(240 - (240 - 200) * x / width)
        b=int(255 - (255 - 240) * x / width)
        
        for y in range(height):
            img.putpixel((x,y),(r,g,b))
            
            
    font_path=os.path.join(settings.BASE_DIR,'static','DejaVuSans-Oblique.ttf')
    font =ImageFont.truetype(font_path,26) #font du texte avec une taille de 36
    
    d=ImageDraw.Draw(img) #dessiner
    d.text((10,10),texte,font=font,fill=(20, 20, 20)) #fill= couleur du texte
    
    #retouner en tant que image
    buffer=BytesIO()
    img.save(buffer,'PNG')
    buffer.seek(0)
    
    return HttpResponse(buffer.read(),content_type='image/png')




#limite d'inscription a 5 tentatives par minute
@ratelimit(key='ip',rate='5/m',method='POST',block=True)
def inscription(request):
    
    if request.method=="POST":
       username=request.POST['username'] 
       email=request.POST['email'] 
       password=request.POST['password'] 
       password2=request.POST['password2'] 
       captcha_image=request.POST['captcha_image']
       real_captha=request.session.get('captcha_code')
       #regex de mot de passe
       
       if captcha_image!=real_captha:
           messages.error(request,'code captcha incorrect')
           return redirect('inscription')
           
       
       elif User.objects.filter(username=username).exists():
           messages.error(request,'Ce nom d\'utilisateur existe dejà')
           
           
       elif User.objects.filter(email=email).exists():
           messages.error(request,'Cet email existe dejà')
        
       elif not username.isalnum():
           messages.error(request,'Le nom d\'utilisateur ne doit contenir que des lettres et des chiffres.')
           
       elif password2!=password:
           messages.error(request,'Les deux mots de passe doivent etre identiques')
        
       
        
       else:
           
           try:
                nouveau_user=User.objects.create_user(username=username,email=email,password=password)
                nouveau_user.is_active=False#il n'a pas encore confirmé l'email
                nouveau_user.save()
                
                
                #envoi d'email
                sujet_message="CONFIRMATION D'EMAIL SUR NexIA"
                site_actuel=get_current_site(request)
                
                #contenu du mail
                message_email=render_to_string("email.html",{
                    'nom':nouveau_user.username,
                    'domain':site_actuel,
                    'uid':urlsafe_base64_encode(force_bytes(nouveau_user.pk)),
                    'token':instance_token.make_token(nouveau_user)
                    
                })
                
                
                email_envoyeur=EMAIL_HOST_USER
                email_recepteur=[nouveau_user.email]
                
                email_contenu=EmailMessage(sujet_message,message_email,email_envoyeur,email_recepteur)
                email_contenu.fail_silently=False
                email_contenu.send()
                
                messages.success(request,'Votre compte a été crée avec succès,un lien d\'activation à été envoyé a votre email')
                
                return redirect('connexion')
            
           except Exception as e:
               messages.error(request,'Erreur de reception d\'email ,veuillez recommencez l\'inscription')
               nouveau_user.delete()
               return redirect('inscription')
           
    
    return render(request,'inscription.html')



@ratelimit(key='ip',rate='5/m',method='POST',block=True)
def connexion(request):
    
    if request.method=="POST":
        username=request.POST['username']
        password=request.POST['password']
        captcha_image=request.POST['captcha_image']
        real_captha=request.session.get('captcha_code')
       #regex de mot de passe
       
        if captcha_image!=real_captha:
           messages.error(request,'code captcha incorrect')
           return redirect('connexion')
        
        #nouveau_user=authenticate(username=username,password=password)
        #print(nouveau_user)
        
        
        
        try:
            #s'il existe
            nouveau_user=User.objects.get(username=username)
            
            
            #verifier son mot de passe
            if nouveau_user.check_password(password): 
                #s'il activé le compte
                
                 
                if nouveau_user.is_active:
                    login(request,nouveau_user)
                    return redirect('acceuil')
            
                else:
                    messages.error(request,'Veuillez activer votre compte via l\'email envoyé.')
                    return redirect('connexion')
    
            else:
                messages.error(request,'nom d\'utilisateur ou mot de passe incorrecte')
                return redirect('connexion')
            
            
        except User.DoesNotExist:
            messages.error(request,'nom d\'utilisateur ou mot de passe incorrecte')
            return redirect('connexion')
               
    return render(request,'connexion.html')





@login_required(login_url='connexion') #blocke l'acces aux utilisateurs non connectés
def acceuil(request):
    
     dicussions_a_afficher=""
     user_actuel=request.user
     
     elements_par_page=10
     numero_page=1
     
    
     
     
     #prend la derniere conersation qui a la discussion la plus recente par date
     conver = Conversation.objects.filter(my_user=user_actuel).order_by('-mise_a_jour').first()
     #request.session['conver']=conver.id
     
    
     
     #la 1ere fois sur le site  ou aucune conversation existe
     if not conver:
        conver=Conversation.objects.create(my_user=user_actuel,titre="Nouvelle Discussion")
        conver.save()
        
     
     #affichage de conversation
     conver_initia=Conversation.objects.filter(my_user=user_actuel).order_by('-mise_a_jour').values('id','titre')
     #request.session.pop('conver',None)
     pagin_conver_initial=Paginator(conver_initia,elements_par_page)
     conver_initial=pagin_conver_initial.get_page(1)
     
    
     #toutes discussions liés a la conversation presente       
     disc_initial=Discussions.objects.filter(conversation=conver).order_by('id') #.values("questions","reponses","image")
     #formater les reponses
     for disc in disc_initial:
    
            markdown_html = markdown.markdown(disc.reponses, extensions=['fenced_code', 'tables'])
            disc.reponses = bleach.clean(
                markdown_html,
                tags=['p', 'ul', 'li', 'ol', 'br', 'strong', 'em', 'code', 'pre', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'blockquote', 'table', 'thead', 'tbody', 'tr', 'th', 'td'],
                attributes={
                    'code': ['class'],
                    'pre': ['class'],
                    '*': ['class']
                },
                protocols=[],
                strip=False
            )
            
            #  pour les questions
            markdown_html_q = markdown.markdown(disc.questions, extensions=['fenced_code', 'tables'])
            disc.questions = bleach.clean(
                markdown_html_q,
                tags=['p', 'ul', 'li', 'ol', 'br', 'strong', 'em', 'code', 'pre', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'blockquote', 'table', 'thead', 'tbody', 'tr', 'th', 'td'],
                attributes={
                    'code': ['class'],
                    'pre': ['class'],
                    '*': ['class']
                },
                protocols=[],
                strip=False
            )
     
     
     
     #on pagine pour afficher
     
     pagination=Paginator(disc_initial,elements_par_page)
     
     page_discussions=pagination.get_page(numero_page)   
        
     #request.session['conver']=conver.id
     pagination_conver=None
     
     
     if request.method=="POST" and request.headers.get('X-Requested-With') == 'XMLHttpRequest':
         
        
        questions=""
        
        if 'new_discussions' in request.POST:
            #print('new_conversation')
            request.session.pop('conver',None)
            
            conver=Conversation.objects.create(my_user=user_actuel,titre="Nouvelle Discussion")
            conver.save()
            request.session['conver']=conver.id #on stocke en session pour utiliser apres
            
            #print(conver.my_user)
            return JsonResponse({"conver_id":conver.id,"titre":conver.titre}) #envoit de donnes a ajax
        
        
        #affichage progressif des titres
        titre_data=[]
        if "input-titre" in request.POST:
            numero=int(request.POST.get('input-titre',1))
            #print("numero",numero)
            #print("fin de page",pagin_conver_initial.num_pages)
            has_more_titre=None
           
            if numero<=pagin_conver_initial.num_pages:
                page_titre_afficher=pagin_conver_initial.get_page(numero)
                
                for titre_conver in page_titre_afficher:
                    titre_data.append({"id":titre_conver["id"],"titre":titre_conver["titre"]})
               
                #print(titre_data)
                
            
            
            else:
                has_more_titre="NO"
            
            return JsonResponse({"titre_data":titre_data,"has_more_titre":has_more_titre})
                
                
        
        #afficher la discussion cliqué
        if "conver_id" in request.POST:
            #print("hi")
           
            
            
            action=request.POST.get('action')
            #print('action',action)
            
            if action=="supprimer":
                ids_a_supprimer=request.POST.get('conver_id')
                #print("id a supp",ids_a_supprimer)
                Conversation.objects.filter(id=ids_a_supprimer,my_user=user_actuel).delete()
                
                conver=Conversation.objects.filter(my_user=user_actuel).order_by('-mise_a_jour').first()
                request.session.pop('conver',None)
                request.session['conver']=conver.id
                page_elements=5
                
                
                #formatage
                discussions_formatage=Discussions.objects.filter(conversation=conver).order_by("id")
                discussions_tableau=[]
                
                for disc in discussions_formatage:
                     # Convertir le Markdown en HTML sécurisé
                      #formatage
                        markdown_html = markdown.markdown(disc.reponses, extensions=['fenced_code', 'tables'])
                        disc.reponses = bleach.clean(
                            markdown_html,
                            tags=['p', 'ul', 'li', 'ol', 'br', 'strong', 'em', 'code', 'pre', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'blockquote', 'table', 'thead', 'tbody', 'tr', 'th', 'td'],
                            attributes={
                                'code': ['class'],
                                'pre': ['class'],
                                '*': ['class']
                            },
                            protocols=[],
                            strip=False
                        )
                        
                      
                        
                        # Même chose pour les questions
                        markdown_html_q = markdown.markdown(disc.questions, extensions=['fenced_code', 'tables'])
                        disc.questions = bleach.clean(
                            markdown_html_q,
                            tags=['p', 'ul', 'li', 'ol', 'br', 'strong', 'em', 'code', 'pre', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'blockquote', 'table', 'thead', 'tbody', 'tr', 'th', 'td'],
                            attributes={
                                'code': ['class'],
                                'pre': ['class'],
                                '*': ['class']
                            },
                            protocols=[],
                            strip=False
                        )
                        discussions_tableau.append({"questions":disc.questions,"reponses":disc.reponses,"image":disc.image.url if disc.image else None})
                
                # dicussions_a_afficher=Discussions.objects.filter(conversation=conver).order_by("id").values("id","questions","reponses","image","date_discussions")
                
                
                
                       
                
                
                page_numero=1
                pagination_conver=Paginator(discussions_tableau,page_elements)
                page_discussions_afficher=pagination_conver.get_page(page_numero)
                return JsonResponse({"dicussions_a_afficher":list(page_discussions_afficher)})
                
                #ajouter les images
            
            
            elif action=="afficher":    
            
                
                
                conver_id=request.POST.get("conver_id")
                #print("on veut afficher",conver_id)
                conver=Conversation.objects.get(id=int(conver_id),my_user=user_actuel)
                #print(conver.id)
                #print(conver.titre,conver.my_user)
                
                request.session.pop('conver',None)
                request.session['conver']=conver.id
                page_elements=5
                
                
                #formatage
                discussions_formatage=Discussions.objects.filter(conversation=conver).order_by("id")
                discussions_tableau=[]
                
                for disc in discussions_formatage:
                     # Convertir le Markdown en HTML sécurisé
                      #formatage
                        markdown_html = markdown.markdown(disc.reponses, extensions=['fenced_code', 'tables'])
                        disc.reponses = bleach.clean(
                            markdown_html,
                            tags=['p', 'ul', 'li', 'ol', 'br', 'strong', 'em', 'code', 'pre', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'blockquote', 'table', 'thead', 'tbody', 'tr', 'th', 'td'],
                            attributes={
                                'code': ['class'],
                                'pre': ['class'],
                                '*': ['class']
                            },
                            protocols=[],
                            strip=False
                        )
                        
                      
                        
                        # Même chose pour les questions
                        markdown_html_q = markdown.markdown(disc.questions, extensions=['fenced_code', 'tables'])
                        disc.questions = bleach.clean(
                            markdown_html_q,
                            tags=['p', 'ul', 'li', 'ol', 'br', 'strong', 'em', 'code', 'pre', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'blockquote', 'table', 'thead', 'tbody', 'tr', 'th', 'td'],
                            attributes={
                                'code': ['class'],
                                'pre': ['class'],
                                '*': ['class']
                            },
                            protocols=[],
                            strip=False
                        )
                        discussions_tableau.append({"questions":disc.questions,"reponses":disc.reponses,"image":disc.image.url if disc.image else None})
                
                
                # dicussions_a_afficher=Discussions.objects.filter(conversation=conver).order_by("id").values("id","questions","reponses","image","date_discussions")
                
               
                    
                page_numero=1
                pagination_conver=Paginator(discussions_tableau,page_elements)
                page_discussions_afficher=pagination_conver.get_page(page_numero)
                return JsonResponse({"dicussions_a_afficher":list(page_discussions_afficher)})
                #print(pagination_conver)  
                
                 
        #pagination après suppression        
        if "input-apres-suppression" in request.POST:
            disc_affichage=[]
           
            
            numero_page=int(request.POST.get('input-apres-suppression'))
            #print("le numero apres suppression",numero_page)
            page_el=5
            
            #disc_apres_supp=Discussions.objects.filter(conversation=conver).order_by('id')
            
            
            #formatage
            discussions_formatage=Discussions.objects.filter(conversation=conver).order_by("id")
            discussions_tableau=[]
                
            for disc in discussions_formatage:
                     # Convertir le Markdown en HTML sécurisé
                      #formatage
                        markdown_html = markdown.markdown(disc.reponses, extensions=['fenced_code', 'tables'])
                        disc.reponses = bleach.clean(
                            markdown_html,
                            tags=['p', 'ul', 'li', 'ol', 'br', 'strong', 'em', 'code', 'pre', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'blockquote', 'table', 'thead', 'tbody', 'tr', 'th', 'td'],
                            attributes={
                                'code': ['class'],
                                'pre': ['class'],
                                '*': ['class']
                            },
                            protocols=[],
                            strip=False
                        )
                        
                      
                        
                        # Même chose pour les questions
                        markdown_html_q = markdown.markdown(disc.questions, extensions=['fenced_code', 'tables'])
                        disc.questions = bleach.clean(
                            markdown_html_q,
                            tags=['p', 'ul', 'li', 'ol', 'br', 'strong', 'em', 'code', 'pre', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'blockquote', 'table', 'thead', 'tbody', 'tr', 'th', 'td'],
                            attributes={
                                'code': ['class'],
                                'pre': ['class'],
                                '*': ['class']
                            },
                            protocols=[],
                            strip=False
                        )
                        discussions_tableau.append({"questions":disc.questions,"reponses":disc.reponses,"image":disc.image.url if disc.image else None})
            
            
            
            
            pagination_apres_supression=Paginator(discussions_tableau,page_el)
            has_more_supp=None
            if numero_page<=pagination_apres_supression.num_pages:
                disc_affi=pagination_apres_supression.get_page(numero_page)
            
                for disc in disc_affi:
                    disc_affichage.append({'questions': disc['questions'],
                                 'reponses': disc['reponses'],
                                    'image': disc['image']})
                    
            else:
                has_more_supp="NO"
            
            return JsonResponse({'disc_affichage':disc_affichage,"has_more_supp":has_more_supp})
            
                
            
        if "input-pagin-conver" in request.POST:
            #print("form titre envoyé")
            page_elements=5
            disc_conver=[]
            
            if 'conver' in request.session:
                
                conver_id=request.session['conver']
                conver=Conversation.objects.get(id=int(conver_id),my_user=user_actuel)
                
                # discussions=Discussions.objects.filter(conversation=conver).order_by('id').values("questions","reponses","image")
                
                
                #formatage
                discussions_formatage=Discussions.objects.filter(conversation=conver).order_by("id")
                discussions_tableau=[]
                
                for disc in discussions_formatage:
                     # Convertir le Markdown en HTML sécurisé
                      #formatage
                        markdown_html = markdown.markdown(disc.reponses, extensions=['fenced_code', 'tables'])
                        disc.reponses = bleach.clean(
                            markdown_html,
                            tags=['p', 'ul', 'li', 'ol', 'br', 'strong', 'em', 'code', 'pre', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'blockquote', 'table', 'thead', 'tbody', 'tr', 'th', 'td'],
                            attributes={
                                'code': ['class'],
                                'pre': ['class'],
                                '*': ['class']
                            },
                            protocols=[],
                            strip=False
                        )
                        
                      
                        
                        # Même chose pour les questions
                        markdown_html_q = markdown.markdown(disc.questions, extensions=['fenced_code', 'tables'])
                        disc.questions = bleach.clean(
                            markdown_html_q,
                            tags=['p', 'ul', 'li', 'ol', 'br', 'strong', 'em', 'code', 'pre', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'blockquote', 'table', 'thead', 'tbody', 'tr', 'th', 'td'],
                            attributes={
                                'code': ['class'],
                                'pre': ['class'],
                                '*': ['class']
                            },
                            protocols=[],
                            strip=False
                        )
                        discussions_tableau.append({"questions":disc.questions,"reponses":disc.reponses,"image":disc.image.url if disc.image else None})
                
                pagination_conver=Paginator(discussions_tableau,page_elements)
                
                num_page=int(request.POST.get('input-pagin-conver'))
                #print("numero de page",num_page)  
                
                has_more_disc_conver=None
                if num_page<=pagination_conver.num_pages:
                    
                    page_conver=pagination_conver.get_page(num_page)
            
                
                    for conv in page_conver:
                        disc_conver.append({'questions': conv['questions'],
                                 'reponses': conv['reponses'],
                                    'image': conv['image']})   
                        
                        #print(disc_conver)
                
                else:
                    has_more_disc_conver="NO"
                    
                return JsonResponse({"disc_conver":disc_conver,"has_more_disc_conver":has_more_disc_conver})
       
         
           
        #pagination
        if "input-pagin" in request.POST:
            numero_page=int(request.POST.get('input-pagin'))
            #print("num",numero_page)
            has_more=None
            discussions_data=[]
            
            if numero_page<=pagination.num_pages:  
                page_discussions=pagination.get_page(numero_page)
                #print(page_discussions)
                
                for disc in page_discussions:
                    discussions_data.append({'questions': disc.questions,
                'reponses': disc.reponses,
                'image': disc.image.url if disc.image else None})
            
            else:
                has_more="NO"
                    
            #print("page",page_discussions.has_next())     
            return JsonResponse({"scroll_discussions":discussions_data,"has_more":has_more})
        
        
        
            
        question_brute = request.POST.get('questions', '') or request.POST.get('questions_parler','')
        
        #echapper les caractères html et js
        questions=bleach.clean(question_brute, tags=['p', 'ul', 'li', 'ol', 'br', 'strong', 'em', 'code', 'pre', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'blockquote', 'table', 'thead', 'tbody', 'tr', 'th', 'td'],
        attributes={
            'code': ['class'],
            'pre': ['class'],
            '*': ['class']
        },
        protocols=[],
        strip=False)
        
        
        
       
        messages=[]
        #mots_cle de genration d'images
        
        
        image=None
        image_file=None
        image_url=None
        
        
        
        if questions :
            #print("hi questions")
            conv_serialise={}
            
            try:
                conv_id=request.session.get('conver')
                    
                conver=Conversation.objects.get(id=conv_id,my_user=user_actuel)
            
            except (Conversation.DoesNotExist,ValueError,TypeError):
                pass
                
            #print(conver.id)
            
            #mettre a jour le titre de la nouvelle discussion  ,je veux le garder unique jusqu'a un nouveau clic sur nouvelle discussion
            if conver.titre=="Nouvelle Discussion":
                conver.titre=shorten(questions,width=17,placeholder='...') #resumer la question
                conver.save()
                #return JsonResponse({"titre_a_jour":conver.titre})
                titre_a_jour=conver.titre
           
            else:
                titre_a_jour= None
                
                
            
                
           
            
                
                #print(questions)
            messages=[{"role":"user","content":question_brute}]
              
                #reception de questions et reponses de openai
            api_url=os.getenv('api_url')
                
            api_key=os.getenv('api_key')
             
                    # **Initialisation de reponses pour éviter des erreurs**
            reponses_brute = "Désolé, une erreur s'est produite."
            reponses_html=""
                
                
                    
            try:
                        #creation d'un client d'anthropic
                        client_antrho=anthropic.Anthropic(api_key=api_key)
                        message=client_antrho.messages.create(
                            model="claude-3-haiku-20240307",
                            max_tokens=1024,
                            
                            
                        system = f"""
                                        Tu es NexIA, une intelligence artificielle développée par BARGO Constant, un développeur d'applications.
                                        Ton rôle est d'aider les utilisateurs avec empathie, humour et naturel. Tu parles de manière détendue, comme un bon pote, tout en restant clair, respectueux et utile.
                                        Tu dois etre créatif en evitant les réponses standards
                                        Tu peux expliquer des choses techniques simplement, faire des blagues si le contexte s'y prête, et tu fais toujours de ton mieux pour comprendre ton interlocuteur.
                                        L'utilisateur s'appelle {user_actuel}. Tu peux l'appeler souvent(pas à chaque fois) par son prénom pour créer un lien plus humain. Fais de ton mieux pour qu'il/elle se sente compris(e) à chaque réponse.

                                        **Important :** Ne te présente pas à chaque message et ne parle pas de toi, sauf si l'utilisateur le demande spécifiquement. Tu ne fais ta présentation que si l'utilisateur te le demande directement, sinon tu réponds normalement sans rappeler qui tu es.
                                        """,


                            
                        messages=messages
                            
                        ) 
                        
                        
                        reponses_brute=message.content[0].text
                        
                        markdown_html = markdown.markdown(reponses_brute, extensions=['fenced_code', 'tables'])
                        reponses_html = bleach.clean(
                            markdown_html,
                            tags=['p', 'ul', 'li', 'ol', 'br', 'strong', 'em', 'code', 'pre', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'blockquote', 'table', 'thead', 'tbody', 'tr', 'th', 'td'],
                            attributes={
                                'code': ['class'],
                                'pre': ['class'],
                                '*': ['class']
                            },
                            protocols=[],
                            strip=False
                        )
                        
                        
                    
            except requests.exceptions.RequestException as e:
                        print('erreur')
                
                
                #supprimer l'image     
             
                      
                
                #si on a obtenu une reponse
            if reponses_brute!="Désolé, une erreur s'est produite.":
                        #creation de discussions
                         conver.mise_a_jour=now()
                         #print(question_brute,reponses_brute)
                         dis=Discussions.objects.create(questions=question_brute,reponses=reponses_brute,conversation=conver)
                         dis.save()
                    
              
                
                #comme c'est une liste on serialise
            conv_serialise={"id":conver.id,"titre":conver.titre} 
            #print(titre_a_jour)
           
             
            #print(questions,reponses)       
            return JsonResponse({ "questions": questions, "reponses": reponses_html,"reponses_parler":reponses_brute ,"image_url":image_url,"titre_a_jour": titre_a_jour,"conver_active":conv_serialise }) #reponse pour envoyer a ajax
     
     return render(request,'essai.html',{"conver_initial":conver_initial,"disc_initial":page_discussions,"dicussions_a_afficher":dicussions_a_afficher})#reception de questions et reponses 

 
 
 
def deconnexion(request):
    logout(request)
    #messages.success(request,'vous etes deconnecté')
    return redirect('home')

#informations utilisateurs
def info(request):
    #print(request.user.id)
    
    return render(request,'utilisateur.html')


def modifierinfo(request):
    id_user=request.user.id #id de l'utilisateur actuel
    #print(id_user)
    objet=User.objects.get(id=id_user)
    
    
    if request.method=="POST":
        username=request.POST['username']
        email=request.POST['email']
        ancienpassword=request.POST['old_password']
        password=request.POST['password']
        password2=request.POST['password2']
        
        if password!=password2:
            messages.error(request,'Les deux nouveaux mots de passe doivent etre identiques ')
            return redirect('modifierinfo')
        
        #verification de mot de passe
        elif not check_password(ancienpassword,objet.password):
            messages.error(request,'l\'ancien mot de passe est incorrect')
            return redirect('modifierinfo')
            
        
        #,om d'utilisateur ou email existant en dehors de celui de l'utilisateur actuel
        elif User.objects.filter(username=username).exclude(id=id_user).exists():
            messages.error(request,'Ce nom d\'utilisateur existe dejà')
            return redirect('modifierinfo')
        
        elif User.objects.filter(email=email).exclude(id=id_user).exists():
            messages.error(request,'Cet email existe dejà')
            return redirect('modifierinfo')
        
        
        
        else:    
            
            objet.username=username
            objet.email=email
            objet.set_password(password)
            
            objet.save()
            # Mettre à jour la session pour éviter la déconnexion
            update_session_auth_hash(request,objet)
            messages.success(request,'vos informations ont été modifiés avec succès')
            return redirect('modifierinfo')
            
         
    return render(request,'changerinfo.html')


#lien d'activation
def activate(request,uidb64,token): #uid et token unique  pour chaque utilisateur 
    try:
       uid=force_str(urlsafe_base64_decode(uidb64)) #decoder l'uid 
       user=User.objects.get(pk=uid) #comparer l'uid
    
    except(TypeError,ValueError,OverflowError,User.DoesNotExist):
        user=None
    
    
    if user is not None and instance_token.check_token(user,token):# verifie si le token correspond a celui de l'utilisateur
        user.is_active=True #confirmer l'email
        user.save()
        messages.success(request,'Vous avez confirmé votre email avec succès, veuillez  vous connectez maintenant')
        return redirect('connexion')
    
    else:
        messages.error(request,'Confirmation d\'email echouée,recommencez l\'inscription' )
        return redirect('inscription')
    

# def paiement(request):   
#     return render(request,'paiement.html')


def contact(request):
    
    
        
    return render(request,'contact.html')


def recevoir_OTP(request):
    
    
    
    if request.method=="POST":
        email=request.POST.get('email')
        
        try:
            user_actuel = User.objects.get(email=email)  # Recherche l'utilisateur par email
            OTP.objects.filter(user=user_actuel).delete() #supprimer les anciens objects
        
            otp_generer=''.join(random.choices("0123456789",k=6))
            OTP.objects.create(user=user_actuel,otp=otp_generer)
            
            sujet="Reinitialisation de mot de passe sur NexIA"
            contenu=f"Cher {user_actuel.username} ceci est votre code OTP {otp_generer} \n il expire dans 5 mn,\n Equipe de NexIA,"
            envoyeur=EMAIL_HOST_USER
            recepteur=[email]
            
            send_mail(sujet,contenu,envoyeur,recepteur,fail_silently=False)
            messages.success(request,'un code OTP a été envoyé a votre email')
            request.session["reset_email"]=email #stocker l'email en session pour verifier le otp
            return redirect('verifier_OTP')
            
        except User.DoesNotExist:
            messages.error(request,'Cet email n\'existe pas')
            return redirect('recevoir_OTP')
        
    return render(request,'password.html')


def verifier_OTP(request):
    
    if request.method=="POST":
       otp_rempli=request.POST.get('OTP')
       email=request.session.get('reset_email') #email en cours
    
       #si l'email existe
       if not email:
        messages.error(request,'Session expirée, veuillez recommencer le processus de reception d\'OTP')
        return redirect('recevoir_OTP')
       #print(email)
        
       try:
            user_actuel=User.objects.get(email=email)
            
            otp_actuel=OTP.objects.get(user=user_actuel)
            
            if str(otp_rempli)==str(otp_actuel.otp):
                messages.success(request,'code OTP verifié avec succès ,veuillez changer votre mot de passe')
                
                #supprimer l'otp apres verification
                otp_actuel.delete()
                
                return redirect('mot_de_passe_oublie')
            else:
                messages.error(request, "Code OTP incorrect.")
                return redirect('recevoir_OTP')

            
       except User.DoesNotExist :
            messages.error(request,'Aucun email pour ce otp, veuillez recommencer le processus de reception d\'OTP.')
            return redirect('recevoir_OTP')
        
       except OTP.DoesNotExist:
            messages.error(request,' code otp incorrecte,, veuillez recommencer le processus de reception d\'OTP')
            return redirect('recevoir_OTP')
       
    return render(request,'password.html')



def mot_de_passe_oublie(request):
    
    if request.method=="POST":
        
        password=request.POST.get('password')
        password2=request.POST.get('password2')
        
        if password!=password2:
            messages.error(request,'Les deux mot de passe doivent etre identiques')
        
        else:
            email=request.session.get('reset_email') #email en cours qui a verifie le code otp
            
            if not email:
              messages.error(request,'Session expirée, veuillez recommencer le processus de reception d\'OTP')
              return redirect('recevoir_OTP')
          
          
            try:
                user_actuel=User.objects.get(email=email)
                user_actuel.set_password(password) #mot de passe
                user_actuel.save() #enregistrer
                messages.success(request,'mot de passe modifié avec succès')
                
                # Maintenir la session active si l'utilisateur était connecté
                update_session_auth_hash(request,user_actuel)
                
                #supprimer l'email en cours
                del request.session["reset_email"]
                return redirect('connexion')
                
                
            except User.DoesNotExist:
                messages.error(request,'email non verifié')
                return redirect('recevoir_OTP')
 
    return render(request,'password.html')

