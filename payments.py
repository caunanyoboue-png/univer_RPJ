"""
Gestion des paiements pour l'application L'univers RPJ
Intégration avec PayPal, Mobile Money, etc.
"""

import requests
import json
from datetime import datetime
from flask import current_app

class PaymentProcessor:
    """Classe de base pour le traitement des paiements"""
    
    def __init__(self):
        self.api_key = None
        self.api_secret = None
    
    def process_payment(self, amount, order_id, **kwargs):
        """Traite un paiement"""
        raise NotImplementedError
    
    def verify_payment(self, transaction_id):
        """Vérifie le statut d'un paiement"""
        raise NotImplementedError
    
    def refund_payment(self, transaction_id, amount=None):
        """Rembourse un paiement"""
        raise NotImplementedError

class MobileMoneyProcessor(PaymentProcessor):
    """
    Processeur de paiement Mobile Money
    Compatible avec Orange Money, MTN Money, Moov Money
    """
    
    def __init__(self, operator='orange'):
        super().__init__()
        self.operator = operator
        self.api_endpoints = {
            'orange': 'https://api.orange.com/orange-money-webpay/ci/v1',
            'mtn': 'https://api.mtn.ci/collection/v1_0',
            'moov': 'https://api.moov-africa.ci/v1'
        }
        self.api_key = current_app.config.get(f'{operator.upper()}_API_KEY')
        self.api_secret = current_app.config.get(f'{operator.upper()}_API_SECRET')
    
    def process_payment(self, amount, order_id, phone_number, **kwargs):
        """
        Initie un paiement Mobile Money
        
        Args:
            amount: Montant en FCFA
            order_id: ID de la commande
            phone_number: Numéro de téléphone du payeur
        
        Returns:
            dict: Résultat de la transaction
        """
        try:
            # Préparer les données
            payload = {
                'amount': amount,
                'currency': 'XOF',
                'order_id': str(order_id),
                'phone': phone_number,
                'return_url': kwargs.get('return_url'),
                'cancel_url': kwargs.get('cancel_url'),
                'merchant_name': 'L\'univers RPJ'
            }
            
            # Headers
            headers = {
                'Authorization': f'Bearer {self._get_access_token()}',
                'Content-Type': 'application/json'
            }
            
            # Appel API (simulation pour le développement)
            if current_app.config.get('TESTING') or current_app.config.get('DEBUG'):
                return self._simulate_payment(payload)
            
            # Appel API réel
            endpoint = self.api_endpoints.get(self.operator)
            response = requests.post(
                f'{endpoint}/payment',
                json=payload,
                headers=headers,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    'success': True,
                    'transaction_id': data.get('transaction_id'),
                    'status': 'pending',
                    'message': 'Paiement initié. Vérifiez votre téléphone.'
                }
            else:
                return {
                    'success': False,
                    'message': 'Erreur lors de l\'initiation du paiement'
                }
        
        except Exception as e:
            return {
                'success': False,
                'message': f'Erreur: {str(e)}'
            }
    
    def verify_payment(self, transaction_id):
        """Vérifie le statut d'un paiement Mobile Money"""
        try:
            # Simulation en mode développement
            if current_app.config.get('TESTING') or current_app.config.get('DEBUG'):
                return {
                    'success': True,
                    'status': 'completed',
                    'transaction_id': transaction_id
                }
            
            # Appel API réel
            headers = {
                'Authorization': f'Bearer {self._get_access_token()}',
            }
            
            endpoint = self.api_endpoints.get(self.operator)
            response = requests.get(
                f'{endpoint}/payment/{transaction_id}',
                headers=headers,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    'success': True,
                    'status': data.get('status'),
                    'transaction_id': transaction_id
                }
            else:
                return {
                    'success': False,
                    'message': 'Transaction introuvable'
                }
        
        except Exception as e:
            return {
                'success': False,
                'message': f'Erreur: {str(e)}'
            }
    
    def _get_access_token(self):
        """Obtient un token d'accès pour l'API"""
        # TODO: Implémenter l'authentification OAuth
        return 'mock_token_for_development'
    
    def _simulate_payment(self, payload):
        """Simule un paiement pour le développement"""
        import uuid
        return {
            'success': True,
            'transaction_id': str(uuid.uuid4()),
            'status': 'pending',
            'message': 'Paiement simulé (mode développement)'
        }

class PayPalProcessor(PaymentProcessor):
    """Processeur de paiement PayPal"""
    
    def __init__(self):
        super().__init__()
        self.api_key = current_app.config.get('PAYPAL_CLIENT_ID')
        self.api_secret = current_app.config.get('PAYPAL_SECRET')
        self.mode = current_app.config.get('PAYPAL_MODE', 'sandbox')
        self.base_url = 'https://api-m.sandbox.paypal.com' if self.mode == 'sandbox' \
                       else 'https://api-m.paypal.com'
    
    def process_payment(self, amount, order_id, **kwargs):
        """
        Crée un paiement PayPal
        
        Args:
            amount: Montant en FCFA
            order_id: ID de la commande
        
        Returns:
            dict: Résultat avec approval_url pour redirection
        """
        try:
            # Convertir FCFA en EUR (taux approximatif)
            amount_eur = amount / 656  # 1 EUR ≈ 656 FCFA
            
            # Obtenir le token d'accès
            access_token = self._get_access_token()
            
            # Créer le paiement
            headers = {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {access_token}'
            }
            
            payload = {
                'intent': 'CAPTURE',
                'purchase_units': [{
                    'reference_id': str(order_id),
                    'amount': {
                        'currency_code': 'EUR',
                        'value': f'{amount_eur:.2f}'
                    }
                }],
                'application_context': {
                    'return_url': kwargs.get('return_url'),
                    'cancel_url': kwargs.get('cancel_url'),
                    'brand_name': 'L\'univers RPJ',
                    'locale': 'fr-FR',
                    'landing_page': 'BILLING',
                    'user_action': 'PAY_NOW'
                }
            }
            
            # Simulation en mode développement
            if current_app.config.get('TESTING') or current_app.config.get('DEBUG'):
                return self._simulate_paypal_payment(payload)
            
            response = requests.post(
                f'{self.base_url}/v2/checkout/orders',
                json=payload,
                headers=headers,
                timeout=30
            )
            
            if response.status_code == 201:
                data = response.json()
                approval_url = next(
                    (link['href'] for link in data.get('links', []) 
                     if link['rel'] == 'approve'),
                    None
                )
                
                return {
                    'success': True,
                    'order_id': data['id'],
                    'approval_url': approval_url,
                    'status': data['status']
                }
            else:
                return {
                    'success': False,
                    'message': 'Erreur lors de la création du paiement PayPal'
                }
        
        except Exception as e:
            return {
                'success': False,
                'message': f'Erreur PayPal: {str(e)}'
            }
    
    def capture_payment(self, paypal_order_id):
        """Capture un paiement PayPal après approbation"""
        try:
            access_token = self._get_access_token()
            
            headers = {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {access_token}'
            }
            
            response = requests.post(
                f'{self.base_url}/v2/checkout/orders/{paypal_order_id}/capture',
                headers=headers,
                timeout=30
            )
            
            if response.status_code == 201:
                data = response.json()
                return {
                    'success': True,
                    'status': data['status'],
                    'transaction_id': data['id']
                }
            else:
                return {
                    'success': False,
                    'message': 'Erreur lors de la capture du paiement'
                }
        
        except Exception as e:
            return {
                'success': False,
                'message': f'Erreur: {str(e)}'
            }
    
    def _get_access_token(self):
        """Obtient un token d'accès PayPal"""
        try:
            auth = (self.api_key, self.api_secret)
            response = requests.post(
                f'{self.base_url}/v1/oauth2/token',
                auth=auth,
                data={'grant_type': 'client_credentials'},
                timeout=30
            )
            
            if response.status_code == 200:
                return response.json()['access_token']
            else:
                raise Exception('Impossible d\'obtenir le token PayPal')
        
        except Exception as e:
            print(f'Erreur token PayPal: {e}')
            return 'mock_token_for_development'
    
    def _simulate_paypal_payment(self, payload):
        """Simule un paiement PayPal pour le développement"""
        import uuid
        return {
            'success': True,
            'order_id': str(uuid.uuid4()),
            'approval_url': 'https://www.sandbox.paypal.com/checkoutnow?token=MOCK_TOKEN',
            'status': 'CREATED'
        }

class PaymentService:
    """Service de gestion des paiements"""
    
    @staticmethod
    def process_payment(mode_paiement, amount, order_id, **kwargs):
        """
        Traite un paiement selon le mode choisi
        
        Args:
            mode_paiement: 'mobile_money', 'paypal', 'carte', 'livraison'
            amount: Montant
            order_id: ID de la commande
            **kwargs: Paramètres supplémentaires
        
        Returns:
            dict: Résultat du paiement
        """
        if mode_paiement == 'mobile_money':
            operator = kwargs.get('operator', 'orange')
            processor = MobileMoneyProcessor(operator)
            return processor.process_payment(
                amount, 
                order_id, 
                kwargs.get('phone_number')
            )
        
        elif mode_paiement == 'paypal':
            processor = PayPalProcessor()
            return processor.process_payment(amount, order_id, **kwargs)
        
        elif mode_paiement == 'livraison':
            # Paiement à la livraison - pas de traitement immédiat
            return {
                'success': True,
                'status': 'pending',
                'message': 'Paiement à la livraison confirmé'
            }
        
        else:
            return {
                'success': False,
                'message': f'Mode de paiement non supporté: {mode_paiement}'
            }
    
    @staticmethod
    def verify_payment(mode_paiement, transaction_id):
        """Vérifie le statut d'un paiement"""
        if mode_paiement == 'mobile_money':
            processor = MobileMoneyProcessor()
            return processor.verify_payment(transaction_id)
        
        # Ajouter d'autres vérifications selon le mode
        
        return {
            'success': False,
            'message': 'Vérification non disponible pour ce mode de paiement'
        }