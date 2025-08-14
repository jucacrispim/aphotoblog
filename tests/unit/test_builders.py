# -*- coding: utf-8 -*-

from collections import defaultdict
from datetime import datetime
import os
import pathlib
import shutil
from unittest.mock import Mock

from docutils import nodes
from docutils.utils import new_document
from sphinx import addnodes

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


def test_post_process_photos():
    doctree = new_document("")
    node = PhotoNode()
    node['uri'] = 'imgs/bla.jpg'
    node['date'] = datetime.now()
    node.source = '/some/path/to/my/file.rst'
    doctree.append(node)
    builder = builders.APhotoBlogBuilder(TEST_APP, TEST_APP.builder.env)
    builder.srcdir = '/some/path/to'
    builder.post_process_photos('my/file', doctree)

    assert len(builder.photos) == 1
    for _, val in builder.photos.items():
        assert node['uri'] == '../my/file/bla.jpg'


def test_copy_photo_files():
    node = PhotoNode()
    node['uri'] = 'imgs/bla.jpg'
    node.source = '/some/path/to/my/file.rst'
    bad_node = PhotoNode()
    bad_node['uri'] = 'imgs/dont-exist.jpg'
    bad_node.source = '/some/path/to/my/other_file.rst'
    photos = {pathlib.Path(IMG_FILE): node,
              pathlib.Path(BAD_IMG_FILE): bad_node}
    TEST_APP.env.original_image_uri = \
        TEST_APP.builder.env.original_image_uri = photos
    builder = builders.APhotoBlogBuilder(TEST_APP, TEST_APP.builder.env)
    builder.photodir = '_photos'
    builder.photos = photos
    builder.srcdir = '/some/path/to'

    builder.copy_photo_files()

    thumb = os.path.join(TEST_APP.outdir, '_photos', 'thumbnails', 'bla.jpg')
    bad_thumb = os.path.join(TEST_APP.outdir, '_photos',
                             'thumbnails', 'dont-exist.jpg')
    assert os.path.exists(thumb)
    assert not os.path.exists(bad_thumb)

    shutil.rmtree(TEST_APP.outdir)
    TEST_APP.builder.env = get_env()
    TEST_APP.env = get_env()


def test_remove_drafts(mocker):
    mocker.patch.object(builders, 'rmtree', Mock())
    node = PhotoNode()
    node['uri'] = 'imgs/bla.jpg'
    node['draft'] = True
    node.source = '/some/path/to/my/file.rst'

    photos = {pathlib.Path(IMG_FILE): node}
    TEST_APP.env.original_image_uri = \
        TEST_APP.builder.env.original_image_uri = photos
    builder = builders.APhotoBlogBuilder(TEST_APP, TEST_APP.builder.env)
    builder.photodir = '_photos'
    builder.photos = photos
    builder.srcdir = '/some/path/to'

    builder.remove_old_drafts()

    assert len(builders.rmtree.call_args_list) == 2

    TEST_APP.builder.env = get_env()
    TEST_APP.env = get_env()


def test_handle_page_with_photo(mocker):
    doctree = new_document("")
    doctree.children.append(new_document(""))
    doctree.children[0].children.append(new_document(""))
    docname = TEST_APP.builder.env.docname
    node = PhotoNode()
    node['uri'] = 'imgs/bla.jpg'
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


def test_handle_page_with_draft_item(mocker):
    doctree = new_document("")
    doctree.children.append(new_document(""))
    doctree.children[0].children.append(new_document(""))
    docname = TEST_APP.builder.env.docname
    node = PhotoNode()
    node['uri'] = 'imgs/bla.jpg'
    node['fname'] = 'bla.jpg'
    node['date'] = datetime.now()
    node['draft'] = True
    doctree.append(node)
    process_photos(TEST_APP, doctree)
    register_photos(TEST_APP, TEST_APP.builder.env)

    mocker.patch.object(builders.DirectoryHTMLBuilder, 'handle_page',
                        Mock(spec=builders.DirectoryHTMLBuilder.handle_page))
    builder = builders.APhotoBlogBuilder(TEST_APP, TEST_APP.builder.env)

    builder.handle_page(docname, {})

    assert not builders.DirectoryHTMLBuilder.handle_page.called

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


def test_rmtree_ignore_notfound_error(mocker):
    mocker.patch.object(builders, 'rmtree',
                        Mock(side_effect=FileNotFoundError))
    r = builders.rmtree_ignore_notfound('bla')
    assert r is False


def test_rmtree_ignore_notfound(mocker):
    mocker.patch.object(builders, 'rmtree', Mock())
    r = builders.rmtree_ignore_notfound('bla')
    assert r is True


def test_write_doc_serialized(mocker):
    mocker.patch.object(builders.APhotoBlogBuilder,
                        'post_process_photos',
                        Mock())
    mocker.patch.object(builders.DirectoryHTMLBuilder,
                        'write_doc_serialized',
                        Mock())

    builder = builders.APhotoBlogBuilder(TEST_APP, TEST_APP.builder.env)
    builder.write_doc_serialized('a/doc', Mock())

    assert builder.post_process_photos.called
    assert builders.DirectoryHTMLBuilder.write_doc_serialized.called


def test_finish(mocker):
    mocker.patch.object(builders.APhotoBlogBuilder,
                        'remove_old_drafts',
                        Mock())
    mocker.patch.object(builders.APhotoBlogBuilder,
                        'copy_photo_files',
                        Mock())
    mocker.patch.object(builders.DirectoryHTMLBuilder,
                        'finish',
                        Mock())

    builder = builders.APhotoBlogBuilder(TEST_APP, TEST_APP.builder.env)
    builder.finish()

    assert builder.remove_old_drafts.called
    assert builder.copy_photo_files.called
    assert builders.DirectoryHTMLBuilder.finish.called


def test_get_local_toctree_without_nodes():
    builder = builders.APhotoBlogBuilder(TEST_APP, TEST_APP.builder.env)
    builder.env.master_doctree = new_document("")
    r = builder._get_local_toctree('blog/bla')
    assert not r


def test_get_local_toctree_blog_item(mocker):

    toc = _create_test_toctree([
        ('Blog', 'blog/'),
        ('Photos', 'photos/')
    ])

    mocker.patch.object(builders, 'global_toctree_for_doc',
                        Mock(return_value=toc))
    builder = builders.APhotoBlogBuilder(TEST_APP, TEST_APP.builder.env)
    builder.render_partial = Mock(return_value=defaultdict(str))
    builder._get_local_toctree('blog/bla')
    blog_ref = toc[0][0][0]
    assert 'current' in blog_ref['classes']

    photos_ref = toc[0][1][0]
    assert 'current' not in photos_ref['classes']


def test_get_local_toctree_blog_item_rel_uri(mocker):

    toc = _create_test_toctree([
        ('Blog', '../'),
        ('Photos', 'photos/')
    ])

    mocker.patch.object(builders, 'global_toctree_for_doc',
                        Mock(return_value=toc))
    builder = builders.APhotoBlogBuilder(TEST_APP, TEST_APP.builder.env)
    builder.render_partial = Mock(return_value=defaultdict(str))
    builder._get_local_toctree('blog/bla')
    blog_ref = toc[0][0][0]
    assert 'current' in blog_ref['classes']

    photos_ref = toc[0][1][0]
    assert 'current' not in photos_ref['classes']


def test_get_local_toctree_blog_item_empty_uri(mocker):

    toc = _create_test_toctree([
        ('Blog', ''),
        ('Photos', 'photos/')
    ])

    mocker.patch.object(builders, 'global_toctree_for_doc',
                        Mock(return_value=toc))
    builder = builders.APhotoBlogBuilder(TEST_APP, TEST_APP.builder.env)
    builder.render_partial = Mock(return_value=defaultdict(str))
    builder._get_local_toctree('blog/bla')
    blog_ref = toc[0][0][0]
    assert 'current' in blog_ref['classes']

    photos_ref = toc[0][1][0]
    assert 'current' not in photos_ref['classes']


def test_get_local_toctree_photo_item(mocker):

    toc = _create_test_toctree([
        ('Blog', 'blog/'),
        ('Photos', 'photos/')
    ])

    mocker.patch.object(builders, 'global_toctree_for_doc',
                        Mock(return_value=toc))
    builder = builders.APhotoBlogBuilder(TEST_APP, TEST_APP.builder.env)
    builder.render_partial = Mock(return_value=defaultdict(str))
    builder._get_local_toctree('photos/bla')
    blog_ref = toc[0][0][0]
    assert 'current' not in blog_ref['classes']

    photos_ref = toc[0][1][0]
    assert 'current' in photos_ref['classes']


def test_get_local_toctree_photo_item_rel_uri(mocker):

    toc = _create_test_toctree([
        ('Blog', 'blog/'),
        ('Photos', '../')
    ])

    mocker.patch.object(builders, 'global_toctree_for_doc',
                        Mock(return_value=toc))
    builder = builders.APhotoBlogBuilder(TEST_APP, TEST_APP.builder.env)
    builder.render_partial = Mock(return_value=defaultdict(str))
    builder._get_local_toctree('photos/bla')
    blog_ref = toc[0][0][0]
    assert 'current' not in blog_ref['classes']

    photos_ref = toc[0][1][0]
    assert 'current' in photos_ref['classes']


def test_get_local_toctree_photo_item_empty_uri(mocker):

    toc = _create_test_toctree([
        ('Blog', 'blog/'),
        ('Photos', '')
    ])

    mocker.patch.object(builders, 'global_toctree_for_doc',
                        Mock(return_value=toc))
    builder = builders.APhotoBlogBuilder(TEST_APP, TEST_APP.builder.env)
    builder.render_partial = Mock(return_value=defaultdict(str))
    builder._get_local_toctree('photos/bla')
    blog_ref = toc[0][0][0]
    assert 'current' not in blog_ref['classes']

    photos_ref = toc[0][1][0]
    assert 'current' in photos_ref['classes']


def test_prepare_writing(mocker):
    mocker.patch.object(builders.DirectoryHTMLBuilder,
                        'prepare_writing',
                        Mock())
    builder = builders.APhotoBlogBuilder(TEST_APP, TEST_APP.builder.env)
    builder.globalcontext = {}
    builder.prepare_writing('somedoc')

    assert builder.globalcontext['builder'] == 'dirhtml'


def _create_test_toctree(entries):

    toc = addnodes.toctree()
    toc['entries'] = entries

    ul = nodes.bullet_list()
    for title, refuri in entries:
        li = nodes.list_item()
        p = addnodes.compact_paragraph()
        ref = nodes.reference('', '', refuri=refuri)
        ref += nodes.Text(title)
        p += ref
        li += p
        ul += li
    toc += ul
    return toc
