""" Add utils to customize native auth configurations """

from rest_framework_jwt.utils import jwt_payload_handler

def jwt_custom_payload_handler(user):
    """ Add company_id to jwt token """
    payload = jwt_payload_handler(user)
    payload['company_id'] = user.company_id
    return payload
