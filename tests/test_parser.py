import unittest
from bs4 import BeautifulSoup
from src.parser import ForumParser
from src.database import DatabaseRepository

class TestForumParser(unittest.TestCase):

    def setUp(self):
        self.parser = ForumParser()
        with open('tests/fixture.html', 'r', encoding='utf-8') as f:
            self.html_content = f.read()

    def test_extract_data_from_html(self):
        soup = BeautifulSoup(self.html_content, 'html.parser')
        parsed_data = self.parser._extract_data(soup)
        
        self.assertEqual(len(parsed_data), 2)
        
        self.assertEqual(parsed_data[0]['id'], 101)
        self.assertEqual(parsed_data[0]['name'], "User123")
        self.assertIn("<b>Привет!</b>", parsed_data[0]['message'])

        self.assertEqual(parsed_data[1]['id'], 102)

    def test_save_to_db(self):
        soup = BeautifulSoup(self.html_content, 'html.parser')
        parsed_data = self.parser._extract_data(soup)
        
        repo = DatabaseRepository(':memory:')
        self.parser.save_to_db(parsed_data, repo)
        
        self.assertEqual(repo.get_by_id(101)['name'], "User123")
        self.assertEqual(repo.get_by_id(102)['name'], "Admin")
        self.assertEqual(len(repo.get_by_name("User123")), 1)
        
        repo.close()

if __name__ == '__main__':
    unittest.main()