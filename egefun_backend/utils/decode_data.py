from utils.base64 import unbase64


def decode_data(attr_number: int, data: str):
    decoded_data = unbase64(data)
    if ":" not in decoded_data:
        return None

    parsed_data = decoded_data.split(":")
    if len(parsed_data) != attr_number:
        return None

    return [val for val in parsed_data]
