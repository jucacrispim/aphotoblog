# -*- coding: utf-8 -*-

from datetime import datetime, UTC


from aphotoblog import blog

from tests.unit import TEST_APP, get_env

PHOTO_INFOS = [
    {
        'docname': 'a-photo',
        'date': datetime(2023, 10, 10),
        'uri': '/bla/a-aphoto.jpg',
        'fname': 'a-photo.jpg',
        'title': 'a photo',
    },
    {
        'docname': 'b-photo',
        'date': datetime(2024, 10, 10),
        'uri': '/bla/b-aphoto.jpg',
        'fname': 'b-photo.jpg',
        'title': 'b photo',
    },
    {
        'docname': 'c-photo',
        'date': datetime(2022, 10, 10),
        'uri': '/bla/c-aphoto.jpg',
        'fname': 'c-photo.jpg',
        'title': 'c photo',
    }
]


def test_get_pages():
    blg = blog.PhotoBlog(TEST_APP)
    collection = blog.PhotoCollection(blg.blog, 'photos')
    for info in PHOTO_INFOS:
        p = blog.Photo(blg, info['docname'], info)
        collection.add(p)

    page_size = 1
    pages = blog._get_pages(blg.blog, collection,
                            blog.PhotoCollection, page_size)

    assert len(pages) == 3
    assert len(pages[0]) == 1
    assert len(pages[1]) == 1
    assert pages[0].next_page == pages[1]


def test_photo_collection_with_draft():
    blg = blog.PhotoBlog(TEST_APP)
    collection = blog.PhotoCollection(blg.blog, 'photos')
    for i, info in enumerate(PHOTO_INFOS):
        p = blog.Photo(blg, info['docname'], info)
        if i == 2:
            p.draft = True
        collection.add(p)

    assert len(list(collection)) == 2


def test_get_pages_no_pagination():
    blg = blog.PhotoBlog(TEST_APP)
    collection = blog.PhotoCollection(blg.blog, 'photos')
    for info in PHOTO_INFOS:
        p = blog.Photo(blg, info['docname'], info)
        collection.add(p)

    page_size = None
    pages = blog._get_pages(blg.blog, collection,
                            blog.PhotoCollection, page_size)

    assert len(pages) == 1
    assert len(pages[0]) == 3


def test_aphotoblog_pagination():
    blg = blog.PhotoBlog(TEST_APP)

    assert blg.paginated_catalogs
    assert blg.pages is not None
    assert blg.photo_pages is not None


def test_aphotoblog_register_photos():
    blg = blog.PhotoBlog(TEST_APP)
    docname = 'somephoto'
    info = {'date': datetime.now(UTC),
            'uri': '/some/photo.jpg',
            'fname': 'photo.jpg',
            'title': 'Some photo'}

    blg.register_photo(docname, info)

    assert len(blg.photos) == 1
    assert blg.photos[docname]


def test_photo_prev_next():
    blg = blog.PhotoBlog(TEST_APP)

    for info in PHOTO_INFOS:
        blg.register_photo(info['docname'], info)

    photos = list(blg.photos)
    photo0 = photos[0]
    photo1 = photos[1]
    photo2 = photos[2]

    assert photo0.docname == 'b-photo'
    assert photo0.next == photo1
    assert photo0.prev is None

    assert photo1.docname == 'a-photo'
    assert photo1.next == photo2
    assert photo1.prev == photo0

    assert photo2.docname == 'c-photo'
    assert photo2.next is None
    assert photo2.prev == photo1


def test_env_updated():
    docname = 'bla.rst'
    TEST_APP.builder.env.aphotoblog_photos_to_rebuild = {docname: True}
    expected = [docname, 'index']
    r = list(blog.env_updated(TEST_APP, TEST_APP.builder.env))

    assert r == expected

    TEST_APP.builder.env = get_env()
