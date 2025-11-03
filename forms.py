"""
Formulaires avec validation pour l'application L'univers RPJ
Utilise WTForms pour la validation côté serveur
"""

from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, PasswordField, TextAreaField, FloatField, IntegerField, SelectField, BooleanField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError, Optional, NumberRange
from models import User, Product

class LoginForm(FlaskForm):
    """Formulaire de connexion"""
    email = StringField('Email', 
                       validators=[
                           DataRequired(message='Email requis'),
                           Email(message='Email invalide')
                       ])
    mot_de_passe = PasswordField('Mot de passe',
                                validators=[
                                    DataRequired(message='Mot de passe requis')
                                ])
    remember = BooleanField('Se souvenir de moi')

class RegistrationForm(FlaskForm):
    """Formulaire d'inscription"""
    nom = StringField('Nom complet',
                     validators=[
                         DataRequired(message='Nom requis'),
                         Length(min=3, max=100, message='Le nom doit contenir entre 3 et 100 caractères')
                     ])
    email = StringField('Email',
                       validators=[
                           DataRequired(message='Email requis'),
                           Email(message='Email invalide')
                       ])
    mot_de_passe = PasswordField('Mot de passe',
                                validators=[
                                    DataRequired(message='Mot de passe requis'),
                                    Length(min=6, message='Le mot de passe doit contenir au moins 6 caractères')
                                ])
    confirm_password = PasswordField('Confirmer le mot de passe',
                                    validators=[
                                        DataRequired(message='Confirmation requise'),
                                        EqualTo('mot_de_passe', message='Les mots de passe ne correspondent pas')
                                    ])
    telephone = StringField('Téléphone',
                           validators=[
                               Optional(),
                               Length(max=20)
                           ])
    
    def validate_email(self, email):
        """Vérifie que l'email n'est pas déjà utilisé"""
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Cet email est déjà utilisé. Veuillez en choisir un autre.')

class ProductForm(FlaskForm):
    """Formulaire d'ajout/modification de produit"""
    nom = StringField('Nom du produit',
                     validators=[
                         DataRequired(message='Nom requis'),
                         Length(min=3, max=200, message='Le nom doit contenir entre 3 et 200 caractères')
                     ])
    description = TextAreaField('Description',
                               validators=[
                                   DataRequired(message='Description requise'),
                                   Length(min=10, message='La description doit contenir au moins 10 caractères')
                               ])
    prix = FloatField('Prix (FCFA)',
                     validators=[
                         DataRequired(message='Prix requis'),
                         NumberRange(min=0, message='Le prix doit être positif')
                     ])
    prix_promo = FloatField('Prix promotionnel',
                           validators=[
                               Optional(),
                               NumberRange(min=0, message='Le prix doit être positif')
                           ])
    stock = IntegerField('Stock',
                        validators=[
                            DataRequired(message='Stock requis'),
                            NumberRange(min=0, message='Le stock ne peut pas être négatif')
                        ])
    categorie_id = SelectField('Catégorie',
                              coerce=int,
                              validators=[DataRequired(message='Catégorie requise')])
    marque = StringField('Marque',
                        validators=[Optional(), Length(max=100)])
    reference = StringField('Référence',
                           validators=[Optional(), Length(max=50)])
    image = StringField('URL de l\'image',
                       validators=[Optional(), Length(max=255)])
    image_file = FileField('Upload image',
                          validators=[
                              FileAllowed(['jpg', 'jpeg', 'png', 'gif', 'webp'], 
                                        'Seules les images sont autorisées')
                          ])
    en_vedette = BooleanField('Produit en vedette')
    actif = BooleanField('Actif', default=True)
    
    def validate_prix_promo(self, prix_promo):
        """Vérifie que le prix promo est inférieur au prix normal"""
        if prix_promo.data and self.prix.data:
            if prix_promo.data >= self.prix.data:
                raise ValidationError('Le prix promotionnel doit être inférieur au prix normal')

class OrderForm(FlaskForm):
    """Formulaire de commande"""
    nom_destinataire = StringField('Nom du destinataire',
                                  validators=[
                                      DataRequired(message='Nom requis'),
                                      Length(max=100)
                                  ])
    telephone_destinataire = StringField('Téléphone',
                                        validators=[
                                            DataRequired(message='Téléphone requis'),
                                            Length(max=20)
                                        ])
    adresse_livraison = TextAreaField('Adresse de livraison',
                                     validators=[
                                         DataRequired(message='Adresse requise')
                                     ])
    ville = StringField('Ville',
                       validators=[
                           DataRequired(message='Ville requise'),
                           Length(max=100)
                       ])
    code_postal = StringField('Code postal',
                             validators=[Optional(), Length(max=20)])
    mode_paiement = SelectField('Mode de paiement',
                               choices=[
                                   ('mobile_money', 'Mobile Money'),
                                   ('carte', 'Carte bancaire'),
                                   ('paypal', 'PayPal'),
                                   ('livraison', 'Paiement à la livraison')
                               ],
                               validators=[DataRequired(message='Mode de paiement requis')])
    notes = TextAreaField('Notes (optionnel)',
                         validators=[Optional(), Length(max=500)])

class ReviewForm(FlaskForm):
    """Formulaire d'avis client"""
    note = IntegerField('Note',
                       validators=[
                           DataRequired(message='Note requise'),
                           NumberRange(min=1, max=5, message='La note doit être entre 1 et 5')
                       ])
    titre = StringField('Titre de l\'avis',
                       validators=[
                           Optional(),
                           Length(max=200)
                       ])
    commentaire = TextAreaField('Votre avis',
                               validators=[
                                   DataRequired(message='Commentaire requis'),
                                   Length(min=10, max=1000, 
                                         message='Le commentaire doit contenir entre 10 et 1000 caractères')
                               ])

class SearchForm(FlaskForm):
    """Formulaire de recherche"""
    q = StringField('Rechercher',
                   validators=[
                       DataRequired(message='Veuillez entrer un terme de recherche'),
                       Length(min=2, max=100)
                   ])
    categorie = SelectField('Catégorie',
                          coerce=int,
                          validators=[Optional()])

class ProfileForm(FlaskForm):
    """Formulaire de modification de profil"""
    nom = StringField('Nom complet',
                     validators=[
                         DataRequired(message='Nom requis'),
                         Length(min=3, max=100)
                     ])
    email = StringField('Email',
                       validators=[
                           DataRequired(message='Email requis'),
                           Email(message='Email invalide')
                       ])
    telephone = StringField('Téléphone',
                           validators=[Optional(), Length(max=20)])
    adresse = TextAreaField('Adresse',
                           validators=[Optional()])

class PasswordChangeForm(FlaskForm):
    """Formulaire de changement de mot de passe"""
    ancien_mot_de_passe = PasswordField('Ancien mot de passe',
                                       validators=[
                                           DataRequired(message='Ancien mot de passe requis')
                                       ])
    nouveau_mot_de_passe = PasswordField('Nouveau mot de passe',
                                        validators=[
                                            DataRequired(message='Nouveau mot de passe requis'),
                                            Length(min=6, message='Le mot de passe doit contenir au moins 6 caractères')
                                        ])
    confirm_password = PasswordField('Confirmer le nouveau mot de passe',
                                    validators=[
                                        DataRequired(message='Confirmation requise'),
                                        EqualTo('nouveau_mot_de_passe', 
                                              message='Les mots de passe ne correspondent pas')
                                    ])

class CouponForm(FlaskForm):
    """Formulaire de création de coupon"""
    code = StringField('Code du coupon',
                      validators=[
                          DataRequired(message='Code requis'),
                          Length(min=3, max=50)
                      ])
    description = StringField('Description',
                            validators=[Optional(), Length(max=200)])
    type_reduction = SelectField('Type de réduction',
                                choices=[
                                    ('pourcentage', 'Pourcentage'),
                                    ('montant', 'Montant fixe')
                                ],
                                validators=[DataRequired()])
    valeur = FloatField('Valeur',
                       validators=[
                           DataRequired(message='Valeur requise'),
                           NumberRange(min=0, message='La valeur doit être positive')
                       ])
    montant_minimum = FloatField('Montant minimum d\'achat',
                                validators=[
                                    Optional(),
                                    NumberRange(min=0)
                                ])
    utilisations_max = IntegerField('Nombre d\'utilisations maximum',
                                   validators=[
                                       Optional(),
                                       NumberRange(min=1)
                                   ])

class CategoryForm(FlaskForm):
    """Formulaire de catégorie"""
    nom = StringField('Nom de la catégorie',
                     validators=[
                         DataRequired(message='Nom requis'),
                         Length(min=3, max=100)
                     ])
    description = TextAreaField('Description',
                               validators=[Optional()])
    image = StringField('URL de l\'image',
                       validators=[Optional(), Length(max=255)])
    ordre = IntegerField('Ordre d\'affichage',
                        validators=[Optional(), NumberRange(min=0)])
    actif = BooleanField('Active', default=True)