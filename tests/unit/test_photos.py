# -*- coding: utf-8 -*-

from datetime import datetime
import os
from unittest.mock import Mock

from docutils.utils import new_document

from aphotoblog import photos
from tests.unit import TEST_APP, get_env


def test_photo_directive_run():
    arguments = ['./imgs/bla.jpg']
    options = {}
    pd = photos.PhotoDirective('the photo', arguments, options,
                               "xxx", 0, 0, "the text",
                               Mock(), Mock())
    r = pd.run()

    assert isinstance(r[0], photos.PhotoNode)
    assert r[0]['fname'] == 'bla.jpg'


def test_photo_directive_run_with_date():
    arguments = ['./imgs/bla.jpg']
    options = {'date': '2024-10-10'}
    pd = photos.PhotoDirective('the photo', arguments, options,
                               "xxx", 0, 0, "the text",
                               Mock(), Mock())
    r = pd.run()

    assert isinstance(r[0], photos.PhotoNode)
    assert r[0]['fname'] == 'bla.jpg'
    assert r[0]['date'] == datetime(2024, 10, 10)


def test_process_photos():
    doctree = new_document("")
    doctree.children.append(new_document(""))
    doctree.children[0].children.append(new_document(""))
    docname = TEST_APP.builder.env.docname
    doctree.append(photos.PhotoNode())

    photos.process_photos(TEST_APP, doctree)

    assert TEST_APP.builder.env.aphotoblog_photos
    assert TEST_APP.builder.env.metadata[docname]['orphan'] is True

    # cleanup the env
    TEST_APP.builder.env = get_env()


def test_register_photos():
    doctree = new_document("")
    doctree.children.append(new_document(""))
    doctree.children[0].children.append(new_document(""))
    docname = TEST_APP.builder.env.docname
    node = photos.PhotoNode()
    node['uri'] = './imgs/bla.jpg'
    node['fname'] = 'bla.jpg'
    node['date'] = datetime.now()
    doctree.append(node)
    photos.process_photos(TEST_APP, doctree)

    photos.register_photos(TEST_APP, TEST_APP.builder.env)

    blog = photos.PhotoBlog(TEST_APP)
    assert blog.photos[docname]

    TEST_APP.builder.env = get_env()


def test_register_photos_with_photo_to_rebuild():
    doctree = new_document("")
    doctree.children.append(new_document(""))
    doctree.children[0].children.append(new_document(""))
    docname = TEST_APP.builder.env.docname
    node = photos.PhotoNode()
    node['uri'] = './imgs/bla.jpg'
    node['fname'] = 'bla.jpg'
    node['date'] = datetime.now()
    doctree.append(node)
    photos.process_photos(TEST_APP, doctree)
    mock_photo = Mock()
    mock_photo.next = Mock()
    mock_photo.prev = Mock()
    TEST_APP.builder.env.aphotoblog_photo_collection = {
        docname: {'next': Mock(), 'prev': Mock()}}

    photos.register_photos(TEST_APP, TEST_APP.builder.env)

    blog = photos.PhotoBlog(TEST_APP)
    assert blog.photos[docname]
    assert TEST_APP.builder.env.aphotoblog_photos_to_rebuild[docname]

    TEST_APP.builder.env = get_env()


def test_generate_photo_pages():
    doctree = new_document("")
    doctree.children.append(new_document(""))
    doctree.children[0].children.append(new_document(""))
    node = photos.PhotoNode()
    node['uri'] = './imgs/bla.jpg'
    node['fname'] = 'bla.jpg'
    node['date'] = datetime.now()
    doctree.append(node)
    photos.process_photos(TEST_APP, doctree)
    photos.register_photos(TEST_APP, TEST_APP.builder.env)

    expected = [
        ('photos', photos.PHOTO_COLLECTION_TEMPLATE),

    ]

    returned = []
    for r in photos.generate_photo_pages(TEST_APP):
        returned.append((r[0], r[-1]))

    assert returned == expected

    TEST_APP.builder.env = get_env()


def test_purge_photos():
    app = Mock()
    env = Mock()
    docname = 'some/doc.rst'
    filename = os.path.split(docname)[1]
    stddomain = Mock()
    stddomain.data = {'labels': {filename: Mock()},
                      'anonlabels': {filename: Mock()}}
    env.aphotoblog_photos = {docname: Mock()}
    env.domains = {"std": stddomain}
    photos.purge_photos(app, env, docname)

    assert docname not in env.aphotoblog_photos
    assert filename not in stddomain.data['labels']
    assert filename not in stddomain.data['anonlabels']


def test_photo_node_astext():
    n = photos.PhotoNode()
    n['uri'] = '/some/file.jpg'
    r = n.astext()

    assert r == '/some/file.jpg'


def test_photolist_directive_run():
    arguments = [10]
    pd = photos.PhotoListDirective('the photo', arguments, {},
                                   "xxx", 0, 0, "the text",
                                   Mock(), Mock())
    r = pd.run()

    assert isinstance(r[0], photos.PhotoListNode)
    assert r[0]['length'] == 10


def test_photolist_directive_run_without_argument():
    arguments = []
    pd = photos.PhotoListDirective('the photo', arguments, {},
                                   "xxx", 0, 0, "the text",
                                   Mock(), Mock())
    r = pd.run()

    assert isinstance(r[0], photos.PhotoListNode)
    assert r[0]['length'] == 5
