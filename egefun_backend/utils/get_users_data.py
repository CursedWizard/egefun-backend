import requests

def get_user_data(vk_id: str, access_token: str):
    req = requests.post(
    'https://api.vk.com/method/users.get',
    data={
        'fields': 'photo_200,photo_100',
        'user_ids': vk_id,
        "access_token": access_token,
        "lang": "ru",
        "v": "5.131"})

    content = req.json()
    if content.get('response', None):
        return {
            'photo_200': content['response'][0]['photo_200'],
            'photo_100': content['response'][0]['photo_100'],
            'first_name': content['response'][0]['first_name'],
            'last_name': content['response'][0]['last_name']
        }
    else:
        print('Ошибка в получении данных')
        return None
