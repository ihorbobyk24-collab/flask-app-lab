import unittest
from datetime import datetime

from app import create_app, db
from app.posts.models import Post


class PostTestCase(unittest.TestCase):

    def setUp(self):
        self.app = create_app('testing')
        self.client = self.app.test_client()

        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()
            db.engine.dispose()

    def test_create_post(self):
        response = self.client.post(
            '/post/create',
            data={
                'title': 'Test post',
                'content': 'Test content',
                'enabled': 'y',
                'publish_date': '2026-12-13T12:00',
                'category': 'tech'
            },
            follow_redirects=True
        )

        self.assertEqual(response.status_code, 200)

        with self.app.app_context():
            stmt = db.select(Post).where(
                Post.title == 'Test post'
            )
            post = db.session.scalar(stmt)

            self.assertIsNotNone(post)
            self.assertEqual(post.content, 'Test content')

    def test_post_list(self):
        with self.app.app_context():
            db.session.add_all([
                Post(
                    title='Old post',
                    content='Old content',
                    posted=datetime(2026, 12, 12),
                    is_active=True
                ),
                Post(
                    title='New post',
                    content='New content',
                    posted=datetime(2026, 12, 13),
                    is_active=True
                ),
                Post(
                    title='Hidden post',
                    content='Hidden content',
                    is_active=False
                )
            ])
            db.session.commit()

        response = self.client.get('/post')
        self.assertEqual(response.status_code, 200)

        html = response.get_data(as_text=True)

        self.assertIn('Old post', html)
        self.assertIn('New post', html)
        self.assertNotIn('Hidden post', html)

        self.assertLess(
            html.index('New post'),
            html.index('Old post')
        )

    def test_post_detail(self):
        with self.app.app_context():
            post = Post(
                title='Detail post',
                content='Full post content',
                category='tech',
                author='Test author'
            )

            db.session.add(post)
            db.session.commit()
            post_id = post.id

        response = self.client.get(f'/post/{post_id}')

        self.assertEqual(response.status_code, 200)

        html = response.get_data(as_text=True)

        self.assertIn('Detail post', html)
        self.assertIn('Full post content', html)
        self.assertIn('Test author', html)

    def test_post_not_found(self):
        response = self.client.get('/post/9999')
        self.assertEqual(response.status_code, 404)

    def test_update_post(self):
        with self.app.app_context():
            post = Post(
                title='Original title',
                content='Original content',
                category='news',
                author='Test author',
                posted=datetime(2026, 12, 12, 10, 0)
            )

            db.session.add(post)
            db.session.commit()
            post_id = post.id

        response = self.client.get(
            f'/post/{post_id}/update'
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            'Original title',
            response.get_data(as_text=True)
        )

        response = self.client.post(
            f'/post/{post_id}/update',
            data={
                'title': 'Updated title',
                'content': 'Updated content',
                'enabled': 'y',
                'publish_date': '2026-12-13T15:00',
                'category': 'tech'
            },
            follow_redirects=True
        )

        self.assertEqual(response.status_code, 200)

        with self.app.app_context():
            post = db.session.get(Post, post_id)

            self.assertEqual(post.title, 'Updated title')
            self.assertEqual(post.content, 'Updated content')
            self.assertEqual(post.category, 'tech')
            self.assertEqual(post.author, 'Test author')
            self.assertTrue(post.is_active)
            self.assertEqual(
                post.posted,
                datetime(2026, 12, 13, 15, 0)
            )

    def test_delete_post(self):
        with self.app.app_context():
            post = Post(
                title='Post to delete',
                content='Delete this content'
            )

            db.session.add(post)
            db.session.commit()
            post_id = post.id

        response = self.client.get(
            f'/post/{post_id}/delete'
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            'Post to delete',
            response.get_data(as_text=True)
        )

        with self.app.app_context():
            self.assertIsNotNone(
                db.session.get(Post, post_id)
            )

        response = self.client.post(
            f'/post/{post_id}/delete',
            follow_redirects=True
        )

        self.assertEqual(response.status_code, 200)

        with self.app.app_context():
            self.assertIsNone(
                db.session.get(Post, post_id)
            )

        response = self.client.get(f'/post/{post_id}')
        self.assertEqual(response.status_code, 404)


if __name__ == '__main__':
    unittest.main()