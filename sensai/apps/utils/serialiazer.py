from typing import Any

from dataclasses import dataclass

from .shop_classification import ShopClassification

from .shopify_classification import ShopifyClassification

from .tracker_classification import TrackerClassification

from .analytics_classification import AnalyticsClassification

from .woocommerce_classification import WoocommerceClassification


class SerializerFactory:
    def get_serializer(self, company, reference, data, pipeline):
        if reference == 'shop':
            return ShopClassification(company, reference, data, pipeline)

        elif reference == 'shopify':
            return ShopifyClassification(company, reference, data, pipeline)

        elif reference == 'tracker':
            return TrackerClassification(company, reference, data, pipeline)

        elif reference == 'analytics':
            return AnalyticsClassification(company, reference, data, pipeline)

        elif reference == 'woocommerce':
            return WoocommerceClassification(company, reference, data, pipeline)

        else:
            raise ValueError(reference)


factory = SerializerFactory()


class ObjectSerializer:
    def serializer(self, serializable):

        reference = serializable.reference

        data = serializable.data

        pipeline = serializable.pipeline

        serializer = factory.get_serializer(
            serializable.company, reference, data, pipeline)

        serializable.serialize(serializer)

        return serializer.main()


@dataclass
class SourceClassification:

    company: object

    reference: str

    data: Any = None

    pipeline: Any = None

    @property
    def collection(self):
        return self.company.collection

    def serialize(self, serializer):

        serializer.get_data()

        serializer.format_data()


def data_classification(company, reference, data=None, pipeline=None):
    # Classification
    try:
        src = SourceClassification(company, reference, data, pipeline)
        data_classificated = ObjectSerializer().serializer(src)

    except Exception as error:
        raise error

    return data_classificated
