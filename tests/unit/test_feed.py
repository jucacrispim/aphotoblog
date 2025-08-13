# -*- coding: utf-8 -*-

from unittest.mock import Mock

from datetime import datetime

from docutils.utils import new_document

from ablog.blog import Post
from aphotoblog import feed
from aphotoblog.blog import PhotoBlog, PhotoCollection, Photo, Collection

from . import TEST_APP


def test_generate_photos_atom_feed(mocker):
    mocker.patch.object(feed, '_write2file', Mock())
    blog = PhotoBlog(TEST_APP)
    blog.photos = PhotoCollection(blog.blog, 'photos')
    info = {'title': 'the title',
            'date': datetime.now(),
            'uri': './some/uri',
            'fname': 'uri'}
    blog.photos.add(Photo(blog, 'bla', info))
    for _ in feed.generate_photos_atom_feed(TEST_APP):
        pass

    assert feed._write2file.called

    called = feed._write2file.call_args[0][1]

    assert 'feed' in called


def test_generate_all_atom_feed(mocker):
    mocker.patch.object(feed, '_write2file', Mock())
    blog = PhotoBlog(TEST_APP)
    blog.photos = PhotoCollection(blog.blog, 'photos')
    info = {'title': 'the title',
            'date': datetime.now(),
            'uri': './some/uri',
            'fname': 'uri'}
    blog.photos.add(Photo(blog, 'bla', info))
    blog.posts = Collection(blog.blog, 'posts')
    tag = Mock(label='bla')
    tag.name = 'bla'
    post_info = {
        'section': '',
        'order': None,
        'author': [],
        'tags': [tag],
        'date': datetime.now(),
        'update': datetime.now(),
        'nocomments': False,
        'canonical_link': 'http://bla.net/ble',
        'external_link': None,
        'title': 'oi',
        'excerpt': [],
        'doctree': new_document(''),
    }
    blog.posts.add(Post(blog, 'bla', post_info))
    for _ in feed.generate_all_atom_feed(TEST_APP):
        pass

    assert feed._write2file.called

    called = feed._write2file.call_args[0][1]

    assert 'feed' in called
