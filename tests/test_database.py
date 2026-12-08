import unittest
from src.database import DatabaseRepository

class TestDatabaseRepository(unittest.TestCase):
    
    def setUp(self):
        self.repo = DatabaseRepository(':memory:')

    def tearDown(self):
        self.repo.close()

    def test_add_success(self):
        result = self.repo.add(1, "TestUser", "Hello")
        self.assertTrue(result)
        self.assertIsNotNone(self.repo.get_by_id(1))

    def test_add_duplicate_id(self):
        self.repo.add(1, "TestUser", "Hello")
        result = self.repo.add(1, "AnotherUser", "World")
        self.assertFalse(result)

    def test_get_by_id_success(self):
        self.repo.add(1, "TestUser", "Hello")
        comment = self.repo.get_by_id(1)
        self.assertEqual(comment['name'], "TestUser")
        self.assertEqual(comment['message'], "Hello")

    def test_get_by_id_not_found(self):
        comment = self.repo.get_by_id(999)
        self.assertIsNone(comment)

    def test_get_by_name_success(self):
        self.repo.add(1, "Alice", "Msg1")
        self.repo.add(2, "Alice", "Msg2")
        self.repo.add(3, "Bob", "Msg3")
        
        comments = self.repo.get_by_name("Alice")
        self.assertEqual(len(comments), 2)

    def test_get_by_name_empty(self):
        comments = self.repo.get_by_name("NonExistent")
        self.assertEqual(len(comments), 0)

    def test_update_success(self):
        self.repo.add(1, "User", "Old Message")
        result = self.repo.update(1, "New Message")
        self.assertTrue(result)
        self.assertEqual(self.repo.get_by_id(1)['message'], "New Message")

    def test_update_non_existent(self):
        result = self.repo.update(999, "New Message")
        self.assertFalse(result)

    def test_delete_success(self):
        self.repo.add(1, "User", "Message")
        result = self.repo.delete(1)
        self.assertTrue(result)
        self.assertIsNone(self.repo.get_by_id(1))

    def test_delete_non_existent(self):
        result = self.repo.delete(999)
        self.assertFalse(result)

if __name__ == '__main__':
    unittest.main()