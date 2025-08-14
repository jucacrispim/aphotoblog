# -*- coding: utf-8 -*-

from ablog.blog import Blog, Collection
from ablog.post import _


class PhotoBlog(Blog):
    """A blog with paginated post and photo list list."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not hasattr(self, 'photos'):
            self._aphotoblog_init()

        self.paginated_catalogs = [
            PaginatedCatalog(_("Authors"), _("Posts by"), self.author),
            PaginatedCatalog(_("Locations"), _("Posts in"), self.location),
            PaginatedCatalog(_("Languages"), _("Posts in"), self.language),
            PaginatedCatalog(_("Categories"), _("Posts in"), self.category),
            PaginatedCatalog(_("All posts"), _("Posted in"), self.archive),
            PaginatedCatalog(_("Tags"), _("Posts tagged"), self.tags),
        ]
        page_size = getattr(self.app.config, 'aphotoblog_page_size', None)
        self.pages = _get_pages(self.blog, self.posts,
                                PaginatedCollection, page_size)
        photo_page_size = getattr(
            self.app.config, 'aphotoblog_photo_page_size', None)
        self.photo_pages = _get_pages(self.blog, self.photos,
                                      PhotoCollection, photo_page_size)

    def register_photo(self, docname, info):
        photo = Photo(self, docname, info)
        self.photos.add(photo)
        link_photos(self.photos)

    def _aphotoblog_init(self):
        self.photos = self.blog['photos'] = PhotoCollection(
            self.blog, 'photos', path=self.app.config.aphotoblog_photo_path)
        self.photos.docname = self.app.config.aphotoblog_photo_path


class Photo:

    def __init__(self, blog, docname, info):
        self.blog = blog
        self.docname = docname
        self.info = info
        self.title = info['title']
        self.date = info['date']
        self.img_uri = info['uri']
        self.fname = info['fname']
        self.draft = 'draft' in info
        self._next = None
        self._prev = None

    @property
    def next(self):
        return self._next

    @next.setter
    def next(self, post):
        self._next = post

    @property
    def prev(self):
        return self._prev

    @prev.setter
    def prev(self, post):

        self._prev = post


class PaginatedCatalog:

    def __init__(self, title, header, catalog):
        self.title = title
        self.header = header
        self.catalog = catalog
        self.docname = self.catalog.docname
        pages = []
        page_size = getattr(self.catalog.blog.app.config,
                            'aphotoblog_page_size', None)
        for collection in self.catalog:
            pages += _get_pages(
                self.catalog.blog.blog,
                collection,
                PaginatedCollection,
                page_size)

        self.pages = pages


class PaginatedCollection(Collection):

    docname = ''
    next_page = None
    previous_page = None


class PhotoCollection(PaginatedCollection):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._photos = []
        self._photos_dict = {}

    def __iter__(self):
        r = sorted(self._photos, key=lambda p: p.date, reverse=True)
        for p in r:
            if not p.draft:
                yield p

    def __getitem__(self, key):
        return self._photos_dict[key]

    def __len__(self):
        return len(self._photos)

    def add(self, photo):
        self._photos.append(photo)
        self._photos_dict[photo.docname] = photo


def link_photos(photos):
    photos = list(photos)
    if not photos:
        return

    photos[0].prev = photos[-1].next = None
    for i in range(1, len(photos)):
        photo = photos[i]
        photos[i - 1].next = photo
        photo.prev = photos[i - 1]


def env_updated(app, env):
    to_rebuild = getattr(env, 'aphotoblog_photos_to_rebuild', {})
    for docname in to_rebuild:
        yield docname

    yield 'index'


def _get_pages(blog, collection, paginated_cls, page_size):
    if page_size is None or len(collection) == 0:
        return [collection]

    pages = []
    i = 0
    j = 0
    allitems = list(collection)

    for j in range(0, len(collection), page_size):
        if j == 0:
            continue

        items = allitems[i:j]
        page = paginated_cls(blog, collection.label, collection.name)
        for item in items:
            page.add(item)

        if pages:
            page.docname = f'{collection.docname}/p/' + str(
                len(pages) + 1)
            pages[-1].next_page = page
            page.previous_page = pages[-1]
        else:
            page.docname = collection.docname

        pages.append(page)
        i = j

    if j < len(allitems):  # pragma no branch
        page = paginated_cls(blog, collection.page, collection.name)
        for item in allitems[j:]:
            page.add(item)
            if pages:
                page.docname = f'{collection.docname}/p/' + str(
                    len(pages) + 1)
                page.previous_page = pages[-1]
                pages[-1].next_page = page
            else:
                page.docname = collection.docname

        pages.append(page)

    return pages
