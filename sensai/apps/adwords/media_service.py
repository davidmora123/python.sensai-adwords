from django.conf import settings
from dataclasses import dataclass
from django.core.files.base import ContentFile
import requests
import uuid

@dataclass
class MediaService:

    service: None
    
    @property
    def selector(self):
        selector = {'fields': ['AssetId', 'AssetName', 'ImageFileSize',
                               'AssetStatus', 'ImageHeight', 'ImageWidth',
                               'ImageFullSizeUrl']}
        return selector
    
    def get_media(self):
        return self.service.get(self.selector)
    
    def upload_image(self, data):
        """
        Uploads the image from the specified url.
        """
        image_request = requests.get(data)
        image_asset = {
          'xsi_type': 'ImageAsset',
          'imageData': image_request,
          'assetName': f'SENSAI_{uuid.uuid4()}',
        }

        operation = {
          'operator': 'ADD',
          'operand': image_asset
        }

        result = self.service.mutate(operation)

        return result['value'][0]['assetId']