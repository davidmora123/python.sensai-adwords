from dataclasses import dataclass

@dataclass 
class ProductPartitionBuilder:

    service: None
    next_id: int
    operations: list
    adgroup_id: int

    def create_subdivision(self, data, parent=None):
        division = {
            'xsi_type': 'ProductPartition',
            'partitionType': 'SUBDIVISION',
            'id': str(self.next_id)
        }

        if parent:
            division['parentCriterionId'] = str(parent['id'])
            division['caseValue'] = {"xsi_type": data['xsi_type'], "value": data['caseValue']}
        
        if data is not None and data['caseValue'] == 'Other':
            del division['caseValue']['value']

        adgroup_criterion = {
            'xsi_type': 'BiddableAdGroupCriterion',
            'adGroupId': self.adgroup_id,
            'criterion': division
        }

        self.next_id -= 1
        self.operations.append(self.create_operation(adgroup_criterion))

        return division
    
    def create_unit(self, data, parent=None):
        unit = {
            'xsi_type': 'ProductPartition',
            'partitionType': 'UNIT'
        }


        if parent:
          unit['parentCriterionId'] = str(parent['id'])
          unit['caseValue'] = {"xsi_type": data['xsi_type'], "value": data['caseValue']}

        if data is not None and data['caseValue'] == 'Other':
            del unit['caseValue']['value']
        
        if 'bid_amount' in data and data['bid_amount'] > 0:
            bidding_strategy_configuration = {
              'bids': [{
                  'xsi_type': 'CpcBid',
                  'bid': {
                      'xsi_type': 'Money',
                      'microAmount':data['bid_amount']
                  }
              }]
            }

            adgroup_criterion = {
              'xsi_type': 'BiddableAdGroupCriterion',
              'adGroupId': self.adgroup_id,
              'biddingStrategyConfiguration': bidding_strategy_configuration
            }
        else:
            adgroup_criterion = {
              'xsi_type': 'NegativeAdGroupCriterion',
              'adGroupId': self.adgroup_id,
            }

        adgroup_criterion['criterion'] = unit
        self.operations.append(self.create_operation(adgroup_criterion))
        return unit
    
    def create_operation(self, criterion):
        operation = {
            'operator': 'ADD',
            'operand': criterion
        }
        return operation


    def build_tree(self, data, parent=None):
        if len(data['children']) > 0:
            if data['category']["xsi_type"] == "root":
                parent = self.create_subdivision(None)
            else:
                parent = self.create_subdivision(data['category'], parent)
            for category in data['children']:
                self.build_tree(category, parent)
        elif len(data['children']) is 0:
            unit = self.create_unit(data['category'], parent)
        return self.operations

    def send_tree(self, data):
        tree = self.build_tree(data)
        criterion_ids = []
        self.service.mutate(self.operations)
        return {"ci": criterion_ids, "tree": tree}
