# -*- coding: utf-8 -*-

import os

from feedgen.feed import FeedGenerator, FeedEntry

from .blog import PhotoBlog, Photo, _


PHOTO_ATOM_CONTENT_TEMPLATE = """
<div>
<h2>{title}</h2>
<img src="{img_url}"/>
</div>
"""


def generate_photos_atom_feed(app):
    blog = PhotoBlog(app)
    feed_length = blog.blog_feed_length
    photos = list(blog.photos)[:feed_length]
    builder = app.builder
    base_url = blog.blog_baseurl
    aphotoblog_photo_path = app.config.aphotoblog_photo_path
    feed = FeedGenerator()
    feed.language(app.config.language)
    feed.id(base_url + str(aphotoblog_photo_path))
    feed.title(str(_(f'Photos from {app.config.project}')))
    for photo in photos:
        photo_page_url = os.path.join(
            base_url,
            builder.get_target_uri(photo.docname))
        img_url = base_url + '/' + str(builder.photodir) + '/' + photo.fname
        entry = get_photo_atom_item(photo_page_url, img_url, photo)
        feed.add_entry(entry, order="append")

    feed_path = builder.outdir / aphotoblog_photo_path / 'atom.xml'
    _write2file(feed_path, feed.atom_str(pretty=True).decode())
    if None:
        # silly stuff just to make it a generator to work with sphinx
        yield


def generate_all_atom_feed(app):
    blog = PhotoBlog(app)
    feed_length = blog.blog_feed_length
    builder = app.builder
    base_url = blog.blog_baseurl
    feed_fulltext = blog.blog_feed_fulltext

    photos = list(blog.photos)[:feed_length]
    posts = sorted(
        blog.posts, key=lambda p: p.date, reverse=True)[:feed_length]
    items = photos + posts
    items = sorted(items, key=lambda i: i.date, reverse=True)[:feed_length]

    feed = FeedGenerator()
    feed.language(app.config.language)
    feed.id(base_url)
    feed.title(str(app.config.project))

    for item in items:
        if isinstance(item, Photo):
            photo_page_url = os.path.join(
                base_url,
                builder.get_target_uri(item.docname))
            img_url = base_url + '/' + \
                str(builder.photodir) + '/' + item.fname

            entry = get_photo_atom_item(photo_page_url, img_url, item)
        else:
            post_url = base_url + '/' + builder.get_target_uri(item.docname)
            entry = get_post_atom_item(post_url, feed_fulltext, item)

        feed.add_entry(entry, order='append')

    feed_path = builder.outdir / 'atom.xml'
    _write2file(feed_path, feed.atom_str(pretty=True).decode())

    if None:
        yield


def get_photo_atom_item(photo_page_url, img_url, photo):
    entry = FeedEntry()
    entry.id(photo_page_url)
    entry.link(href=photo_page_url)
    entry.pubDate(photo.date.astimezone())
    entry.updated(photo.date.astimezone())
    entry.title(photo.title)
    content = PHOTO_ATOM_CONTENT_TEMPLATE.format(**{'title': entry.title(),
                                                    'img_url': img_url})
    entry.content(content=content, type="html")
    return entry


def get_post_atom_item(post_url, full, post):
    entry = FeedEntry()
    entry.id(post_url)
    entry.link(href=post_url)
    entry.author({"name": author.name for author in post.author})
    entry.pubDate(post.date.astimezone())
    entry.updated(post.update.astimezone())
    for tag in sorted(post.tags):
        entry.category(
            dict(
                term=tag.name.strip().replace(" ", ""),
                label=tag.label,
            )
        )
    # Entry values that support templates
    title = post.title
    summary = "".join(paragraph.astext() for paragraph in post.excerpt)
    entry.title(title)
    entry.summary(summary)
    content = post.to_html(post.docname, fulltext=full, img_url=True)
    entry.content(content=content, type="html")
    return entry


def _write2file(fname, string):  # pragma no cover
    with open(fname, 'w') as fd:
        fd.write(string)
