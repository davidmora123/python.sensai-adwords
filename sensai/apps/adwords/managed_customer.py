from django.conf import settings
from dataclasses import dataclass

@dataclass
class ManagedCustomer:
    
    service: None
    client_customer_id: int
    
    @property
    def selector(self):
        selector = {
            "fields": ['Name', 'CustomerId', 'CanManageClients',
                       'CurrencyCode', 'DateTimeZone', 'TestAccount'],
            "predicates": [
                            {'field': 'CanManageClients',
                             'operator': 'IN',
                             'values': [True, False]}
            ]
        }
        return selector
    
    def get_managed_customers(self):
        return self.service.get(self.selector)
   
    def extend_invitation(self):
        invitation = {
            "managerCustomerId": settings.ADWORDS_CUSTOMER_ID,
            "clientCustomerId": self.client_customer_id,
            "linkStatus": "PENDING"

        }
        
        managed_customer_operations = [{'operator': 'ADD', 'operand': invitation}]
        
        invite = self.service.mutateLink(managed_customer_operations)
        return invite
    
    def accept_invitation(self):
        invitation = {
            "managerCustomerId": settings.ADWORDS_CUSTOMER_ID,
            "clientCustomerId": self.client_customer_id,
            "linkStatus": "ACTIVE"

        }
        
        managed_customer_operations = [{'operator': 'SET', 'operand': invitation}]
        
        invite = self.service.mutateLink(managed_customer_operations)
        return invite
        
    def get_pending_invitations(self, selector):
        return self.service.getPendingInvitations(selector)        