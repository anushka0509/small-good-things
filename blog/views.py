import re
import uuid

from django.conf import settings
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_safe

from .models import Page, Post, PostView, Viewer

VIEWER_COOKIE = "viewer_id"
BOTS = re.compile(r"bot|crawl|spider|slurp|preview|facebookexternalhit|whatsapp|curl|python", re.I)


@require_safe
def home(request):
    return render(request, "blog/home.html", {"posts": Post.objects.published()})


@require_safe
def post_detail(request, slug):
    # Admins can open drafts to preview them; everyone else gets a 404.
    is_admin = request.user.is_staff
    posts = Post.objects.all() if is_admin else Post.objects.published()
    post = get_object_or_404(posts, slug=slug)
    response = render(request, "blog/post.html", {"post": post})
    agent = request.headers.get("User-Agent", "")
    if request.method == "GET" and not is_admin and agent and not BOTS.search(agent):
        record_view(request, response, post)
    return response


def record_view(request, response, post):
    viewer = None
    try:
        viewer_id = uuid.UUID(request.COOKIES.get(VIEWER_COOKIE, ""))
    except ValueError:
        pass
    else:
        viewer = Viewer.objects.filter(id=viewer_id).first()
    if viewer is None:
        viewer = Viewer.objects.create()
        response.set_cookie(
            VIEWER_COOKIE, str(viewer.id), max_age=60 * 60 * 24 * 365,
            httponly=True, samesite="Lax", secure=not settings.DEBUG,
        )
    PostView.objects.get_or_create(post=post, viewer=viewer)


@require_safe
def page(request, slug):
    return render(request, "blog/page.html", {"page": get_object_or_404(Page, slug=slug)})
