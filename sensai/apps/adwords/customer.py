from django.conf import settings
from dataclasses import dataclass

@dataclass
class Customer:
    
    service: None
    
    @property
    def selector(self):
        selector = {
            "fields": ['Name', 'CustomerId', 'CanManageClients',
                       'CurrencyCode', 'DateTimeZone', 'TestAccount',
                       'TrackingUrlTemplate', 'FinalUrlSuffix'],
            "predicates": [
                            {'field': 'CanManageClients',
                             'operator': 'IN',
                             'values': [True, False]}
            ]
        }
        return selector

    @property
    def output_fields(self):
        return ['customerId', 'currencyCode', 'dateTimeZone',
                'descriptiveName', 'canManageClients', 
                'testAccount', 'autoTaggingEnabled', 
                'trackingUrlTemplate', 'finalUrlSuffix',]
    

    def format_customers(self, customers, single=False):
        if single:
            output = {field: customers[field] for field in self.output_fields}
        else:
            output = [{field: customer[field] for field in self.output_fields} for customer in customers]
        return output

    def get_customers(self):
        customers = self.service.getCustomers(self.selector)
        return self.format_customers(customers)

    def edit_customer(self, customer_id, data):
        fields = list(data.keys())
        customer = {field: data[field] for field in fields}
        customer.update({"customerId": customer_id})
        customer = self.service.mutate(customer)
        return self.format_customers(customer, single=True)