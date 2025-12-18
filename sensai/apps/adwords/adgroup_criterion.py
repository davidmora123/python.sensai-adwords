from django.conf import settings
from dataclasses import dataclass


@dataclass
class AdGroupCriterion:

    service: None

    @property
    def selector(self):
        selector = {
            "fields": [
                "CriterionUse",
                "AdGroupId",
                "PartitionType",
                "CaseValue",
                "CriteriaType",
                "ParentCriterionId",
                "Labels",
            ],
        }
        return selector

    @property
    def output_fields(self):
        return [
            "adGroupId",
            "criterionUse",
            "criterion",
            "labels",
            "forwardCompatibilityMap",
            "baseCampaignId",
            "baseAdGroupId",
            "AdGroupCriterion.Type",
            "userStatus",
            "systemServingStatus",
            "approvalStatus",
            "disapprovalReasons",
            "firstPageCpc",
            "topOfPageCpc",
            "firstPositionCpc",
            "qualityInfo",
            "biddingStrategyConfiguration",
            "bidModifier",
            "finalUrls",
            "finalMobileUrls",
            "finalAppUrls",
            "trackingUrlTemplate",
            "finalUrlSuffix",
            "urlCustomParameters",
        ]

    @property
    def criterion_fields(self):
        return ["id", "type", "partitionType", "parentCriterionId", "caseValue"]

    def map(self, entity):
        fields = dir(entity)
        result = {}
        for f in fields:
            try:
                if type(entity) == list:
                    for elem in entity:
                        self.map(elem)
                elif f == "criterion":
                    result[f] = self.map(getattr(entity, f))
                else:
                    result[f] = getattr(entity, f)
            except Exception as err:
                result = {"err": str(err)}
        return result

    def format_adgroup_criterion(self, adgroup_criterion, single=False):
        if "entries" in adgroup_criterion:
            adgroup_criterion_output = [
                self.map(a_c) for a_c in adgroup_criterion["entries"]
            ]
        else:
            adgroup_criterion_output = {
                field: adgroup_criterion[field] for field in self.output_fields
            }
        return adgroup_criterion_output

    def get_criterions(self):
        criterions = self.service.get(self.selector)
        return self.format_adgroup_criterion(criterions)

    def create_adgroup_criterion(self, adgroup_id, data):
        """
        Links the provided ad group and user lists.
        """
        criterion_ids = []

        for user_list in data:
            user_list_ = {
                "xsi_type": "CriterionUserList",
                "userListId": user_list["id"],
            }

            ad_group_criterion = {
                "xsi_type": "BiddableAdGroupCriterion",
                "criterion": user_list_,
                "adGroupId": adgroup_id,
            }

            if "bidModifier" in user_list:
                ad_group_criterion["bidModifier"] = user_list["bidModifier"]

            operations = [{"operator": "ADD", "operand": ad_group_criterion}]
            criterion_id = self.service.mutate(operations)["value"][0]["criterion"][
                "id"
            ]
            criterion_ids.append(criterion_id)

        return criterion_ids

    def create_adgroup_criterion_product_partition(self, ad_group_id, data):
        """
        Create basic product partition for adgroup.
        """
        criterion_ids = []
        if data["create_group"]:
            for partition in data["partitions"]:
                partition_object = {
                    "xsi_type": "ProductPartition",
                    "partitionType": "SUBDIVISION",
                    "caseValue": partition["dimension"],
                }

                ad_group_criterion = {
                    "xsi_type": "BiddableAdGroupCriterion",
                    "criterion": partition_object,
                    "adGroupId": ad_group_id,
                }

                operations = [{"operator": "ADD", "operand": ad_group_criterion}]
                criterion_id = self.service.mutate(operations)["value"][0]["criterion"][
                    "id"
                ]
                criterion_ids.append(criterion_id)
        else:
            partition_object = {
                "xsi_type": "ProductPartition",
                "partitionType": "UNIT",
            }

            ad_group_criterion = {
                "xsi_type": "BiddableAdGroupCriterion",
                "criterion": partition_object,
                "adGroupId": ad_group_id,
                "biddingStrategyConfiguration": {
                    "bids": [
                        {
                            "xsi_type": "CpcBid",
                            "bid": {"xsi_type": "Money", "microAmount": "100000"},
                        }
                    ],
                },
            }

            operations = [{"operator": "ADD", "operand": ad_group_criterion}]
            criterion_id = self.service.mutate(operations)["value"][0]["criterion"][
                "id"
            ]
            criterion_ids.append(criterion_id)

        return criterion_ids

    def create_smart_adgroup_criterion_product_partition(self, ad_group_id, data):
        """
        Create basic product partition for adgroup.
        """
        criterion_ids = []
        if data["create_group"]:
            for partition in data["partitions"]:
                partition_object = {
                    "xsi_type": "ProductPartition",
                    "partitionType": "SUBDIVISION",
                    "caseValue": data["dimension"],
                }

                ad_group_criterion = {
                    "xsi_type": "BiddableAdGroupCriterion",
                    "criterion": partition_object,
                    "adGroupId": ad_group_id,
                }

                operations = [{"operator": "ADD", "operand": ad_group_criterion}]
                criterion_id = self.service.mutate(operations)["value"][0]["criterion"][
                    "id"
                ]
                criterion_ids.append(criterion_id)
        else:
            partition_object = {
                "xsi_type": "ProductPartition",
                "partitionType": "UNIT",
            }

            ad_group_criterion = {
                "xsi_type": "BiddableAdGroupCriterion",
                "criterion": partition_object,
                "adGroupId": ad_group_id,
            }

            operations = [{"operator": "ADD", "operand": ad_group_criterion}]
            criterion_id = self.service.mutate(operations)["value"][0]["criterion"][
                "id"
            ]
            criterion_ids.append(criterion_id)
        return criterion_ids

    def create_adgroup_criterion_bid_adjustment(self, adgroup_id, data):
        criterion_ids = []
        for criterion in data:
            operation = {
                "operator": "ADD",
                "operand": {
                    "adGroupId": adgroup_id,
                    "criterion": {
                        "xsi_type": data["criteria"],
                        "id": criterion["criterion_id"],
                    },
                    "bidModifier": criterion["bid_modifier"],
                },
            }
            criterion_id = self.service.mutate(operation)["value"][0]["criterion"]["id"]
            criterion_ids.append(criterion_id)
        return criterion_ids

    def create_negative_keyword_criteria(self, adgroup_id, data):
        criteria = {
            "xsi_type": "NegativeAdGroupCriterion",
            "adGroupId": adgroup_id,
            "criterion": {
                "xsi_type": "Keyword",
                "text": data["keyword"],
                "matchType": data["matchType"],
            },
        }

        operation = {"operator": "ADD", "operand": criteria}

        criterion_id = self.service.mutate(operation)["value"][0]["criterion"]["id"]

        return criterion_id
