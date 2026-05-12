import requests

BASE_URL = "https://api.pahrul.my.id/api/posts"


def get_posts():
    response = requests.get(BASE_URL, timeout=10)
    response.raise_for_status()
    return response.json()


def get_post_detail(post_id):
    response = requests.get(f"{BASE_URL}/{post_id}", timeout=10)
    response.raise_for_status()
    return response.json()


def add_post(data):
    response = requests.post(BASE_URL, json=data, timeout=10)
    return response


def update_post(post_id, data):
    response = requests.put(
        f"{BASE_URL}/{post_id}",
        json=data,
        timeout=10
    )
    return response


def delete_post(post_id):
    response = requests.delete(
        f"{BASE_URL}/{post_id}",
        timeout=10
    )
    return response