# -*- coding: utf-8 -*-
from datetime import datetime
from unittest.mock import Mock

import pytest

from aphotoblog import writers
from aphotoblog.blog import PhotoBlog, PhotoCollection, Photo
from aphotoblog.photos import PhotoListNode
from . import TEST_BUILDER, TEST_APP


def test_visit_photo_list(mocker):
    blog = PhotoBlog(TEST_APP)
    blog.photos = PhotoCollection(blog.blog, 'photos')
    info = {'title': 'the title',
            'date': datetime.now(),
            'uri': './some/uri',
            'fname': 'uri'}
    blog.photos.add(Photo(blog, 'bla', info))
    node = PhotoListNode()
    node['length'] = 10
    transform = Mock()
    transform.body = []
    transform.builder = TEST_BUILDER

    with pytest.raises(writers.nodes.SkipNode):
        writers.visit_photolist(transform, node)

    assert transform.body[0]
