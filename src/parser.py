import requests
from bs4 import BeautifulSoup
from src.database import DatabaseRepository

class ForumParser:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36'
        }

    def parse_page(self, url: str) -> list:
        """
        Скачивает страницу и извлекает данные.
        Возвращает список словарей с данными.
        """
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            return self._extract_data(soup)
            
        except requests.RequestException as e:
            print(f"Ошибка при загрузке страницы: {e}")
            return []

    def _extract_data(self, soup: BeautifulSoup) -> list:
        """
        Вспомогательный метод для извлечения данных из BeautifulSoup объекта.
        Вынесен отдельно, чтобы удобно тестировать без реальных запросов.
        """
        parsed_comments = []
        posts = soup.find_all('div', class_='comment-block')

        for post in posts:
            try:
                comment_id = int(post.get('data-id'))

                author_tag = post.find('span', class_='author-name')
                author = author_tag.text.strip() if author_tag else "Unknown"
                
                message_tag = post.find('div', class_='message-text')
                message = str(message_tag.decode_contents()).strip() if message_tag else ""
                
                parsed_comments.append({
                    'id': comment_id,
                    'name': author,
                    'message': message
                })
            except (ValueError, AttributeError, TypeError) as e:
                continue
                
        return parsed_comments

    def save_to_db(self, parsed_data: list, repository: DatabaseRepository):
        """
        Сохраняет спарсенные данные в БД через переданный репозиторий.
        """
        for comment in parsed_data:
            repository.add(
                comment_id=comment['id'],
                username=comment['name'],
                message=comment['message']
            )