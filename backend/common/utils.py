import hashlib
import time
import uuid


def generate_order_id(prefix='ORD'):
    timestamp = str(int(time.time() * 1000))
    short_uuid = uuid.uuid4().hex[:8].upper()
    return f'{prefix}{timestamp}{short_uuid}'


def md5(text):
    return hashlib.md5(str(text).encode('utf-8')).hexdigest()
