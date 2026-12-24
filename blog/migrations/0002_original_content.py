"""Load the posts and pages from the original one-page site (original.html)."""

from datetime import datetime
from zoneinfo import ZoneInfo

from django.db import migrations

POSTS = [{'slug': 'the-ten-minute-morning',
  'title': 'The ten-minute morning',
  'blurb': 'I stopped trying to overhaul my routine and kept only the part that worked.',
  'date': '2026-12-07',
  'body': 'For years I collected morning routines the way other people collect mugs. Cold plunges, '
          'journaling prompts, a 5 a.m. alarm that lasted nine days.\n'
          '\n'
          'What finally stuck was smaller: ten minutes, no phone. I open the window, fill a glass '
          'of water and make coffee without hurrying it.\n'
          '\n'
          'Nothing about it is impressive. That’s the point. A routine you can do on your worst '
          'day is worth more than a perfect one you do twice.\n'
          '\n'
          'If you want to try it, pick one thing you already do and give it ten quiet minutes. '
          'Notice what changes.'},
 {'slug': 'one-pot-sunday',
  'title': 'One-pot Sunday',
  'blurb': 'A big pot of something warm on Sunday makes the whole week easier.',
  'date': '2026-11-23',
  'body': 'Every Sunday I make one large pot of soup, beans or stew. It’s rarely fancy: onions, '
          'garlic, whatever vegetables are tired, a good amount of salt.\n'
          '\n'
          'By Wednesday I’m grateful to past me. Lunch is already sorted, and the kitchen stays '
          'quiet on busy nights.\n'
          '\n'
          'The trick is to season it again when you reheat it. A squeeze of lemon or a spoon of '
          'yogurt makes a leftover taste new.'},
 {'slug': 'a-shelf-of-nothing',
  'title': 'A shelf of nothing',
  'blurb': 'Leaving one shelf empty changed how I think about stuff.',
  'date': '2026-11-09',
  'body': 'There’s a shelf by my front door that holds nothing. No candle, no plant, no tray of '
          'keys.\n'
          '\n'
          'It started as an accident, then became a rule. Empty space gives your eyes somewhere to '
          'rest, and it reminds me I don’t have to fill every gap.\n'
          '\n'
          'Try it for a month. If you miss what used to be there, put it back. Most people don’t.'}]

PAGES = [{'slug': 'about',
  'title': 'About the author',
  'body': 'Hi, I’m Panda. I write about the small habits that make days feel calmer: slow '
          'mornings, simple food and a tidy corner to think in.\n'
          '\n'
          'I started this blog after burning out on big life overhauls. Now I try one small change '
          'at a time and write down what actually sticks.\n'
          '\n'
          'When I’m not writing, you’ll find me cooking a big pot of something, reading on the '
          'sofa or walking with no destination.'},
 {'slug': 'contact',
  'title': 'Contact',
  'body': 'I read every message. Send a note about a post, a topic you’d like me to cover, or just '
          'to say hello.\n'
          '\n'
          'Email: hello@example.com (replace with your real address)'}]


def load(apps, schema_editor):
    Post = apps.get_model("blog", "Post")
    Page = apps.get_model("blog", "Page")
    for data in POSTS:
        fields = {k: v for k, v in data.items() if k not in ("slug", "date")}
        day = datetime.fromisoformat(data["date"]).replace(hour=9, tzinfo=ZoneInfo("Asia/Kolkata"))
        Post.objects.get_or_create(
            slug=data["slug"], defaults={**fields, "status": "published", "published_at": day}
        )
    for data in PAGES:
        Page.objects.get_or_create(
            slug=data["slug"], defaults={"title": data["title"], "body": data["body"]}
        )


class Migration(migrations.Migration):
    dependencies = [("blog", "0001_initial")]
    operations = [migrations.RunPython(load, migrations.RunPython.noop)]
