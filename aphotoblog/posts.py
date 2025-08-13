# -*- coding: utf-8 -*-

from ablog.post import _

from .blog import PhotoBlog


REDIRECT_TEMPLATE = "ablog/redirect.html"
CATALOG_TEMPLATE = "ablog/catalog.html"
COLLECTION_TEMPLATE = 'aphotoblog/collection.html'


def generate_archive_pages(app):
    """
    Generate archive pages for all posts, categories, tags, authors, and
    drafts.
    """
    blog = PhotoBlog(app)

    for post in blog.posts:
        for redirect in post.redirect:
            yield (redirect, {"redirect": post.docname, "post": post},
                   REDIRECT_TEMPLATE)

    atom_feed = bool(blog.blog_baseurl)
    feed_archives = blog.blog_feed_archives
    blog_path = blog.blog_path
    summary = getattr(app.config, 'aphotoblog_post_summary', True)
    parlante_url = getattr(app.config, 'parlante_url')
    parlante_client_id = getattr(app.config, "parlante_client_id")

    for catalog in blog.paginated_catalogs:

        context = {"parents": [], "title": catalog.title,
                   "header": catalog.header,
                   "catalog": catalog.catalog, "summary": summary}

        yield (catalog.docname, context, CATALOG_TEMPLATE)

        for collection in catalog.pages:
            context = {
                "parents": [],
                "title": f"{catalog.header} {collection}",
                "header": catalog.header,
                "collection": collection,
                "summary": summary,
                "feed_path": collection.path if feed_archives else blog_path,
                "archive_feed": atom_feed and feed_archives,
                "parlante_url": parlante_url,
                "parlante_client_id": parlante_client_id,
                "base_url": blog.blog_baseurl,
            }
            context["feed_title"] = context["title"]

            yield (collection.docname, context, COLLECTION_TEMPLATE)

    context = {
        "parents": [],
        "title": _("All Posts"),
        "header": _("All"),
        "summary": summary,
        "atom_feed": atom_feed,
        "feed_path": blog.blog_path,
        "parlante_url": parlante_url,
        "parlante_client_id": parlante_client_id,
        "base_url": blog.blog_baseurl,
    }

    for i, page in enumerate(blog.pages):
        context['collection'] = page

        yield (page.docname, context, COLLECTION_TEMPLATE)

    context = {"parents": [], "title": _("Drafts"),
               "collection": blog.drafts, "summary": summary}
    yield (blog.drafts.docname, context, COLLECTION_TEMPLATE)
