# import nltk
# from nltk.corpus import stopwords
# from nltk.tokenize import word_tokenize

# # Télécharger les ressources nécessaires
# nltk.download('punkt')
# nltk.download('stopwords')

# def resumir_phrase(phrase):
#     # Tokenisation de la phrase
#     mots = word_tokenize(phrase.lower())
    
#     # Liste des mots vides (stop words)
#     stop_words = set(stopwords.words('french'))
    
#     # Filtrer les mots vides
#     mots_cles = [mot for mot in mots if mot not in stop_words and mot.isalpha()]
    
#     # Retourner les mots clés sous forme de titre
#     return " ".join(mots_cles)

# # Exemple d'utilisation
# phrase = "Les étudiants ont étudié de manière intensive pour réussir leurs examens de fin d'année avec de bons résultats."
# titre = resumir_phrase(phrase)
# print(titre)  # Sortie : "étudiants étudié manière intensive réussir examens fin année résultats"
