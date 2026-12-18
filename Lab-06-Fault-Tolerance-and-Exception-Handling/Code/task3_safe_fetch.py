import time
import requests
from requests.exceptions import Timeout, ConnectionError, HTTPError, JSONDecodeError
API_URL = "https://official-joke-api.appspot.com/jokes/random"

def safe_fetch(url, retries=3, delay=1):
    for attempt in range(1, retries + 1):
        try:
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            data = response.json()
        except Timeout:
            print(f"Attempt {attempt}/{retries} failed: request timed out")
        except ConnectionError:
            print(f"Attempt {attempt}/{retries} failed: connection error")
        except HTTPError as e:
            print(f"Attempt {attempt}/{retries} failed: HTTP error ({e})")
        except JSONDecodeError:
            print(f"Attempt {attempt}/{retries} failed: response is not valid JSON")
        else:
            return {"status": "success", "data": data}
        if attempt < retries:
            time.sleep(delay)
    print("All retries failed. Returning fallback value.")
    return {"status": "fallback", "data": None}
if __name__ == "__main__":
    result = safe_fetch(API_URL)
    print(result)
