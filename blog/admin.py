from django.contrib import admin
from django.db.models import Count

from .models import Page, Post, PostView, Viewer

admin.site.site_header = admin.site.site_title = "Small Good Things"
admin.site.index_title = "Manage the blog"


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ["title", "status", "published_at", "readers"]
    list_filter = ["status"]
    search_fields = ["title", "body"]
    prepopulated_fields = {"slug": ["title"]}
    fields = ["title", "slug", "blurb", "body", "status", "published_at"]

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(reader_count=Count("postview"))

    @admin.display(ordering="reader_count")
    def readers(self, post):
        return post.reader_count


@admin.register(Page)
class PageAdmin(admin.ModelAdmin):
    fields = ["title", "body"]

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


class PostViewInline(admin.TabularInline):
    model = PostView
    fields = readonly_fields = ["post", "viewed_at"]
    extra = 0
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Viewer)
class ViewerAdmin(admin.ModelAdmin):
    list_display = ["__str__", "first_seen", "posts_read"]
    readonly_fields = ["id", "first_seen"]
    inlines = [PostViewInline]

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(read_count=Count("postview"))

    @admin.display(ordering="read_count")
    def posts_read(self, viewer):
        return viewer.read_count

    def has_add_permission(self, request):
        return False
