from django.conf import settings
from dataclasses import dataclass
import uuid
import json


@dataclass
class Budget:

    service: None

    @property
    def selector(self):
        selector = {'fields': ['BudgetStatus', 'BudgetName', 'Amount',
                               'DeliveryMethod', 'IsBudgetExplicitlyShared'],
                    'predicates': [{'field': 'BudgetStatus',
                                    'operator': 'EQUALS',
                                    'values': ['ENABLED']}]}
        return selector

    @property
    def output_fields(self):
        return ['budgetId', 'name', 'amount',
                'deliveryMethod', 'referenceCount',
                'isExplicitlyShared', 'status']

    def get_budgets(self):
        return self.format_budget(self.service.get(self.selector))

    def format_budget(self, budgets):
        del budgets["totalNumEntries"]
        del budgets["Page.Type"]
        budgets = budgets['entries']
        budgets_output = [{field: str(budget[field]) for field in self.output_fields} for budget in budgets]
        return budgets_output

    def create_standard_shopping_budget(self, data):
        budget = {
            'name': f'SENSAI_{uuid.uuid4()}',
            'amount': data['amount'],
            'deliveryMethod': data['deliveryMethod'],
            "isExplicitlyShared": False
        }

        budget_operations = [{
            'operator': 'ADD',
            'operand': budget
        }]

        budget = self.service.mutate(budget_operations)['value'][0]
        return budget

    def edit_standard_shopping_budget(self, data):
        budget = {
            'budgetId': data['budgetId'],
            'amount': data['amount']
        }

        budget_operations = [{
            'operator': 'SET',
            'operand': budget
        }]

        budget = self.service.mutate(budget_operations)['value'][0]
        return budget

    def create_smart_shopping_budget(self, data):
        budget = {
            'name': f'SENSAI_{uuid.uuid4()}',
            'amount': data['amount'],
            "isExplicitlyShared": False
        }

        budget_operations = [{
            'operator': 'ADD',
            'operand': budget
        }]

        budget = self.service.mutate(budget_operations)['value'][0]
        return budget

    def edit_smart_shopping_budget(self, data):
        budget = {
            'budgetId': data['budgetId'],
            'amount': data['amount']
        }

        budget_operations = [{
            'operator': 'SET',
            'operand': budget
        }]

        budget = self.service.mutate(budget_operations)['value'][0]
        return budget

    def create_dynamic_remarketing_budget(self, data):
        budget = {
            'name': f'SENSAI_{uuid.uuid4()}',
            'amount': data['amount'],
            'deliveryMethod': data['deliveryMethod'],
            "isExplicitlyShared": False
        }

        budget_operations = [{
            'operator': 'ADD',
            'operand': budget
        }]

        budget = self.service.mutate(budget_operations)['value'][0]
        return budget

    def edit_dynamic_remarketing_budget(self, data):
        budget = {
            'budgetId': data['budgetId'],
            'amount': data['amount']
        }

        budget_operations = [{
            'operator': 'SET',
            'operand': budget
        }]

        budget = self.service.mutate(budget_operations)['value'][0]
        return budget

    def remove_budget(self):
        pass
