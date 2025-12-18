from django.conf import settings
from dataclasses import dataclass
import requests
import uuid

@dataclass
class Asset:

    service: None
    
    @property
    def selector(self):
        """
        Asset fields selector in call.
        """
        selector = {'fields': ['AssetId', 'AssetName', 'AssetStatus', 'ImageFileSize', 'ImageHeight', 'ImageWidth', 'ImageFullSizeUrl']}
        return selector
    
    @property
    def output_fields(self):
        """
        Fields to return in response.
        """
        return ['assetId', 'assetName',
                'assetStatus']

    def format_asset(self, asset, single=False):
        """
        Format assets to json.
        """
        del asset['totalNumEntries']
        del asset['Page.Type']
        asset_output = []
        for asset in asset['entries']:
            simple_img = {}
            for field in self.output_fields:
                try:
                    image_width = asset['fullSizeInfo']['imageWidth']
                    image_height = asset['fullSizeInfo']['imageHeight']
                    image_url = asset['fullSizeInfo']['imageUrl']
                    fullSizeInfo = {'imageWidth': image_width,
                                    'imageHeight': image_height,
                                    'imageUrl': image_url}
                except KeyError:
                    fullSizeInfo = {}
                simple_img = {field: asset[field] for field in self.output_fields}
                simple_img.update({"fullSizeInfo": fullSizeInfo})
            asset_output.append(simple_img)
        return asset_output

    def get_assets(self):
        """
        Get customer assets.
        """
        return self.format_asset(self.service.get(self.selector))
    
    def upload_image(self, data):
        """
        Uploads the image from the specified url.
        """
        image_asset = {
          'xsi_type': 'ImageAsset',
          'imageData': data,
          'assetName': f'SENSAI_{uuid.uuid4()}',
        }

        operation = {
          'operator': 'ADD',
          'operand': image_asset
        }

        result = self.service.mutate(operation)

        return result['value'][0]['assetId']