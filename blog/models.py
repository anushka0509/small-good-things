import math
import uuid

from django.db import models
from django.urls import reverse
from django.utils import timezone


class PostQuerySet(models.QuerySet):
    def published(self):
        return self.filter(status=Post.Status.PUBLISHED, published_at__lte=timezone.now())


class Post(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"

    title = models.CharField(max_length=200)
    slug = models.SlugField(
        "web address", max_length=200, unique=True,
        help_text="Filled in from the title. Avoid changing it after publishing: old links would break.",
    )
    blurb = models.CharField(
        max_length=300, blank=True, help_text="One sentence shown on the home page."
    )
    body = models.TextField(help_text="Leave a blank line between paragraphs.")
    status = models.CharField(max_length=10, choices=Status, default=Status.DRAFT)
    published_at = models.DateTimeField(
        "publish date", default=timezone.now,
        help_text="A published post with a future date stays hidden until then.",
    )
    updated_at = models.DateTimeField(auto_now=True)

    objects = PostQuerySet.as_manager()

    class Meta:
        ordering = ["-published_at"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("post", args=[self.slug])

    @property
    def minutes(self):
        return max(1, math.ceil(len(self.body.split()) / 200))


class Page(models.Model):
    """The fixed About and Contact pages."""

    slug = models.SlugField(unique=True, editable=False)
    title = models.CharField(max_length=200)
    body = models.TextField(help_text="Leave a blank line between paragraphs.")

    class Meta:
        ordering = ["slug"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse(self.slug)


class Viewer(models.Model):
    """An anonymous browser, known only by the random ID in its cookie."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    first_seen = models.DateTimeField(auto_now_add=True)
    posts = models.ManyToManyField(Post, through="PostView", related_name="viewers")

    class Meta:
        ordering = ["-first_seen"]

    def __str__(self):
        return f"Visitor {str(self.id)[:8]}"


class PostView(models.Model):
    """One viewer having read one post. Rereads are not counted again."""

    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    viewer = models.ForeignKey(Viewer, on_delete=models.CASCADE)
    viewed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-viewed_at"]
        constraints = [
            models.UniqueConstraint(fields=["post", "viewer"], name="one_view_per_viewer"),
        ]

    def __str__(self):
        return f"{self.viewer} read {self.post}"
