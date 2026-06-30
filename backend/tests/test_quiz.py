# Backend Unit Tests for Online Quiz System with Negative Marking
import unittest
from unittest.mock import patch, MagicMock
import sys
import os

# Adjust import path to include backend directory
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import db_helper

class TestQuizSystem(unittest.TestCase):

    def test_hash_password(self):
        """Test password hashing logic for security consistency"""
        pass1 = "testpassword123"
        pass2 = "anotherpassword"
        
        hash1 = db_helper.hash_password(pass1)
        hash1_again = db_helper.hash_password(pass1)
        hash2 = db_helper.hash_password(pass2)
        
        # Verify hashes are consistent
        self.assertEqual(hash1, hash1_again)
        # Verify hashes are different for different inputs
        self.assertNotEqual(hash1, hash2)
        # Verify hash is not plain text
        self.assertNotEqual(pass1, hash1)
        self.assertEqual(len(hash1), 64)

    @patch('db_helper.get_db_connection')
    def test_calculate_score_all_correct(self, mock_get_conn):
        """Test score calculation when all answers are correct"""
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_get_conn.return_value = mock_conn
        mock_conn.cursor.return_value = mock_cursor
        
        # Simulated database questions (decimal types are cast/returned as float in helper)
        mock_questions = [
            {
                "id": 1, "question_text": "Q1", "marks": 1, "correct_option": "A", "negative_marks": 0.25, "explanation": "E1",
                "option_a": "A", "option_b": "B", "option_c": "C", "option_d": "D"
            },
            {
                "id": 2, "question_text": "Q2", "marks": 2, "correct_option": "C", "negative_marks": 0.50, "explanation": "E2",
                "option_a": "A", "option_b": "B", "option_c": "C", "option_d": "D"
            }
        ]
        mock_cursor.fetchall.return_value = mock_questions
        
        user_answers = {"1": "A", "2": "C"}
        
        res = db_helper.calculate_score_and_save(user_id=1, category_id=1, user_answers=user_answers)
        
        self.assertTrue(res['success'])
        self.assertEqual(res['score'], 3.0)  # 1 + 2 = 3.0 marks
        self.assertEqual(res['total_marks'], 3)
        self.assertEqual(res['percentage'], 100.0)
        self.assertFalse(res['plagiarism_detected'])
        
        self.assertTrue(res['details'][0]['is_correct'])
        self.assertTrue(res['details'][1]['is_correct'])

    @patch('db_helper.get_db_connection')
    def test_calculate_score_negative_marking_applied(self, mock_get_conn):
        """Test score calculation with negative marking applied for wrong answers"""
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_get_conn.return_value = mock_conn
        mock_conn.cursor.return_value = mock_cursor
        
        mock_questions = [
            {
                "id": 10, "question_text": "Q1", "marks": 1, "correct_option": "A", "negative_marks": 0.25, "explanation": "E1",
                "option_a": "A", "option_b": "B", "option_c": "C", "option_d": "D"
            },
            {
                "id": 11, "question_text": "Q2", "marks": 2, "correct_option": "C", "negative_marks": 0.50, "explanation": "E2",
                "option_a": "A", "option_b": "B", "option_c": "C", "option_d": "D"
            },
            {
                "id": 12, "question_text": "Q3", "marks": 1, "correct_option": "D", "negative_marks": 0.25, "explanation": "E3",
                "option_a": "A", "option_b": "B", "option_c": "C", "option_d": "D"
            }
        ]
        mock_cursor.fetchall.return_value = mock_questions
        
        user_answers = {
            "10": "A",        # Correct: +1.0 mark
            "11": "",         # Unanswered/Blank: 0.0 penalty
            "12": "B"         # Incorrect: -0.25 penalty
        }
        
        res = db_helper.calculate_score_and_save(user_id=1, category_id=1, user_answers=user_answers)
        
        self.assertTrue(res['success'])
        self.assertEqual(res['score'], 0.75)  # 1.0 - 0.25 = 0.75
        self.assertEqual(res['total_marks'], 4)
        self.assertEqual(res['percentage'], 18.75)  # (0.75/4)*100 = 18.75%
        
        self.assertTrue(res['details'][0]['is_correct'])
        self.assertFalse(res['details'][1]['is_correct'])
        self.assertFalse(res['details'][2]['is_correct'])
        
        self.assertIsNone(res['details'][1]['selected_option'])
        self.assertEqual(res['details'][2]['selected_option'], "B")

    @patch('db_helper.get_db_connection')
    def test_calculate_score_bounded_at_zero(self, mock_get_conn):
        """Test score calculation ensuring score is not negative"""
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_get_conn.return_value = mock_conn
        mock_conn.cursor.return_value = mock_cursor
        
        mock_questions = [
            {
                "id": 1, "question_text": "Q1", "marks": 1, "correct_option": "A", "negative_marks": 0.50, "explanation": "E1",
                "option_a": "A", "option_b": "B", "option_c": "C", "option_d": "D"
            }
        ]
        mock_cursor.fetchall.return_value = mock_questions
        
        user_answers = {"1": "B"}  # Wrong answer: -0.50 marks
        
        res = db_helper.calculate_score_and_save(user_id=1, category_id=1, user_answers=user_answers)
        
        self.assertTrue(res['success'])
        self.assertEqual(res['score'], 0.0)  # Bounded at 0.0, cannot be -0.50
        self.assertEqual(res['percentage'], 0.0)

    @patch('db_helper.get_db_connection')
    def test_calculate_score_no_questions(self, mock_get_conn):
        """Test score calculation handling gracefully when category is empty"""
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_get_conn.return_value = mock_conn
        mock_conn.cursor.return_value = mock_cursor
        
        mock_cursor.fetchall.return_value = []
        
        res = db_helper.calculate_score_and_save(user_id=1, category_id=1, user_answers={})
        
        self.assertFalse(res['success'])
        self.assertIn("No questions found", res['message'])

if __name__ == '__main__':
    unittest.main()
