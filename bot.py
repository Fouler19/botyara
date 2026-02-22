import telebot
import requests
import time

TELEGRAM_TOKEN = ""
LEONARDO_API_KEY = ""

bot = telebot.TeleBot(TELEGRAM_TOKEN)

class LeonardoAPI:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://cloud.leonardo.ai/api/rest/v1/generations"

    def generate_image(self, prompt):
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        data = {
            "prompt": prompt,
            "num_images": 1,
            "width": 512,
            "height": 512
        }

        response = requests.post(self.base_url, json=data, headers=headers)

        if response.status_code != 200:
            return None

        generation_id = response.json()["sdGenerationJob"]["generationId"]
        status_url = f"{self.base_url}/{generation_id}"

        while True:
            result = requests.get(status_url, headers=headers)
            result_json = result.json()

            if result_json["generations_by_pk"]["status"] == "COMPLETE":
                return result_json["generations_by_pk"]["generated_images"][0]["url"]

            time.sleep(2)

@bot.message_handler(content_types=["text"])
def handle_message(message):
    leonardo = LeonardoAPI(LEONARDO_API_KEY)
    image_url = leonardo.generate_image(message.text)

    if image_url:
        bot.send_photo(message.chat.id, image_url)
    else:
        bot.send_message(message.chat.id, "Error generating image")

if __name__ == "__main__":
    bot.polling(none_stop=True)
