# -*- coding: utf-8 -*-

import os

import ablog
from ablog import config_inited, html_page_context, MESSAGE_CATALOG_NAME
from ablog import builder_inited as builder_inited_base
from ablog.blog import CONFIG, require_config_type
from ablog.post import (
    CheckFrontMatter,
    PostDirective,
    PostListDirective,
    UpdateDirective,
    UpdateNode,
    generate_atom_feeds,
    missing_reference,
    process_postlist,
    process_posts,
    purge_posts,
)
from sphinx.jinja2glue import SphinxFileSystemLoader
from sphinx.writers.html5 import HTML5Translator

from .builders import APhotoBlogBuilder
from .blog import env_updated
from .feed import generate_photos_atom_feed, generate_all_atom_feed
from .posts import generate_archive_pages
from .photos import (
    PhotoDirective,
    PhotoNode,
    PhotoListDirective,
    PhotoListNode,
    process_photos,
    generate_photo_pages,
    register_photos,
    purge_photos,
)
from .writers import visit_photolist, depart_photolist


__version__ = '0.1'


CONFIG += [
    ('aphotoblog_page_size', None, True),
    ('aphotoblog_photo_page_size', None, True),
    ('aphotoblog_post_summary', True, True),
    ("aphotoblog_photo_path", "photos", True, require_config_type(str)),
    ("parlante_url", None, True, require_config_type(str)),
    ("parlante_client_id", None, True, require_config_type(str)),
]


def get_html_templates_path():
    pkgdir = os.path.abspath(os.path.dirname(__file__))
    return os.path.join(pkgdir, "templates")


def builder_inited(app):
    builder_inited_base(app)
    loaders = app.builder.templates.loaders
    loaders.append(SphinxFileSystemLoader(get_html_templates_path()))


def setup(app):
    """
    Setup APhotoBlog extension.
    """
    app.require_sphinx("6.2")
    for args in CONFIG:
        app.add_config_value(*args[:3])

    app.add_builder(APhotoBlogBuilder)
    app.add_node(PhotoNode, html=(HTML5Translator.visit_image,
                                  HTML5Translator.depart_image))
    app.add_node(PhotoListNode, html=(visit_photolist, depart_photolist))
    app.add_directive('photolist', PhotoListDirective)
    app.add_directive("post", PostDirective)
    app.add_directive("postlist", PostListDirective)
    app.add_directive("photo", PhotoDirective)
    app.connect("config-inited", config_inited)
    app.connect("builder-inited", builder_inited)
    app.connect("doctree-read", process_posts)
    app.connect("doctree-read", process_photos)
    app.connect("env-purge-doc", purge_posts)
    app.connect("env-purge-doc", purge_photos)
    app.connect("env-updated", register_photos)
    app.connect("env-updated", env_updated)
    app.connect("doctree-resolved", process_postlist)
    app.connect("missing-reference", missing_reference)
    app.connect("html-collect-pages", generate_archive_pages)
    app.connect("html-collect-pages", generate_atom_feeds)
    app.connect("html-collect-pages", generate_photos_atom_feed)
    app.connect("html-collect-pages", generate_all_atom_feed)
    app.connect('html-collect-pages', generate_photo_pages)
    app.connect("html-page-context", html_page_context)
    app.add_transform(CheckFrontMatter)
    app.add_directive("update", UpdateDirective)
    app.add_node(
        UpdateNode,
        html=(lambda s, n: s.visit_admonition(n),
              lambda s, n: s.depart_admonition(n)),
        latex=(lambda s, n: s.visit_admonition(n),
               lambda s, n: s.depart_admonition(n)),
    )

    pkgdir = os.path.abspath(os.path.dirname(__file__))
    locale_dir = os.path.join(pkgdir, "locales")
    ablog_locale_dir = os.path.join(os.path.abspath(
        os.path.dirname(ablog.__file__)), "locales")
    app.add_message_catalog(MESSAGE_CATALOG_NAME, locale_dir)
    app.add_message_catalog(MESSAGE_CATALOG_NAME, ablog_locale_dir)
    return {
        "version": __version__,
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
