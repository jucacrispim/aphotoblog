# -*- coding: utf-8 -*-

from datetime import datetime

from ablog.post import PostNode, _update_post_node

from aphotoblog import posts
from docutils.utils import new_document
from aphotoblog.blog import PhotoBlog

from tests.unit import TEST_APP


def test_generate_archive_pages():
    blog = PhotoBlog(TEST_APP)
    post_info = PostNode()
    post_info['docname'] = 'somedoc'
    post_info['section'] = 'blabla'
    post_info['order'] = None
    post_info['update'] = False
    post_info['doctree'] = new_document("")
    options = {
        'tags': ['a-tag'],
        'title': 'something',
        'redirect': ['otherdoc']
    }
    arguments = [datetime.now()]
    post_info = _update_post_node(post_info, options, arguments)
    blog.register(post_info['docname'], post_info)

    expected = [
        ('otherdoc', posts.REDIRECT_TEMPLATE),
        ('blog/author', posts.CATALOG_TEMPLATE),
        ('blog/location', posts.CATALOG_TEMPLATE),
        ('blog/language', posts.CATALOG_TEMPLATE),
        ('blog/category', posts.CATALOG_TEMPLATE),
        ('blog/archive', posts.CATALOG_TEMPLATE),
        (f'blog/{datetime.now().year}', posts.COLLECTION_TEMPLATE),
        ('blog/tag', posts.CATALOG_TEMPLATE),
        ('blog/tag/a-tag', posts.COLLECTION_TEMPLATE),
        ('blog', posts.COLLECTION_TEMPLATE),
        ('blog/drafts', posts.COLLECTION_TEMPLATE),

    ]

    returned = []
    for r in posts.generate_archive_pages(TEST_APP):
        returned.append((r[0], r[-1]))

    assert returned == expected
