# -*- coding: utf-8 -*-

import pytest


@pytest.mark.sphinx("html", testroot="pages")
def test_blog_pages(app):

    app.build()

    assert app.statuscode == 0

    paths = [
        "blog/page3.html",
        'blog/tag/a-tag/page2.html',
        'blog/the-redir-page.html',
    ]
    for p in paths:
        page_path = app.outdir / p
        assert (page_path).exists()


@pytest.mark.sphinx("html", testroot="nopages")
def test_blog_pages_only_one_page(app):

    app.build()

    assert app.statuscode == 0

    paths = [
        "blog.html",
        'blog/tag/a-tag.html'
    ]

    bad_paths = [
        "blog/page3.html",
        'blog/tag/a-tag/page2.html'
    ]

    for p in paths:
        page_path = app.outdir / p
        assert (page_path).exists()

    for p in bad_paths:
        page_path = app.outdir / p
        assert not (page_path).exists()


@pytest.mark.sphinx("html", testroot="nopagination")
def test_blog_pages_without_pagination(app):
    app.build()

    assert app.statuscode == 0

    paths = [
        "blog.html",
        'blog/tag/a-tag.html'
    ]

    bad_paths = [
        "blog/page3.html",
        'blog/tag/a-tag/page2.html'
    ]

    for p in paths:
        page_path = app.outdir / p
        assert (page_path).exists()

    for p in bad_paths:
        page_path = app.outdir / p
        assert not (page_path).exists()
