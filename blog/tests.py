from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.utils import timezone

from .models import Page, Post, PostView, Viewer

BROWSER = {"User-Agent": "Mozilla/5.0"}


class BlogTests(TestCase):
    def setUp(self):
        self.client = Client(headers=BROWSER)
        self.post = Post.objects.get(slug="one-pot-sunday")
        self.url = self.post.get_absolute_url()

    def login(self, **flags):
        user = get_user_model().objects.create_user("someone", password="pw", **flags)
        self.client.force_login(user)

    def test_original_content_is_served(self):
        home = self.client.get("/")
        for post in Post.objects.all():
            self.assertContains(home, post.title)
            self.assertContains(self.client.get(post.get_absolute_url()), post.title)
        self.assertEqual(Post.objects.count(), 3)
        for page in Page.objects.all():
            self.assertContains(self.client.get(page.get_absolute_url()), page.title)

    def test_drafts_and_future_posts_are_hidden(self):
        tomorrow = timezone.now() + timedelta(days=1)
        for changes in ({"status": "draft"}, {"status": "published", "published_at": tomorrow}):
            Post.objects.filter(pk=self.post.pk).update(**changes)
            self.assertNotContains(self.client.get("/"), self.post.title)
            self.assertEqual(self.client.get(self.url).status_code, 404)

    def test_post_text_cannot_inject_html(self):
        Post.objects.filter(pk=self.post.pk).update(body="<script>alert(1)</script>")
        self.assertNotContains(self.client.get(self.url), "<script>")

    def test_only_admins_can_add_posts(self):
        add = "/admin/blog/post/add/"
        self.assertEqual(self.client.get(add).status_code, 302)
        self.login()
        self.assertEqual(self.client.get(add).status_code, 302)
        self.assertEqual(self.client.post(add, {"title": "x"}).status_code, 302)
        self.assertEqual(Post.objects.count(), 3)

    def test_admin_can_publish_and_open_every_admin_page(self):
        self.client.get(self.url)
        self.login(is_staff=True, is_superuser=True)
        self.client.post("/admin/blog/post/add/", {
            "title": "New", "slug": "new", "blurb": "", "body": "Hello", "status": "published",
            "published_at_0": "2026-01-01", "published_at_1": "09:00:00",
        })
        self.assertContains(self.client.get("/posts/new/"), "Hello")
        for model in (Post, Page, Viewer):
            base = f"/admin/blog/{model._meta.model_name}/"
            self.assertEqual(self.client.get(base).status_code, 200)
            change = self.client.get(f"{base}{model.objects.first().pk}/change/")
            self.assertEqual(change.status_code, 200)

    def test_viewer_is_counted_once_per_post(self):
        self.client.get(self.url)
        self.client.get(self.url)
        self.client.get("/posts/a-shelf-of-nothing/")
        self.assertEqual(Viewer.objects.count(), 1)
        self.assertEqual(PostView.objects.count(), 2)
        Client(headers=BROWSER).get(self.url)
        self.assertEqual(self.post.viewers.count(), 2)

    def test_bad_cookie_gets_a_new_viewer(self):
        self.client.cookies["viewer_id"] = "nonsense"
        self.assertEqual(self.client.get(self.url).status_code, 200)
        self.assertEqual(Viewer.objects.count(), 1)

    def test_bots_and_admins_are_not_counted(self):
        Client(headers={"User-Agent": "Googlebot/2.1"}).get(self.url)
        self.login(is_staff=True)
        self.client.get(self.url)
        self.assertEqual(Viewer.objects.count(), 0)
