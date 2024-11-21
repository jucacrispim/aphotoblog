# -*- coding: utf-8 -*-

from ablog.blog import Blog, Collection
from ablog.post import _


class PaginatedCatalog:

    def __init__(self, title, header, catalog):
        self.title = title
        self.header = header
        self.catalog = catalog
        self.docname = self.catalog.docname
        pages = []

        for collection in self.catalog:
            pages += _get_pages(
                self.catalog.blog.blog,
                self.catalog.blog.app.config,
                collection)

        self.pages = pages


class PaginatedCollection(Collection):

    docname = ''
    next_page = None
    previous_page = None


class PaginatedBlog(Blog):
    """A blog with paginated post list."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.paginated_catalogs = [
            PaginatedCatalog(_("Authors"), _("Posts by"), self.author),
            PaginatedCatalog(_("Locations"), _("Posts in"), self.location),
            PaginatedCatalog(_("Languages"), _("Posts in"), self.language),
            PaginatedCatalog(_("Categories"), _("Posts in"), self.category),
            PaginatedCatalog(_("All posts"), _("Posted in"), self.archive),
            PaginatedCatalog(_("Tags"), _("Posts tagged"), self.tags),
        ]
        self.pages = _get_pages(self.blog, self.app.config, self.posts)


def _get_pages(blog, config, collection):
    page_size = getattr(config, 'aphotoblog_page_size', None)
    if page_size is None:
        return [collection]

    pages = []
    i = 0
    allposts = list(collection)
    for j in range(0, len(collection), page_size):
        if j == 0:
            continue

        posts = allposts[i:j]
        page = PaginatedCollection(blog, collection.label, collection.name)
        for post in posts:
            page.add(post)

        if pages:
            page.docname = f'{collection.docname}/page' + str(
                len(pages) + 1)
            pages[-1].next_page = page
            page.previous_page = pages[-1]
        else:
            page.docname = collection.docname

        pages.append(page)
        i = j

    if j < len(allposts):  # pragma no branch
        page = PaginatedCollection(blog, "posts-page", "Posts")
        for post in allposts[j:]:
            page.add(post)
            if pages:
                page.docname = f'{collection.docname}/page' + str(
                    len(pages) + 1)
                page.previous_page = pages[-1]
                pages[-1].next_page = page
            else:
                page.docname = collection.docname

        pages.append(page)

    return pages
