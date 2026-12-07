import unittest

from fastapi.testclient import TestClient

from app.core.generator import _count
from app.main import app
from test_sudoku import PUZZLE, SOLUTION


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_home_and_static_assets(self):
        self.assertEqual(self.client.get('/').status_code, 200)
        self.assertEqual(self.client.get('/static/app.js').status_code, 200)

    def test_solve_and_verify(self):
        response = self.client.post('/api/solve', json={'puzzle': PUZZLE})
        self.assertEqual(response.status_code, 200)
        result = response.json()
        self.assertTrue(result['solved'])
        self.assertTrue(result['steps'])
        verification = self.client.post('/api/verify', json={'puzzle': PUZZLE, 'solution': result['board']})
        self.assertTrue(verification.json()['valid'])
        invalid = [row[:] for row in SOLUTION]
        invalid[0][2] = 0
        self.assertFalse(self.client.post('/api/verify', json={'puzzle': PUZZLE, 'solution': invalid}).json()['valid'])

    def test_invalid_input(self):
        self.assertEqual(self.client.post('/api/solve', json={'puzzle': [[0]]}).status_code, 422)
        board = [row[:] for row in PUZZLE]
        board[0][2] = 5
        self.assertEqual(self.client.post('/api/solve', json={'puzzle': board}).status_code, 400)

    def test_generate_has_unique_solution(self):
        response = self.client.post('/api/generate')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        puzzle = data['puzzle']
        self.assertEqual(data['clues'], sum(v != 0 for row in puzzle for v in row))
        self.assertEqual(_count([row[:] for row in puzzle]), 1)


if __name__ == '__main__':
    unittest.main()
