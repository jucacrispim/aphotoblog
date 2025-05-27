# -*- coding: utf-8 -*-

import pytest


@pytest.mark.sphinx("aphotoblogbuilder", testroot="pages")
def test_blog_pages(app):

    app.build()

    assert app.statuscode == 0

    paths = [
        "blog/p/3.html",
        'blog/tag/a-tag/p/2.html',
        'blog/the-redir-page.html',
    ]
    for p in paths:
        page_path = app.outdir / p
        assert (page_path).exists()


@pytest.mark.sphinx("aphotoblogbuilder", testroot="nopages")
def test_blog_pages_only_one_page(app):

    app.build()

    assert app.statuscode == 0

    paths = [
        "blog.html",
        'blog/tag/a-tag.html'
    ]

    bad_paths = [
        "blog/p/3.html",
        'blog/tag/a-tag/p/2.html'
    ]

    for p in paths:
        page_path = app.outdir / p
        assert (page_path).exists()

    for p in bad_paths:
        page_path = app.outdir / p
        assert not (page_path).exists()


@pytest.mark.sphinx("aphotoblogbuilder", testroot="nopagination")
def test_blog_pages_without_pagination(app):
    app.build()

    assert app.statuscode == 0

    paths = [
        "blog.html",
        'blog/tag/a-tag.html'
    ]

    bad_paths = [
        "blog/p/3.html",
        'blog/tag/a-tag/p/2.html'
    ]

    for p in paths:
        page_path = app.outdir / p
        assert (page_path).exists()

    for p in bad_paths:
        page_path = app.outdir / p
        assert not (page_path).exists()


@pytest.mark.sphinx("aphotoblogbuilder", testroot="photos")
def test_photo(app):
    app.build()

    assert app.statuscode == 0

    paths = [
        'photos.html',
        '_images/thumbnails/bla.jpg'
    ]

    for p in paths:
        page_path = app.outdir / p
        assert (page_path).exists()
