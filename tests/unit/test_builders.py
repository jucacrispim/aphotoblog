# -*- coding: utf-8 -*-

from datetime import datetime
import os
import pathlib
import shutil
from unittest.mock import Mock

from docutils.utils import new_document
from ablog.blog import Post
from ablog.post import PostNode, _update_post_node
from aphotoblog import builders
from aphotoblog.blog import Photo, PhotoBlog
from aphotoblog.photos import PhotoNode, process_photos, register_photos

from tests.unit import TEST_APP, TEST_DATA_DIR, get_env

IMG_FILE = os.path.join(TEST_DATA_DIR, 'photos', 'imgs', 'bla.jpg')
BAD_IMG_FILE = os.path.join(TEST_DATA_DIR, 'photos', 'imgs', 'dont-exist.jpg')


def test_crop_image():
    img = builders.Image.open(IMG_FILE)
    size = (100, 100)

    new_img = builders._crop_image(img, size)

    assert new_img.size == size


def test_gen_thumbnails():
    images = {pathlib.Path(IMG_FILE): 'bla.jpg',
              pathlib.Path(BAD_IMG_FILE): 'dont-exist.jpg'}
    TEST_APP.env.original_image_uri = \
        TEST_APP.builder.env.original_image_uri = images
    builder = builders.APhotoBlogBuilder(TEST_APP, TEST_APP.builder.env)
    builder.imagedir = '_images'
    builder.images = images

    builder.copy_image_files()

    thumb = os.path.join(TEST_APP.outdir, '_images', 'thumbnails', 'bla.jpg')
    bad_thumb = os.path.join(TEST_APP.outdir, '_images',
                             'thumbnails', 'dont-exist.jpg')
    assert os.path.exists(thumb)
    assert not os.path.exists(bad_thumb)

    shutil.rmtree(TEST_APP.outdir)
    TEST_APP.builder.env = get_env()
    TEST_APP.env = get_env()


def test_gen_thumbnails_without_images():

    builder = builders.APhotoBlogBuilder(TEST_APP, TEST_APP.builder.env)
    r = builder.gen_thumbnails()
    assert r is False


def test_handle_page_with_photo(mocker):
    doctree = new_document("")
    doctree.children.append(new_document(""))
    doctree.children[0].children.append(new_document(""))
    docname = TEST_APP.builder.env.docname
    node = PhotoNode()
    node['uri'] = 'testdata/test-aphotoblog/photos/imgs/bla.jpg'
    node['fname'] = 'bla.jpg'
    node['date'] = datetime.now()
    doctree.append(node)
    process_photos(TEST_APP, doctree)
    register_photos(TEST_APP, TEST_APP.builder.env)

    mocker.patch.object(builders.DirectoryHTMLBuilder, 'handle_page',
                        Mock(spec=builders.DirectoryHTMLBuilder.handle_page))
    builder = builders.APhotoBlogBuilder(TEST_APP, TEST_APP.builder.env)

    builder.handle_page(docname, {})

    called = builders.DirectoryHTMLBuilder.handle_page.call_args
    ctx = called[0][1]
    templatename = called[1]['templatename']

    assert 'thumbnail' in ctx
    assert 'item' in ctx
    assert isinstance(ctx['item'], Photo)
    assert builders.THUMBNAILS_DIR in ctx['thumbnail'](ctx['item'])
    assert templatename == 'aphotoblog/photo.html'

    TEST_APP.builder.env = get_env()
    TEST_APP.env = get_env()


def test_handle_page_with_post(mocker):
    docname = TEST_APP.builder.env.docname

    post_info = PostNode()
    post_info['docname'] = docname
    post_info['section'] = None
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
    blog = PhotoBlog(TEST_APP)
    blog.register(docname, post_info)
    mocker.patch.object(builders.DirectoryHTMLBuilder, 'handle_page',
                        Mock(spec=builders.DirectoryHTMLBuilder.handle_page))
    builder = builders.APhotoBlogBuilder(TEST_APP, TEST_APP.builder.env)
    builder.env.ablog_posts = {
        post_info['docname']: blog.posts[docname]}

    builder.handle_page(docname, {})

    called = builders.DirectoryHTMLBuilder.handle_page.call_args
    ctx = called[0][1]
    templatename = called[1]['templatename']

    assert 'thumbnail' in ctx
    assert 'item' in ctx
    assert isinstance(ctx['item'], Post)
    assert templatename == 'aphotoblog/post.html'

    TEST_APP.builder.env = get_env()
    TEST_APP.env = get_env()


def test_handle_page_with_generic_doc(mocker):
    docname = TEST_APP.builder.env.docname

    mocker.patch.object(builders.DirectoryHTMLBuilder, 'handle_page',
                        Mock(spec=builders.DirectoryHTMLBuilder.handle_page))
    builder = builders.APhotoBlogBuilder(TEST_APP, TEST_APP.builder.env)

    builder.handle_page(docname, {}, templatename='sometemplate.html')

    called = builders.DirectoryHTMLBuilder.handle_page.call_args
    ctx = called[0][1]
    templatename = called[1]['templatename']

    assert 'thumbnail' in ctx
    assert 'item' in ctx
    assert ctx['item'] is None
    assert templatename == 'sometemplate.html'

    TEST_APP.builder.env = get_env()
    TEST_APP.env = get_env()
