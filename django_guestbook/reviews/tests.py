from django.test import TestCase, Client

class ReviewApiTests(TestCase):
    def setUp(self):
        self.client = Client()

    def test_get_empty(self):
        resp = self.client.get('/reviews')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json(), [])

    def test_post_and_list(self):
        resp = self.client.post('/reviews', data={'author': '', 'text': ''}, content_type='application/json')
        # invalid json or missing fields may produce 400 depending on body; send valid JSON
        import json
        resp = self.client.post('/reviews', data=json.dumps({'author': 'Alice', 'text': 'Hello'}), content_type='application/json')
        self.assertEqual(resp.status_code, 201)
        data = resp.json()
        self.assertIn('id', data)
        resp2 = self.client.get('/reviews')
        self.assertEqual(resp2.status_code, 200)
        self.assertEqual(len(resp2.json()), 1)
